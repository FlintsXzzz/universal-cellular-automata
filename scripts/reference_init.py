"""Independent naive initialisation oracle (SEMANTICS section 6).

Deliberately flat lists and explicit loops. It does not import ``uca_engine`` or
the TypeScript engine. The PRNG is ``reference_impl.Rng`` so that draw order is
the same independent stream used by the step oracle.

Unsupported by the normative contract (raises ``ReferenceInitError``):

- ``noise`` on a non-float32 model (the contract defines it only for continuous
  models);
- ``centered`` in 3D (the contract defines a 2D ``w x h`` patch only);
- ``pattern`` outside 2D (patterns are 2D);
- every unknown kind.
"""

from __future__ import annotations

import json
from pathlib import Path

from reference_impl import Rng

ROOT = Path(__file__).resolve().parents[1]
PATTERNS = ROOT / "shared" / "patterns"


class ReferenceInitError(ValueError):
    pass


def _cell_count(shape):
    n = 1
    for size in shape:
        n *= int(size)
    return n


def initial_grid(model, shape, cfg, seed=0):
    """Return ``(flat_grid, draws)`` for a validated model and init config."""
    shape = [int(s) for s in shape]
    dims = len(shape)
    n = _cell_count(shape)
    dtype = model.get("dtype", "int32")
    states = int(model.get("states", 2))
    kind = cfg.get("type", "empty")
    rng = Rng(int(seed))
    draws = 0

    def rand():
        nonlocal draws
        draws += 1
        return rng.random()

    if kind == "empty":
        out = [0] * n
    elif kind == "uniform":
        out = [cfg.get("value", 1)] * n
    elif kind == "random":
        density = float(cfg.get("density", 0.3))
        out = [1 if rand() < density else 0 for _ in range(n)]
    elif kind == "random_states":
        density = float(cfg.get("density", 1.0))
        out = [min(int(rand() * states), states - 1) for _ in range(n)]
        if density < 1.0:
            keep = [rand() < density for _ in range(n)]
            out = [v if k else 0 for v, k in zip(out, keep)]
    elif kind == "noise":
        if dtype != "float32":
            raise ReferenceInitError(
                "noise is defined only for continuous (float32) models"
            )
        amp = float(cfg.get("amplitude", 0.5))
        out = [rand() * amp for _ in range(n)]
    elif kind == "centered":
        if dims == 3:
            raise ReferenceInitError(
                "3D centered is not defined by the contract (2D w x h only)"
            )
        width = int(cfg.get("width", 1))
        height = int(cfg.get("height", width))
        value = cfg.get("value", 1)
        out = [0] * n
        if dims == 1:
            start = (shape[0] - width) // 2
            for x in range(max(0, start), min(shape[0], max(0, start) + width)):
                out[x] = value
        else:
            y0 = (shape[0] - height) // 2
            x0 = (shape[1] - width) // 2
            for y in range(max(0, y0), min(shape[0], max(0, y0) + height)):
                for x in range(max(0, x0), min(shape[1], max(0, x0) + width)):
                    out[y * shape[1] + x] = value
    elif kind == "pattern":
        if dims != 2:
            raise ReferenceInitError("pattern initialisation is 2D only")
        name = cfg.get("name")
        if not name:
            raise ReferenceInitError("pattern initialisation requires a name")
        path = PATTERNS / f"{name}.json"
        if not path.exists():
            raise ReferenceInitError(f"unknown pattern {name!r}")
        cells = json.loads(path.read_text()).get("cells", [])
        ox = int(cfg.get("x", 0))
        oy = int(cfg.get("y", 0))
        value = cfg.get("value", 1)
        out = [0] * n
        h, w = shape
        for cx, cy in cells:
            x, y = ox + int(cx), oy + int(cy)
            if 0 <= y < h and 0 <= x < w:
                out[y * w + x] = value
    else:
        raise ReferenceInitError(f"unknown initialization type {kind!r}")
    return out, draws
