"""Naive reference implementation of docs/SEMANTICS.md.

Deliberately written as straightforward per-cell loops with explicit boundary
index resolution - no numpy, no padding tricks, no shared code with
``uca_engine.rules``. Its only purpose is to generate and cross-check the
shared fixtures: if the optimised engines disagree with this, the optimised
engine is wrong until proven otherwise.

Run:  python scripts/reference_impl.py <fixture-dir>
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

M32 = 0xFFFFFFFF

try:  # running as `python scripts/parity_check.py`
    from reference_expression import compile_expression, evaluate
except ModuleNotFoundError:  # imported as a package/module
    from .reference_expression import compile_expression, evaluate

_EXPR_CACHE: dict[str, object] = {}


class Rng:
    def __init__(self, seed: int = 0) -> None:
        self.a = seed & M32

    def next_u32(self) -> int:
        a = (self.a + 0x6D2B79F5) & M32
        self.a = a
        t = ((a ^ (a >> 15)) * (1 | a)) & M32
        t = ((t + (((t ^ (t >> 7)) * (61 | t)) & M32)) & M32) ^ t
        t &= M32
        return (t ^ (t >> 14)) & M32

    def random(self) -> float:
        return self.next_u32() / 4294967296.0


def expand_offsets(dims, ntype, radius=1, offsets=None):
    if ntype == "custom":
        out = [tuple(int(v) for v in o) for o in offsets]
        out = [o for o in out if any(v != 0 for v in o)]
        return sorted(set(out))
    if dims == 1:
        cand = [(d,) for d in range(-radius, radius + 1)]
    elif dims == 2:
        cand = [
            (dy, dx)
            for dy in range(-radius, radius + 1)
            for dx in range(-radius, radius + 1)
        ]
    else:
        cand = [
            (dz, dy, dx)
            for dz in range(-radius, radius + 1)
            for dy in range(-radius, radius + 1)
            for dx in range(-radius, radius + 1)
        ]
    out = []
    for o in cand:
        if not any(v != 0 for v in o):
            continue
        if ntype == "moore":
            if max(abs(v) for v in o) <= radius:
                out.append(o)
        elif ntype == "von_neumann":
            if sum(abs(v) for v in o) <= radius:
                out.append(o)
        else:
            raise ValueError(ntype)
    return sorted(set(out))


def resolve(p: int, n: int, boundary: str):
    """Return an in-range index, or None when the cell reads as background."""
    if boundary == "periodic":
        return p % n
    if boundary == "dead":
        return p if 0 <= p < n else None
    if boundary == "clamp":
        return 0 if p < 0 else (n - 1 if p >= n else p)
    if boundary == "reflective":
        while p < 0 or p >= n:
            if p < 0:
                p = -p - 1
            if p >= n:
                p = 2 * n - p - 1
        return p
    raise ValueError(boundary)


def neighbors(grid, coord, offsets, boundary, background):
    dims = len(coord)
    shape = (
        [len(grid)] if dims == 1 else ([len(grid), len(grid[0])] if dims == 2 else None)
    )
    if dims == 3:
        shape = [len(grid), len(grid[0]), len(grid[0][0])]
    out = []
    for off in offsets:
        idx = []
        dead = False
        for axis in range(dims):
            r = resolve(coord[axis] + off[axis], shape[axis], boundary)
            if r is None:
                dead = True
                break
            idx.append(r)
        if dead:
            out.append(background)
        else:
            v = grid
            for i in idx:
                v = v[i]
            out.append(v)
    return out


def kernel_weights(offsets, R):
    ws = []
    for off in offsets:
        r = math.sqrt(sum(o * o for o in off))
        if r > R:
            ws.append(0.0)
        else:
            x = (r - R) / (R / 2.0)
            ws.append(math.exp(-0.5 * x * x))
    s = sum(ws)
    return [w / s for w in ws]


def all_coords(shape):
    if len(shape) == 1:
        return [(i,) for i in range(shape[0])]
    if len(shape) == 2:
        return [(y, x) for y in range(shape[0]) for x in range(shape[1])]
    return [
        (z, y, x)
        for z in range(shape[0])
        for y in range(shape[1])
        for x in range(shape[2])
    ]


def get(grid, coord):
    v = grid
    for i in coord:
        v = v[i]
    return v


def set_cell(grid, coord, value):
    v = grid
    for i in coord[:-1]:
        v = v[i]
    v[coord[-1]] = value


def rule_value(rule, state, nbrs, ctx):
    kind = rule["type"]
    states = ctx["states"]
    if kind == "life":
        n = sum(1 for v in nbrs if v == 1)
        if state == 1:
            return 1 if n in rule.get("survival", [2, 3]) else 0
        return 1 if n in rule.get("birth", [3]) else 0
    if kind == "generations":
        dying = states - 1
        n = sum(1 for v in nbrs if v != 0 and v != dying)
        if state == dying:
            return 0
        if state != 0 and n in rule.get("survival", []):
            return state
        if state == 0 and n in rule.get("birth", [2]):
            return 1
        if state != 0:
            return state + 1
        return 0
    if kind == "elementary":
        code = int(rule.get("code", 30))
        left, right = nbrs[0], nbrs[1]
        i = (left << 2) | (state << 1) | right
        return (code >> i) & 1
    if kind == "totalistic":
        t = rule["table"]
        s = sum(nbrs) + (state if rule.get("include_center") else 0)
        return t[min(s, len(t) - 1)]
    if kind == "cyclic":
        nxt = (state + 1) % states
        if sum(1 for v in nbrs if v == nxt) >= rule.get("threshold", 1):
            return nxt
        return state
    if kind == "majority":
        n_off = len(nbrs)
        best_c, best_s = 0, state
        for s in range(states):
            c = sum(1 for v in nbrs if v == s)
            if c > best_c:
                best_c, best_s = c, s
        return best_s if best_c * 2 > n_off else state
    if kind == "immigration":
        n = sum(1 for v in nbrs if v in (1, 2))
        if state != 0:
            return state if n in rule.get("survival", [2, 3]) else 0
        if n in rule.get("birth", [3]):
            c1 = sum(1 for v in nbrs if v == 1)
            c2 = sum(1 for v in nbrs if v == 2)
            if c1 > c2:
                return 1
            if c2 > c1:
                return 2
            return 0
        return 0
    if kind == "stochastic_fire":
        r1 = ctx["r1"][ctx["i"]]
        r2 = ctx["r2"][ctx["i"]]
        if state == 2:
            return 0
        if state == 1:
            if any(v == 2 for v in nbrs):
                return 2
            return 2 if r1 < rule.get("lightning", 0.0005) else 1
        return 1 if r2 < rule.get("growth", 0.01) else 0
    if kind == "excitable":
        if state == 0:
            return (
                1 if sum(1 for v in nbrs if v == 1) >= rule.get("threshold", 2) else 0
            )
        if state == states - 1:
            return 0
        return state + 1
    if kind == "epidemic":
        beta = rule.get("beta", 0.3)
        gamma = rule.get("gamma", 0.1)
        if state == 1:
            return 2 if ctx["r1"][ctx["i"]] < gamma else 1
        if state == 0:
            k = sum(1 for v in nbrs if v == 1)
            p = 1.0 - (1.0 - beta) ** k
            return 1 if ctx["r2"][ctx["i"]] < p else 0
        return state
    if kind == "vegetation":
        if state == 1:
            return 0 if ctx["r1"][ctx["i"]] < rule.get("mortality", 0.005) else 1
        if ctx["r2"][ctx["i"]] < rule.get("growth", 0.02):
            return 1
        if ctx["r3"][ctx["i"]] < rule.get("spread", 0.05) and any(v == 1 for v in nbrs):
            return 1
        return 0
    if kind == "expression":
        source = str(rule.get("source", ""))
        node = _EXPR_CACHE.get(source)
        if node is None:
            node = compile_expression(source)
            _EXPR_CACHE[source] = node
        dims = ctx["dims"]
        c = ctx["coord"]
        if dims == 1:
            z, y, x = 0, 0, c[0]
        elif dims == 2:
            z, y, x = 0, c[0], c[1]
        else:
            z, y, x = c[0], c[1], c[2]
        env = {
            "s": state,
            "n": sum(1 for v in nbrs if v == 1),
            "t": sum(nbrs),
            "x": x,
            "y": y,
            "z": z,
            "g": ctx["generation"],
            "r": ctx["rng"].random(),
        }
        value = math.floor(evaluate(node, env) + 0.5)
        return max(0, min(states - 1, int(value)))
    raise ValueError(f"reference: unsupported rule {kind}")


def step(grid, model, rng, generation=0):
    dims = model["dimensions"]
    states = model["states"]
    nbh = model["neighborhood"]
    offsets = expand_offsets(
        dims, nbh["type"], int(nbh.get("radius", 1)), nbh.get("offsets")
    )
    boundary = model["boundary"]
    bg = model.get("background", 0)
    rule = model["rule"]
    shape = (
        [len(grid)]
        if dims == 1
        else (
            [len(grid), len(grid[0])]
            if dims == 2
            else [len(grid), len(grid[0]), len(grid[0][0])]
        )
    )
    coords = all_coords(shape)
    n = len(coords)

    ctx = {
        "states": states,
        "i": 0,
        "rng": rng,
        "generation": generation,
        "dims": dims,
        "coord": coords[0] if coords else (),
    }
    if rule["type"] in ("stochastic_fire", "epidemic"):
        ctx["r1"] = [rng.random() for _ in range(n)]
        ctx["r2"] = [rng.random() for _ in range(n)]
    if rule["type"] == "vegetation":
        ctx["r1"] = [rng.random() for _ in range(n)]
        ctx["r2"] = [rng.random() for _ in range(n)]
        ctx["r3"] = [rng.random() for _ in range(n)]

    if rule["type"] == "continuous":
        R = float(rule.get("radius", 13))
        mu = float(rule.get("mu", 0.15))
        sigma = float(rule.get("sigma", 0.017))
        dt = float(rule.get("dt", 0.1))
        w = kernel_weights(offsets, R)
        out = [[0] * shape[1] for _ in range(shape[0])] if dims == 2 else None
        for y in range(shape[0]):
            for x in range(shape[1]):
                u = 0.0
                for wt, off in zip(w, offsets):
                    if wt == 0.0:
                        continue
                    u += wt * neighbors(grid, (y, x), [off], boundary, bg)[0]
                g = 2.0 * math.exp(-0.5 * ((u - mu) / sigma) ** 2) - 1.0
                out[y][x] = max(0.0, min(1.0, grid[y][x] + dt * g))
        return out

    update = model["update"]
    if update == "synchronous":
        out = json.loads(json.dumps(grid))
        for i, c in enumerate(coords):
            ctx["i"] = i
            ctx["coord"] = c
            nbrs = neighbors(grid, c, offsets, boundary, bg)
            set_cell(out, c, rule_value(rule, get(grid, c), nbrs, ctx))
        return out

    # sequential / random: writes visible immediately
    work = json.loads(json.dumps(grid))
    order = list(range(n))
    if update == "random":
        for i in range(n - 1, 0, -1):
            j = int(rng.random() * (i + 1))
            order[i], order[j] = order[j], order[i]
    for i in order:
        c = coords[i]
        ctx["i"] = i
        ctx["coord"] = c
        nbrs = neighbors(work, c, offsets, boundary, bg)
        set_cell(work, c, rule_value(rule, get(work, c), nbrs, ctx))
    return work


def make_grid(shape, data):
    flat = list(data)
    if len(shape) == 1:
        return flat[:]
    if len(shape) == 2:
        h, w = shape
        return [flat[y * w : (y + 1) * w] for y in range(h)]
    d, h, w = shape
    return [
        [flat[(z * h + y) * w : (z * h + y) * w + w] for y in range(h)]
        for z in range(d)
    ]


def flatten(grid):
    if isinstance(grid[0], list):
        if isinstance(grid[0][0], list):
            return [v for plane in grid for row in plane for v in row]
        return [v for row in grid for v in row]
    return list(grid)


def run(model, shape, initial, generations, seed=0):
    rng = Rng(seed)
    grid = make_grid(shape, initial)
    frames = []
    for generation in range(generations):
        grid = step(grid, model, rng, generation)
        frames.append(
            [
                round(float(v), 6) if model.get("dtype") == "float32" else int(v)
                for v in flatten(grid)
            ]
        )
    return frames


if __name__ == "__main__":
    print("reference_impl is a library; use scripts/gen_fixtures.py", file=sys.stderr)
    sys.exit(2)
