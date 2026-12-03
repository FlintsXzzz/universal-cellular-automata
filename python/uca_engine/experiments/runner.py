"""Parameter sweep runner: sweep parameter combinations x seeds."""

from __future__ import annotations

import itertools
from typing import Any

import numpy as np

from ..core import Simulation
from ..core.grid import SpecError, validate_shape
from ..core.spec import load_library
from .parameters import set_parameter

__all__ = ["run_experiment"]


def _resolve_shape(config: dict, model: dict) -> tuple[int, ...]:
    shape = config.get("shape")
    if shape is None:
        ds = model.get("defaultSize") or {}
        keys = (
            ["width"]
            if int(model.get("dimensions") or 1) == 1
            else (
                ["height", "width"]
                if int(model.get("dimensions") or 2) == 2
                else ["depth", "height", "width"]
            )
        )
        shape = tuple(int(ds[k]) for k in keys if k in ds)
    if isinstance(shape, str):
        parts = [p for p in shape.replace(",", "x").lower().split("x") if p.strip()]
        shape = tuple(int(float(p)) for p in parts)
    return validate_shape(
        tuple(int(s) for s in shape), int(model.get("dimensions") or 1)
    )


def run_experiment(config: dict) -> dict:
    """Run a parameter sweep and collect per-run statistics time series.

    Config keys: ``model``, ``shape``, ``seeds``, ``generations``,
    ``parameters`` (``{dotted.path: [values]}``) and ``record_every``.
    """
    model_id = str(config.get("model") or "")
    lib = load_library()
    if model_id not in lib:
        raise SpecError("unknown_model", f"model {model_id!r} not in library", "model")
    model = dict(lib[model_id])
    shape = _resolve_shape(config, model)
    seeds = [int(s) for s in (config.get("seeds") or [0])]
    generations = int(config.get("generations") or 1)
    parameters = dict(config.get("parameters") or {})
    record_every = int(config.get("record_every") or 1)

    paths = list(parameters.keys())
    value_lists: list[list[Any]] = []
    for p in paths:
        vals = parameters[p]
        if not isinstance(vals, (list, tuple)) or len(vals) == 0:
            raise SpecError(
                "bad_parameter",
                f"parameter {p!r} needs a non-empty list of values",
                "parameters",
            )
        value_lists.append(list(vals))

    combos: list[dict[str, Any]] = (
        [dict(zip(paths, vals)) for vals in itertools.product(*value_lists)]
        if value_lists
        else [{}]
    )

    runs: list[dict] = []
    for combo in combos:
        run_model = dict(model)
        applied: dict[str, Any] = {}
        for p, v in combo.items():
            run_model = set_parameter(run_model, p, v)
            applied[p] = v
        for seed in seeds:
            sim = Simulation(run_model, shape=shape, seed=seed)
            series: list[dict] = []
            for i in range(generations):
                sim.step()
                st = sim.statistics()
                if record_every > 1 and (i + 1) % record_every != 0:
                    continue
                series.append(
                    {
                        "generation": int(st["generation"]),
                        "population": int(st["population"]),
                        "density": float(st["density"]),
                        "stateCounts": [int(c) for c in st["stateCounts"]],
                        "entropy": float(st["entropy"]),
                    }
                )
            runs.append(
                {"seed": int(seed), "parameters": dict(applied), "series": series}
            )

    samples = [s for r in runs for s in r["series"]]

    def _mean(vals: list[float]) -> float:
        return float(sum(vals) / len(vals)) if vals else 0.0

    def _stdev(vals: list[float]) -> float:
        if len(vals) < 2:
            return 0.0
        m = _mean(vals)
        return float((sum((v - m) ** 2 for v in vals) / (len(vals) - 1)) ** 0.5)

    summary = {
        "mean_population": _mean([float(s["population"]) for s in samples]),
        "stdev_population": _stdev([float(s["population"]) for s in samples]),
        "mean_density": _mean([float(s["density"]) for s in samples]),
        "stdev_density": _stdev([float(s["density"]) for s in samples]),
        "mean_entropy": _mean([float(s["entropy"]) for s in samples]),
        "stdev_entropy": _stdev([float(s["entropy"]) for s in samples]),
    }

    return {"config": config, "runs": runs, "summary": summary}
