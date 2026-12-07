"""Transition rule families (normative implementations).

Every rule exposes:

* ``step_sync(state, padded, spec, ctx) -> np.ndarray``  (vectorised, synchronous)
* ``cell_value(state, nbrs, ctx) -> int``                (scalar, for sequential/random)

See docs/SEMANTICS.md section 5 for the definition of each family.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Sequence

import numpy as np

from ..core.grid import (
    GridSpec,
    SpecError,
    accumulate_counts,
    neighbour_any,
    neighbour_sum,
)


def _table(values: Sequence[int], size: int, name: str) -> np.ndarray:
    if len(values) > size:
        raise SpecError(
            "bad_rule", f"{name} has {len(values)} entries, max {size}", name
        )
    t = np.zeros(size, dtype=np.int32)
    t[: len(values)] = np.asarray(values, dtype=np.int32)
    return t


class Rule:
    kind = "abstract"

    def __init__(self, params: dict[str, Any], states: int) -> None:
        self.params = params
        self.states = states

    def step_sync(
        self, state: np.ndarray, padded: np.ndarray, spec: GridSpec, ctx: dict
    ) -> np.ndarray:
        raise NotImplementedError

    def cell_value(self, state: int, nbrs: Sequence[int], ctx: dict) -> int:
        raise NotImplementedError

    def begin_generation(self, spec: GridSpec, ctx: dict) -> None:
        """Hook run once per generation, before any cell is evaluated.

        Stochastic rules draw their per-generation random arrays here so the
        draw order is identical for synchronous, sequential and random updates
        (and matches ``scripts/reference_impl.py``).
        """

    def validate(self) -> None:
        pass


class LifeRule(Rule):
    kind = "life"

    def __init__(self, params: dict[str, Any], states: int) -> None:
        super().__init__(params, states)
        if states != 2:
            raise SpecError("bad_rule", "life rule requires exactly 2 states", "states")
        self.birth = sorted({int(v) for v in params.get("birth", [3])})
        self.survival = sorted({int(v) for v in params.get("survival", [2, 3])})
        for v in self.birth + self.survival:
            if v < 0 or v > 4096:
                raise SpecError("bad_rule", f"neighbour count {v} out of range", "rule")

    def step_sync(self, state, padded, spec, ctx):
        n = neighbour_sum(padded, spec)
        maxn = len(spec.offsets)
        birth_t = _table(
            [1 if i in self.birth else 0 for i in range(maxn + 1)], maxn + 1, "birth"
        )
        surv_t = _table(
            [1 if i in self.survival else 0 for i in range(maxn + 1)],
            maxn + 1,
            "survival",
        )
        n = np.minimum(n, maxn)
        alive = state == 1
        return np.where(alive, surv_t[n], birth_t[n]).astype(state.dtype, copy=False)

    def cell_value(self, state, nbrs, ctx):
        n = sum(1 for v in nbrs if v == 1)
        if state == 1:
            return 1 if n in self.survival else 0
        return 1 if n in self.birth else 0


class GenerationsRule(Rule):
    kind = "generations"

    def __init__(self, params, states):
        super().__init__(params, states)
        if states < 3:
            raise SpecError(
                "bad_rule", "generations rule requires >= 3 states", "states"
            )
        self.birth = sorted({int(v) for v in params.get("birth", [2])})
        self.survival = sorted({int(v) for v in params.get("survival", [])})
        self.dying = states - 1

    def step_sync(self, state, padded, spec, ctx):
        live = [s for s in range(1, self.dying)]
        n = accumulate_counts(padded, spec, live)
        maxn = len(spec.offsets)
        birth_t = _table(
            [1 if i in self.birth else 0 for i in range(maxn + 1)], maxn + 1, "birth"
        )
        surv_t = _table(
            [1 if i in self.survival else 0 for i in range(maxn + 1)],
            maxn + 1,
            "survival",
        )
        n = np.minimum(n, maxn)
        out = np.zeros_like(state)
        is_dying = state == self.dying
        alive = (state != 0) & ~is_dying
        empty = state == 0
        # survive keeps identity
        out = np.where(alive & (surv_t[n] == 1), state, out)
        # born
        out = np.where(empty & (birth_t[n] == 1), 1, out)
        # decay from dying
        out = np.where(is_dying, 0, out)
        # alive but not surviving -> start dying
        out = np.where(alive & (surv_t[n] == 0), state + 1, out)
        return out.astype(state.dtype, copy=False)

    def cell_value(self, state, nbrs, ctx):
        n = sum(1 for v in nbrs if v != 0 and v != self.dying)
        if state == self.dying:
            return 0
        if state != 0 and n in self.survival:
            return state
        if state == 0 and n in self.birth:
            return 1
        if state != 0:
            return state + 1
        return 0


class ElementaryRule(Rule):
    kind = "elementary"

    def __init__(self, params, states):
        super().__init__(params, states)
        code = int(params.get("code", 30))
        if not 0 <= code <= 255:
            raise SpecError(
                "bad_rule", f"elementary code {code} outside 0..255", "rule.code"
            )
        self.code = code
        self.table = [(code >> i) & 1 for i in range(8)]

    def step_sync(self, state, padded, spec, ctx):
        if len(spec.offsets) != 2:
            raise SpecError(
                "bad_rule",
                "elementary rule requires exactly 2 neighbours",
                "neighborhood",
            )
        pads = spec.pad_width()
        from ..core.grid import shifted_slices

        left = shifted_slices(padded, spec.offsets[0], pads, spec.shape)
        right = shifted_slices(padded, spec.offsets[1], pads, spec.shape)
        idx = (
            (left.astype(np.int32) << 2)
            | (state.astype(np.int32) << 1)
            | right.astype(np.int32)
        )
        t = np.asarray(self.table, dtype=np.int32)
        return t[idx].astype(state.dtype, copy=False)

    def cell_value(self, state, nbrs, ctx):
        left, right = nbrs[0], nbrs[1]
        i = (left << 2) | (state << 1) | right
        return self.table[i]


class TotalisticRule(Rule):
    kind = "totalistic"

    def __init__(self, params, states):
        super().__init__(params, states)
        self.include_center = bool(params.get("include_center", False))
        try:
            self.raw_table = [int(v) for v in params.get("table", [])]
        except (TypeError, ValueError) as exc:
            raise SpecError(
                "bad_rule", "totalistic table must contain integers", "rule.table"
            ) from exc
        if not self.raw_table:
            raise SpecError(
                "bad_rule", "totalistic rule requires a table", "rule.table"
            )
        # One normalised table, shared by both stepping paths. No zero padding
        # and no fallback to a differently-indexed raw list (SEMANTICS 5.4).
        self.table = np.asarray(self.raw_table, dtype=np.int32)
        offsets = params.get("_offsets")
        if offsets is not None:
            expected = self._expected_length(len(offsets))
            if len(self.table) != expected:
                raise SpecError(
                    "bad_rule",
                    f"totalistic table has {len(self.table)} entries, "
                    f"expected {expected}",
                    "rule.table",
                )
        else:
            # Without offsets only the modular shape of a legal table can be
            # checked here; the exact check happens when a spec is available.
            span = self.states - 1
            base = len(self.table) - 1 - (span if self.include_center else 0)
            if base < span or base % span:
                raise SpecError(
                    "bad_rule",
                    f"totalistic table length {len(self.table)} is invalid "
                    f"for {self.states} states",
                    "rule.table",
                )

    def _expected_length(self, n_offsets: int) -> int:
        return (
            n_offsets * (self.states - 1)
            + 1
            + (self.states - 1 if self.include_center else 0)
        )

    def _table_for(self, spec: GridSpec) -> np.ndarray:
        expected = self._expected_length(len(spec.offsets))
        if len(self.table) != expected:
            raise SpecError(
                "bad_rule",
                f"totalistic table has {len(self.table)} entries, expected {expected}",
                "rule.table",
            )
        return self.table

    def step_sync(self, state, padded, spec, ctx):
        s = neighbour_sum(padded, spec)
        if self.include_center:
            s = s + state
        t = self._table_for(spec)
        s = np.clip(s, 0, len(t) - 1)
        return t[s].astype(state.dtype, copy=False)

    def cell_value(self, state, nbrs, ctx):
        s = sum(nbrs) + (state if self.include_center else 0)
        t = self.table
        return int(t[max(0, min(s, len(t) - 1))])


class CyclicRule(Rule):
    kind = "cyclic"

    def __init__(self, params, states):
        super().__init__(params, states)
        self.threshold = int(params.get("threshold", 1))
        if self.threshold < 1:
            raise SpecError(
                "bad_rule", "cyclic threshold must be >= 1", "rule.threshold"
            )

    def step_sync(self, state, padded, spec, ctx):
        counts = []
        for s in range(self.states):
            counts.append(accumulate_counts(padded, spec, [s]))
        out = state.copy()
        for s in range(self.states):
            nxt = (s + 1) % self.states
            mask = (state == s) & (counts[nxt] >= self.threshold)
            out[mask] = nxt
        return out

    def cell_value(self, state, nbrs, ctx):
        nxt = (state + 1) % self.states
        if sum(1 for v in nbrs if v == nxt) >= self.threshold:
            return nxt
        return state


class MajorityRule(Rule):
    kind = "majority"

    def __init__(self, params, states):
        super().__init__(params, states)

    def step_sync(self, state, padded, spec, ctx):
        n_off = len(spec.offsets)
        best_count = np.zeros(spec.shape, dtype=np.int32)
        best_state = state.copy()
        counts = [accumulate_counts(padded, spec, [s]) for s in range(self.states)]
        for s in range(self.states):
            c = counts[s]
            take = c > best_count
            best_count = np.where(take, c, best_count)
            best_state = np.where(take, s, best_state)
        strict = best_count * 2 > n_off
        return np.where(strict, best_state, state).astype(state.dtype, copy=False)

    def cell_value(self, state, nbrs, ctx):
        n_off = len(nbrs)
        best_c, best_s = 0, state
        for s in range(self.states):
            c = sum(1 for v in nbrs if v == s)
            if c > best_c:
                best_c, best_s = c, s
        return best_s if best_c * 2 > n_off else state


class ImmigrationRule(Rule):
    kind = "immigration"

    def __init__(self, params, states):
        super().__init__(params, states)
        if states != 3:
            raise SpecError(
                "bad_rule", "immigration rule requires exactly 3 states", "states"
            )
        self.birth = sorted({int(v) for v in params.get("birth", [3])})
        self.survival = sorted({int(v) for v in params.get("survival", [2, 3])})

    def step_sync(self, state, padded, spec, ctx):
        n = accumulate_counts(padded, spec, [1, 2])
        c1 = accumulate_counts(padded, spec, [1])
        c2 = accumulate_counts(padded, spec, [2])
        out = state.copy()
        alive = state != 0
        surv = np.isin(n, self.survival)
        birth = np.isin(n, self.birth)
        out = np.where(alive & ~surv, 0, out)
        color = np.where(c1 > c2, 1, np.where(c2 > c1, 2, 0))
        out = np.where(~alive & birth, color, out)
        return out.astype(state.dtype, copy=False)

    def cell_value(self, state, nbrs, ctx):
        n = sum(1 for v in nbrs if v in (1, 2))
        if state != 0:
            return state if n in self.survival else 0
        if n in self.birth:
            c1 = sum(1 for v in nbrs if v == 1)
            c2 = sum(1 for v in nbrs if v == 2)
            return 1 if c1 > c2 else 2 if c2 > c1 else 0
        return 0


class StochasticFireRule(Rule):
    """Forest fire / wildfire.

    Draw order (normative): two full-grid arrays per generation, row-major:
    ``r1`` = lightning draw for trees, ``r2`` = growth draw for empty cells.
    """

    kind = "stochastic_fire"

    def __init__(self, params, states):
        super().__init__(params, states)
        if states != 3:
            raise SpecError(
                "bad_rule", "stochastic_fire requires exactly 3 states", "states"
            )
        self.growth = float(params.get("growth", 0.01))
        self.lightning = float(params.get("lightning", 0.0005))

    def begin_generation(self, spec, ctx):
        n = spec.cell_count
        ctx["r1"] = ctx["rng"].randoms(n)
        ctx["r2"] = ctx["rng"].randoms(n)

    def step_sync(self, state, padded, spec, ctx):
        r1 = ctx["r1"].reshape(spec.shape)
        r2 = ctx["r2"].reshape(spec.shape)
        burning_next = neighbour_any(padded, spec, 2)
        out = state.copy()
        tree = state == 1
        out = np.where(tree & (burning_next | (r1 < self.lightning)), 2, out)
        empty = state == 0
        out = np.where(empty & (r2 < self.growth), 1, out)
        out = np.where(state == 2, 0, out)
        return out.astype(state.dtype, copy=False)

    def cell_value(self, state, nbrs, ctx):
        if state == 2:
            return 0
        if state == 1:
            if any(v == 2 for v in nbrs):
                return 2
            return 2 if ctx["r1"][ctx["i"]] < self.lightning else 1
        return 1 if ctx["r2"][ctx["i"]] < self.growth else 0


class ExcitableRule(Rule):
    kind = "excitable"

    def __init__(self, params, states):
        super().__init__(params, states)
        if states < 3:
            raise SpecError("bad_rule", "excitable rule requires >= 3 states", "states")
        self.threshold = int(params.get("threshold", 2))

    def step_sync(self, state, padded, spec, ctx):
        excited = accumulate_counts(padded, spec, [1])
        out = state.copy()
        out = np.where((state == 0) & (excited >= self.threshold), 1, out)
        last = self.states - 1
        out = np.where((state != 0) & (state != last), state + 1, out)
        out = np.where(state == last, 0, out)
        return out.astype(state.dtype, copy=False)

    def cell_value(self, state, nbrs, ctx):
        if state == 0:
            return 1 if sum(1 for v in nbrs if v == 1) >= self.threshold else 0
        if state == self.states - 1:
            return 0
        return state + 1


class EpidemicRule(Rule):
    """Lattice SIR: 0 susceptible, 1 infectious, 2 recovered.

    Draw order (normative): ``r1`` recovery for infectious cells, ``r2``
    infection for susceptible cells, each a full-grid row-major array.
    Infection probability per cell is ``1 - (1 - beta) ** k`` with ``k``
    infectious neighbours.
    """

    kind = "epidemic"

    def __init__(self, params, states):
        super().__init__(params, states)
        if states != 3:
            raise SpecError("bad_rule", "epidemic requires exactly 3 states", "states")
        self.beta = float(params.get("beta", 0.3))
        self.gamma = float(params.get("gamma", 0.1))

    def begin_generation(self, spec, ctx):
        n = spec.cell_count
        ctx["r1"] = ctx["rng"].randoms(n)
        ctx["r2"] = ctx["rng"].randoms(n)

    def step_sync(self, state, padded, spec, ctx):
        r1 = ctx["r1"].reshape(spec.shape)
        r2 = ctx["r2"].reshape(spec.shape)
        k = accumulate_counts(padded, spec, [1])
        p_infect = 1.0 - np.power(1.0 - self.beta, k)
        out = state.copy()
        out = np.where((state == 1) & (r1 < self.gamma), 2, out)
        out = np.where((state == 0) & (r2 < p_infect), 1, out)
        return out.astype(state.dtype, copy=False)

    def cell_value(self, state, nbrs, ctx):
        if state == 1:
            return 2 if ctx["r1"][ctx["i"]] < self.gamma else 1
        if state == 0:
            k = sum(1 for v in nbrs if v == 1)
            p = 1.0 - (1.0 - self.beta) ** k
            return 1 if ctx["r2"][ctx["i"]] < p else 0
        return state


class VegetationRule(Rule):
    """Binary patch-occupancy vegetation model.

    Draw order (normative): ``r1`` mortality, ``r2`` growth, ``r3`` spread.
    """

    kind = "vegetation"

    def __init__(self, params, states):
        super().__init__(params, states)
        if states != 2:
            raise SpecError(
                "bad_rule", "vegetation requires exactly 2 states", "states"
            )
        self.growth = float(params.get("growth", 0.02))
        self.mortality = float(params.get("mortality", 0.005))
        self.spread = float(params.get("spread", 0.05))

    def begin_generation(self, spec, ctx):
        n = spec.cell_count
        ctx["r1"] = ctx["rng"].randoms(n)
        ctx["r2"] = ctx["rng"].randoms(n)
        ctx["r3"] = ctx["rng"].randoms(n)

    def step_sync(self, state, padded, spec, ctx):
        r1 = ctx["r1"].reshape(spec.shape)
        r2 = ctx["r2"].reshape(spec.shape)
        r3 = ctx["r3"].reshape(spec.shape)
        near = neighbour_any(padded, spec, 1)
        out = state.copy()
        out = np.where((state == 1) & (r1 < self.mortality), 0, out)
        out = np.where(
            (state == 0) & ((r2 < self.growth) | ((r3 < self.spread) & near)), 1, out
        )
        return out.astype(state.dtype, copy=False)

    def cell_value(self, state, nbrs, ctx):
        if state == 1:
            return 0 if ctx["r1"][ctx["i"]] < self.mortality else 1
        if ctx["r2"][ctx["i"]] < self.growth:
            return 1
        if ctx["r3"][ctx["i"]] < self.spread and any(v == 1 for v in nbrs):
            return 1
        return 0


class ContinuousRule(Rule):
    """Lenia-style continuous automaton (docs/SEMANTICS.md 5.10)."""

    kind = "continuous"

    def __init__(self, params, states):
        super().__init__(params, states)
        self.R = float(params.get("radius", 13))
        self.mu = float(params.get("mu", 0.15))
        self.sigma = float(params.get("sigma", 0.017))
        self.dt = float(params.get("dt", 0.1))
        if self.sigma <= 0:
            raise SpecError("bad_rule", "sigma must be > 0", "rule.sigma")

    def kernel(self, offsets) -> np.ndarray:
        vals = []
        for off in offsets:
            r = math.sqrt(sum(o * o for o in off))
            if r > self.R:
                vals.append(0.0)
            else:
                x = (r - self.R) / (self.R / 2.0)
                vals.append(math.exp(-0.5 * x * x))
        k = np.asarray(vals, dtype=np.float64)
        s = k.sum()
        if s <= 0:
            raise SpecError("bad_rule", "degenerate kernel", "rule.radius")
        return k / s

    def step_sync(self, state, padded, spec, ctx):
        k = ctx.get("_kernel")
        if k is None:
            k = self.kernel(spec.offsets)
            ctx["_kernel"] = k
        from ..core.grid import shifted_slices

        pads = spec.pad_width()
        u = np.zeros(spec.shape, dtype=np.float64)
        a = padded.astype(np.float64, copy=False)
        for w, off in zip(k, spec.offsets):
            if w == 0.0:
                continue
            u += w * shifted_slices(a, off, pads, spec.shape)
        g = 2.0 * np.exp(-0.5 * ((u - self.mu) / self.sigma) ** 2) - 1.0
        out = np.clip(state.astype(np.float64) + self.dt * g, 0.0, 1.0)
        return out.astype(np.float32, copy=False)

    def cell_value(self, state, nbrs, ctx):
        raise NotImplementedError("continuous rules support synchronous updates only")


class ExpressionRule(Rule):
    """User-defined expression rule; see docs/SEMANTICS.md 5.11."""

    kind = "expression"

    def __init__(self, params, states):
        super().__init__(params, states)
        from .expression import compile_expression

        src = params.get("source") or params.get("expression")
        if not src:
            raise SpecError(
                "bad_rule", "expression rule requires 'source'", "rule.source"
            )
        self.source = src
        self.fn = compile_expression(src)

    def step_sync(self, state, padded, spec, ctx):
        n = accumulate_counts(padded, spec, [1])
        t = neighbour_sum(padded, spec)
        coords = np.indices(spec.shape)
        env = {
            "s": state.astype(np.float64),
            "n": n.astype(np.float64),
            "t": t.astype(np.float64),
            "g": float(ctx.get("generation", 0)),
            "r": ctx["rng"].randoms(spec.cell_count).reshape(spec.shape),
        }
        # Axis order: (depth, height, width) / (height, width) / (width,).
        # x is the last axis, y the one before it, z only exists in 3D.
        d = len(spec.shape)
        env["x"] = coords[-1].astype(np.float64)
        # These must stay arrays even where they are constant, otherwise an
        # expression like `if(y == 0, 1, 0)` returns a scalar and collapses the
        # whole grid to a 0-d array.
        zeros = np.zeros(spec.shape, dtype=np.float64)
        env["y"] = coords[-2].astype(np.float64) if d >= 2 else zeros
        env["z"] = coords[0].astype(np.float64) if d >= 3 else zeros
        out = self.fn(env)
        out = np.asarray(out, dtype=np.float64)
        if out.shape != spec.shape:
            # A constant expression (e.g. `if(pi > 3, 1, 0)`) yields a 0-d
            # result; the rule must still produce one value per cell. Real
            # shape mismatches stay errors.
            out = np.broadcast_to(out, spec.shape)
        out = np.clip(np.floor(out + 0.5), 0, self.states - 1).astype(state.dtype)
        return out

    def cell_value(self, state, nbrs, ctx):
        env = {
            "s": float(state),
            "n": float(sum(1 for v in nbrs if v == 1)),
            "t": float(sum(nbrs)),
            "g": float(ctx.get("generation", 0)),
            "r": ctx["rng"].random(),
            "x": float(ctx.get("x", 0)),
            "y": float(ctx.get("y", 0)),
            "z": float(ctx.get("z", 0)),
        }
        v = float(self.fn(env))
        return int(max(0, min(self.states - 1, math.floor(v + 0.5))))


REGISTRY = {
    "life": LifeRule,
    "generations": GenerationsRule,
    "elementary": ElementaryRule,
    "totalistic": TotalisticRule,
    "cyclic": CyclicRule,
    "majority": MajorityRule,
    "immigration": ImmigrationRule,
    "stochastic_fire": StochasticFireRule,
    "excitable": ExcitableRule,
    "epidemic": EpidemicRule,
    "vegetation": VegetationRule,
    "continuous": ContinuousRule,
    "expression": ExpressionRule,
}


def build_rule(
    rule_spec: dict, states: int, *, offsets: Sequence[Sequence[int]] | None = None
) -> Rule:
    kind = rule_spec.get("type")
    if kind not in REGISTRY:
        raise SpecError("bad_rule", f"unknown rule type {kind!r}", "rule.type")
    params = {k: v for k, v in rule_spec.items() if k != "type"}
    if offsets is not None:
        # Private hint so rules whose table size depends on the neighbourhood
        # can validate their length at construction time.
        params["_offsets"] = tuple(offsets)
    rule = REGISTRY[kind](params, states)
    rule.validate()
    return rule
