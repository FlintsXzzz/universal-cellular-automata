"""Serialise experiment results to CSV (long format) and JSON."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

__all__ = ["to_csv", "to_json"]


def _param_column(path: str) -> str:
    return path.strip().replace(".", "_").replace("-", "_")


def to_csv(result: dict, path) -> str:
    """Write ``result`` in long format: one row per run generation."""
    runs = result.get("runs") or []
    config = result.get("config") or {}
    parameters = config.get("parameters") or {}
    param_paths = [str(p) for p in parameters.keys()]

    rows: list[dict] = []
    for run_idx, run in enumerate(runs, start=1):
        for sample in run.get("series") or []:
            row: dict[str, Any] = {
                "run": run_idx,
                "seed": int(run.get("seed") or 0),
                "generation": int(sample.get("generation") or 0),
                "population": int(sample.get("population") or 0),
                "density": float(sample.get("density") or 0.0),
                "entropy": float(sample.get("entropy") or 0.0),
            }
            for p in param_paths:
                row[_param_column(p)] = run.get("parameters", {}).get(p, "")
            rows.append(row)

    out_path = Path(path)
    with out_path.open("w", newline="") as fh:
        writer = csv.DictWriter(
            fh,
            fieldnames=["run", "seed", "generation", "population", "density", "entropy"]
            + [_param_column(p) for p in param_paths],
        )
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k, "") for k in writer.fieldnames})

    return str(out_path)


def to_json(result: dict, path) -> str:
    """Write ``result`` (experiment output structure) to ``path`` as JSON."""
    out_path = Path(path)
    payload = {
        "config": result.get("config") or {},
        "runs": result.get("runs") or [],
        "summary": result.get("summary") or {},
    }
    out_path.write_text(json.dumps(payload, indent=2, default=float) + "\n")
    return str(out_path)
