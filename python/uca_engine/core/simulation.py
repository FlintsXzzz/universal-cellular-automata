"""Simulation driver: state, stepping, statistics, serialisation."""

from __future__ import annotations

import itertools
import json
import math
import time
from pathlib import Path
from typing import Any, Iterable, Sequence

import numpy as np

from ..rules import build_rule
from .grid import (
    GridSpec,
    SpecError,
    axis_preimages,
    pad_grid,
    shifted_slices,
    validate_shape,
)
from .rng import Mulberry32
from .spec import load_library, validate_model

_PATTERNS_DIR = Path(__file__).resolve().parents[3] / "shared" / "patterns"


def _require_int(value: Any, code: str, message: str, path: str) -> int:
    if not isinstance(value, (int, np.integer)) or isinstance(value, (bool, np.bool_)):
        raise SpecError(code, message, path)
    return int(value)


class Simulation:
    """A cellular automaton simulation.

    Parameters
    ----------
    model:
        Model id from the shared library, or a validated model dict.
    shape:
        Grid shape, e.g. ``(height, width)`` for 2D. Defaults to the model's
        ``defaultSize``.
    seed:
        Seed for the deterministic PRNG (default 0).
    """

    def __init__(
        self,
        model: str | dict,
        shape: Sequence[int] | None = None,
        seed: int = 0,
        *,
        history_limit: int = 64,
        initialize: bool = True,
    ) -> None:
        if isinstance(model, str):
            lib = load_library()
            if model not in lib:
                raise SpecError(
                    "unknown_model", f"model {model!r} not in library", "model"
                )
            model = lib[model]
        self.model = validate_model(model)
        self.id = self.model["id"]
        self.dimensions = self.model["dimensions"]
        self.states = self.model["states"]
        self.dtype = np.float32 if self.model["dtype"] == "float32" else np.int32

        if shape is None:
            ds = self.model.get("defaultSize")
            if not ds:
                raise SpecError(
                    "missing_shape",
                    "no shape given and model has no defaultSize",
                    "shape",
                )
            keys = (
                ["width"]
                if self.dimensions == 1
                else (
                    ["height", "width"]
                    if self.dimensions == 2
                    else ["depth", "height", "width"]
                )
            )
            shape = tuple(ds[k] for k in keys)
        try:
            axes = tuple(int(s) for s in shape)
        except (TypeError, ValueError) as exc:
            raise SpecError("bad_shape", f"invalid shape {shape!r}", "shape") from exc
        self.shape = validate_shape(axes, self.dimensions)

        offsets = tuple(tuple(o) for o in self.model["_offsets"])
        self.spec = GridSpec(
            shape=self.shape,
            boundary=self.model["boundary"],
            background=float(self.model.get("background", 0)),
            offsets=offsets,
        )
        self.rule = build_rule(self.model["rule"], self.states, offsets=offsets)
        self.seed = seed
        self.rng = Mulberry32(seed)
        self.generation = 0
        self.grid = np.zeros(self.shape, dtype=self.dtype)
        self._history: list[np.ndarray] = []
        self.history_limit = history_limit
        self._axis_pre: list[list[int]] | None = None
        self.last_step_ms: float = 0.0
        self._ctx: dict[str, Any] = {"generation": 0, "rng": self.rng}
        self._init_cfg = dict(self.model.get("initialization") or {"type": "empty"})
        if initialize:
            self.reset()

    # ------------------------------------------------------------------ init
    def _init_cfg_resolved(self, cfg: dict | None) -> dict:
        return dict(self._init_cfg if cfg is None else cfg)

    def _coerce_states(self, data: Any, path: str) -> np.ndarray:
        """Validate ingress states before any narrowing cast (SEMANTICS 9)."""
        try:
            raw = np.asarray(data)
        except (TypeError, ValueError) as exc:
            raise SpecError("bad_state", f"invalid state data: {exc}", path) from exc
        if raw.ndim == 0:
            raise SpecError("bad_state", "state data must be a sequence", path)
        flat = raw.reshape(-1)
        upper = self.states - 1
        if self.dtype is np.float32:
            if not np.issubdtype(raw.dtype, np.number):
                raise SpecError("bad_state", "state values must be numbers", path)
            values = flat.astype(np.float64, copy=False)
            if not np.all(np.isfinite(values)):
                raise SpecError("bad_state", "state values must be finite", path)
            if np.any(values < 0) or np.any(values > upper):
                raise SpecError(
                    "bad_state", f"state values must be in [0, {upper}]", path
                )
            return values.astype(np.float32)
        if np.issubdtype(raw.dtype, np.floating):
            if not np.all(np.isfinite(flat)) or np.any(flat != np.floor(flat)):
                raise SpecError("bad_state", "state values must be integers", path)
        elif not (
            np.issubdtype(raw.dtype, np.integer) or np.issubdtype(raw.dtype, np.bool_)
        ):
            raise SpecError("bad_state", "state values must be integers", path)
        values = flat.astype(np.int64, copy=False)
        if np.any(values < 0) or np.any(values > upper):
            raise SpecError("bad_state", f"state values must be in [0, {upper}]", path)
        return values.astype(np.int32)

    def initialize(self, cfg: dict | None = None) -> "Simulation":
        cfg = self._init_cfg_resolved(cfg)
        kind = cfg.get("type", "empty")
        n = self.spec.cell_count
        g = np.zeros(self.shape, dtype=self.dtype)
        if kind == "empty":
            g[...] = self.spec.background
        elif kind == "uniform":
            g[...] = cfg.get("value", 1)
        elif kind == "random":
            density = float(cfg.get("density", 0.3))
            g[...] = (self.rng.randoms(n).reshape(self.shape) < density).astype(
                self.dtype
            )
        elif kind == "random_states":
            density = float(cfg.get("density", 1.0))
            r = self.rng.randoms(n).reshape(self.shape)
            vals = np.floor(r * self.states).astype(self.dtype)
            vals = np.minimum(vals, self.states - 1)
            if density < 1.0:
                r2 = self.rng.randoms(n).reshape(self.shape)
                vals = np.where(r2 < density, vals, 0).astype(self.dtype)
            g[...] = vals
        elif kind == "noise":
            if self.dtype is not np.float32:
                raise SpecError(
                    "bad_init",
                    "noise initialization requires a float32 model",
                    "initialization",
                )
            amp = float(cfg.get("amplitude", 0.5))
            g[...] = (self.rng.randoms(n).reshape(self.shape) * amp).astype(self.dtype)
        elif kind == "centered":
            w = int(cfg.get("width", 1))
            h = int(cfg.get("height", w))
            val = cfg.get("value", 1)
            if self.dimensions == 1:
                start = (self.shape[0] - w) // 2
                g[max(0, start) : max(0, start) + w] = val
            elif self.dimensions == 2:
                y0 = (self.shape[0] - h) // 2
                x0 = (self.shape[1] - w) // 2
                g[max(0, y0) : max(0, y0) + h, max(0, x0) : max(0, x0) + w] = val
            else:
                raise SpecError(
                    "bad_init",
                    "3D centered initialization is not defined by the contract",
                    "initialization",
                )
        elif kind == "pattern":
            if self.dimensions != 2:
                raise SpecError(
                    "bad_init",
                    "pattern initialization is 2D only",
                    "initialization",
                )
            self._apply_pattern(cfg, g)
        elif kind == "from_array":
            data = cfg.get("data")
            if data is None:
                raise SpecError(
                    "bad_init", "from_array requires data", "initialization.data"
                )
            arr = self._coerce_states(data, "initialization.data")
            if arr.size != n:
                raise SpecError(
                    "bad_init",
                    f"data length {arr.size} != cell count {n}",
                    "initialization.data",
                )
            g[...] = arr.reshape(self.shape)
        else:
            raise SpecError(
                "bad_init",
                f"unknown initialization type {kind!r}",
                "initialization.type",
            )
        self.grid = g
        self.generation = 0
        self._history.clear()
        return self

    def _apply_pattern(self, cfg: dict, g: np.ndarray) -> None:
        name = cfg.get("name")
        if not name:
            raise SpecError(
                "bad_init",
                "pattern initialization requires a name",
                "initialization.name",
            )
        # The name is user input: never let it escape the patterns directory
        # (e.g. "../../etc/passwd" or an absolute path).
        patterns_dir = _PATTERNS_DIR.resolve()
        path = (patterns_dir / f"{name}.json").resolve()
        if not path.is_relative_to(patterns_dir):
            raise SpecError(
                "bad_init",
                f"pattern name {name!r} escapes the patterns directory",
                "initialization.name",
            )
        if not path.exists():
            raise SpecError(
                "bad_init", f"unknown pattern {name!r}", "initialization.name"
            )
        pat = json.loads(path.read_text())
        cells = pat.get("cells", [])
        ox = int(cfg.get("x", 0))
        oy = int(cfg.get("y", 0))
        val = cfg.get("value", 1)
        for cx, cy in cells:
            x, y = ox + cx, oy + cy
            if 0 <= y < self.shape[0] and 0 <= x < self.shape[1]:
                g[y, x] = val

    def reset(self) -> "Simulation":
        return self.initialize()

    def clear(self) -> "Simulation":
        self.grid[...] = 0
        self.generation = 0
        self._history.clear()
        return self

    def randomize(self, density: float = 0.3) -> "Simulation":
        self.initialize({"type": "random", "density": density})
        return self

    # ------------------------------------------------------------------ step
    def step(self, n: int = 1) -> "Simulation":
        for _ in range(int(n)):
            t0 = time.perf_counter()
            self._push_history()
            self._ctx["generation"] = self.generation
            self.rule.begin_generation(self.spec, self._ctx)
            if self.model["update"] == "synchronous":
                self.grid = self._step_sync()
            elif self.model["update"] == "sequential":
                self.grid = self._step_cellwise(order=None)
            else:
                self.grid = self._step_cellwise(order="random")
            self.generation += 1
            self.last_step_ms = (time.perf_counter() - t0) * 1000.0
        return self

    def _push_history(self) -> None:
        if self.history_limit <= 0:
            return
        # History is a convenience, not a reason to exhaust memory: cap the
        # number of retained frames by a byte budget as well as by count.
        budget_frames = (256 * 1024 * 1024) // max(1, self.grid.nbytes)
        limit = min(self.history_limit, budget_frames)
        if limit <= 0:
            return
        self._history.append(self.grid.copy())
        while len(self._history) > limit:
            self._history.pop(0)

    def can_step_back(self) -> bool:
        return bool(self._history)

    def step_back(self) -> "Simulation":
        if not self._history:
            raise SpecError("no_history", "no previous generation available", "history")
        self.grid = self._history.pop()
        self.generation = max(0, self.generation - 1)
        return self

    def _step_sync(self) -> np.ndarray:
        padded = pad_grid(self.grid, self.spec)
        return self.rule.step_sync(self.grid, padded, self.spec, self._ctx)

    def _step_cellwise(self, order: str | None) -> np.ndarray:
        """Sequential or random-order update with immediate visibility."""
        grid = self.grid.copy()
        padded = pad_grid(grid, self.spec)
        pads = self.spec.pad_width()
        shape = self.shape
        n = self.spec.cell_count
        # Padded positions that alias each canonical cell. Every alias must be
        # updated on write so later cells see immediate visibility through the
        # boundary halo (periodic/reflective/clamp).
        if self._axis_pre is None:
            self._axis_pre = [
                axis_preimages(int(shape[a]), pads[a][0], self.spec.boundary)
                for a in range(self.dimensions)
            ]
        axis_pre = self._axis_pre
        if order == "random":
            perm = list(range(n))
            # Fisher-Yates, descending, using the deterministic PRNG.
            for i in range(n - 1, 0, -1):
                j = int(self.rng.random() * (i + 1))
                perm[i], perm[j] = perm[j], perm[i]
        else:
            perm = range(n)

        # Coordinates for each flat index, cached for speed.
        if self.dimensions == 1:
            coords = [(i,) for i in range(n)]
        elif self.dimensions == 2:
            w = shape[1]
            coords = [(i // w, i % w) for i in range(n)]
        else:
            wh = shape[1] * shape[2]
            coords = [
                (i // wh, (i // shape[2]) % shape[1], i % shape[2]) for i in range(n)
            ]

        ctx = self._ctx
        for idx in perm:
            c = coords[idx]
            nbrs = []
            for off in self.spec.offsets:
                sl = tuple(
                    slice(pads[a][0] + c[a] + off[a], pads[a][0] + c[a] + off[a] + 1)
                    for a in range(self.dimensions)
                )
                nbrs.append(int(padded[sl].item()))
            # Axis order is (depth, height, width) in 3D, (height, width) in 2D
            # and (width,) in 1D, so x is the last axis, y the one before it and
            # z the first. See docs/SEMANTICS.md 5.11.
            ctx["x"] = c[-1]
            ctx["y"] = c[-2] if self.dimensions >= 2 else 0
            ctx["z"] = c[0] if self.dimensions == 3 else 0
            ctx["i"] = idx
            new = self.rule.cell_value(int(grid[c]), nbrs, ctx)
            grid[c] = new
            for pos in itertools.product(
                *(axis_pre[a][c[a]] for a in range(self.dimensions))
            ):
                padded[pos] = new
        return grid

    def run(self, steps: int = 100) -> "Simulation":
        return self.step(steps)

    # ------------------------------------------------------------------ stats
    def statistics(self) -> dict:
        flat = self.grid.reshape(-1)
        if self.dtype is np.float32:
            pop = int(np.count_nonzero(flat != 0))
            counts = [int(flat.size - pop), pop]
        else:
            counts_arr = np.bincount(
                flat.astype(np.int64, copy=False), minlength=self.states
            )[: self.states]
            counts = [int(c) for c in counts_arr]
            pop = int(flat.size - counts[0])
        total = flat.size
        ent = 0.0
        for c in counts:
            if c:
                p = c / total
                ent -= p * math.log2(p)
        return {
            "generation": self.generation,
            "population": pop,
            "density": pop / total,
            "stateCounts": counts,
            "entropy": ent,
            "durationMs": self.last_step_ms,
        }

    def to_dict(self) -> dict:
        return {
            "model": self.id,
            "shape": list(self.shape),
            "dtype": self.model["dtype"],
            "generation": self.generation,
            "seed": self.seed,
            "rngState": self.rng.get_state(),
            "data": [
                round(float(v), 6) if self.dtype is np.float32 else int(v)
                for v in self.grid.reshape(-1)
            ],
        }

    @classmethod
    def from_dict(cls, payload: dict, model: str | dict | None = None) -> "Simulation":
        seed = _require_int(
            payload.get("seed", 0), "bad_seed", "seed must be an int", "seed"
        )
        # The payload supplies the grid: constructing with initialisation would
        # consume PRNG draws and break seed-only restoration.
        sim = cls(
            model or payload["model"],
            tuple(payload["shape"]),
            seed=seed,
            initialize=False,
        )
        if "rngState" in payload:
            state = _require_int(
                payload["rngState"],
                "bad_rng_state",
                "rngState must be an int",
                "rngState",
            )
            sim.rng.set_state(state)
        arr = sim._coerce_states(payload["data"], "data")
        if arr.size != sim.spec.cell_count:
            raise SpecError("bad_state", "state length mismatch", "data")
        sim.grid = arr.reshape(sim.shape)
        generation = _require_int(
            payload.get("generation", 0),
            "bad_generation",
            "generation must be an int",
            "generation",
        )
        if generation < 0:
            raise SpecError(
                "bad_generation", "generation must be non-negative", "generation"
            )
        sim.generation = generation
        return sim

    def save(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps(self.to_dict()))

    def __repr__(self) -> str:  # pragma: no cover - convenience
        return f"<Simulation {self.id} shape={self.shape} gen={self.generation}>"
