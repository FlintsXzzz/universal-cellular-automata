"""Model specification loading and validation (docs/SEMANTICS.md 9)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .grid import SpecError, expand_offsets, validate_shape

_REPO_ROOT = Path(__file__).resolve().parents[3]
SHARED_MODELS = _REPO_ROOT / "shared" / "models"
SHARED_SCHEMAS = _REPO_ROOT / "shared" / "schemas"

ALLOWED_BOUNDARY = {"periodic", "dead", "reflective", "clamp"}
ALLOWED_UPDATE = {"synchronous", "sequential", "random"}
ALLOWED_DTYPE = {"int32", "float32"}
# Mirrors uca_engine.rules.REGISTRY; duplicated to keep spec.py import-cycle free.
# tests/test_validation.py asserts the two stay in sync.
KNOWN_RULE_TYPES = {
    "life",
    "generations",
    "elementary",
    "totalistic",
    "cyclic",
    "majority",
    "immigration",
    "stochastic_fire",
    "excitable",
    "epidemic",
    "vegetation",
    "continuous",
    "expression",
}


def _require(obj: dict, key: str, path: str) -> Any:
    if key not in obj:
        raise SpecError(
            "missing_field", f"required field {key!r} is missing", path or key
        )
    return obj[key]


def validate_model(raw: dict) -> dict:
    """Validate a model dict; return a normalised copy.

    Raises ``SpecError`` with a machine-readable code. Never mutates input.

    Also accepts any object exposing ``to_dict()`` (the ``models`` package uses
    that to provide ``Simulation(model=GameOfLife())``), so callers do not have to
    know which spelling of a model they were handed.
    """
    to_dict = getattr(raw, "to_dict", None)
    if callable(to_dict) and not isinstance(raw, dict):
        raw = to_dict()
    if not isinstance(raw, dict):
        raise SpecError("bad_model", "model must be a JSON object", "")
    model = dict(raw)

    mid = _require(model, "id", "id")
    if not isinstance(mid, str) or not mid:
        raise SpecError("bad_model", "id must be a non-empty string", "id")
    name = _require(model, "name", "name")
    if not isinstance(name, str) or not name:
        raise SpecError("bad_model", "name must be a non-empty string", "name")

    dims = _require(model, "dimensions", "dimensions")
    if dims not in (1, 2, 3):
        raise SpecError(
            "bad_model", f"dimensions must be 1, 2 or 3, got {dims!r}", "dimensions"
        )

    states = _require(model, "states", "states")
    if not isinstance(states, int) or not (2 <= states <= 65536):
        raise SpecError(
            "bad_model", f"states must be an int in 2..65536, got {states!r}", "states"
        )

    dtype = model.get("dtype", "int32")
    if dtype not in ALLOWED_DTYPE:
        raise SpecError(
            "bad_model", f"dtype must be one of {sorted(ALLOWED_DTYPE)}", "dtype"
        )
    model["dtype"] = dtype

    nbh = _require(model, "neighborhood", "neighborhood")
    if not isinstance(nbh, dict) or "type" not in nbh:
        raise SpecError(
            "bad_model", "neighborhood must be an object with a type", "neighborhood"
        )
    offsets = expand_offsets(
        dims,
        nbh["type"],
        int(nbh.get("radius", 1)),
        nbh.get("offsets"),
    )
    model["_offsets"] = offsets

    boundary = _require(model, "boundary", "boundary")
    if boundary not in ALLOWED_BOUNDARY:
        raise SpecError(
            "unknown_boundary",
            f"boundary must be one of {sorted(ALLOWED_BOUNDARY)}",
            "boundary",
        )

    update = _require(model, "update", "update")
    if update not in ALLOWED_UPDATE:
        raise SpecError(
            "unknown_update",
            f"update must be one of {sorted(ALLOWED_UPDATE)}",
            "update",
        )

    rule = _require(model, "rule", "rule")
    if not isinstance(rule, dict) or "type" not in rule:
        raise SpecError("bad_model", "rule must be an object with a type", "rule")
    if rule["type"] not in KNOWN_RULE_TYPES:
        raise SpecError(
            "unknown_rule_type",
            f"unknown rule type {rule['type']!r}; expected one of "
            f"{sorted(KNOWN_RULE_TYPES)}",
            "rule.type",
        )

    if rule["type"] == "life" and states != 2:
        raise SpecError("bad_model", "life rule requires states == 2", "states")
    if rule["type"] == "elementary":
        if dims != 1 or states != 2:
            raise SpecError(
                "bad_model",
                "elementary rule requires dimensions == 1 and states == 2",
                "rule",
            )
        if len(offsets) != 2:
            raise SpecError(
                "bad_model", "elementary rule requires 2 offsets", "neighborhood"
            )
    if rule["type"] == "generations" and states < 3:
        raise SpecError("bad_model", "generations rule requires states >= 3", "states")

    bg = model.get("background", 0)
    if not isinstance(bg, (int, float)):
        raise SpecError("bad_model", "background must be a number", "background")
    model["background"] = bg

    if "parameters" in model and not isinstance(model["parameters"], dict):
        raise SpecError("bad_model", "parameters must be an object", "parameters")

    ds = model.get("defaultSize", {})
    if ds:
        shape_keys = (
            ["width"]
            if dims == 1
            else (["height", "width"] if dims == 2 else ["depth", "height", "width"])
        )
        shape = tuple(int(ds[k]) for k in shape_keys if k in ds)
        if shape:
            validate_shape(shape, dims)
    return model


def load_model_file(path: str | Path) -> dict:
    p = Path(path)
    try:
        raw = json.loads(p.read_text())
    except json.JSONDecodeError as exc:
        raise SpecError(
            "bad_json", f"{p.name}: {exc.msg} at line {exc.lineno}", str(p)
        ) from exc
    return validate_model(raw)


def load_library(directory: str | Path | None = None) -> dict[str, dict]:
    d = Path(directory) if directory else SHARED_MODELS
    lib: dict[str, dict] = {}
    if not d.exists():
        return lib
    for p in sorted(d.glob("*.json")):
        model = load_model_file(p)
        lib[model["id"]] = model
    return lib
