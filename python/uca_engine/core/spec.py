"""Model specification loading and validation (docs/SEMANTICS.md 9)."""

from __future__ import annotations

import itertools
import json
import math
import re
from pathlib import Path
from typing import Any, Callable

from .grid import SpecError, expand_offsets, validate_shape

_REPO_ROOT = Path(__file__).resolve().parents[3]
SHARED_MODELS = _REPO_ROOT / "shared" / "models"

ALLOWED_BOUNDARY = {"periodic", "dead", "reflective", "clamp"}
ALLOWED_UPDATE = {"synchronous", "sequential", "random"}
ALLOWED_DTYPE = {"int32", "float32"}
ALLOWED_CATEGORY = {
    "classical",
    "elementary",
    "complex",
    "continuous",
    "scientific",
    "custom",
}
ALLOWED_MODEL_KEYS = {
    "id",
    "name",
    "category",
    "description",
    "reference",
    "dimensions",
    "states",
    "dtype",
    "neighborhood",
    "boundary",
    "background",
    "update",
    "rule",
    "initialization",
    "parameters",
    "defaultSize",
}
ALLOWED_NEIGHBORHOOD_KEYS = {"type", "radius", "offsets"}
_ID_RE = re.compile(r"^[a-z0-9_]+$")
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


def _is_int(value: Any) -> bool:
    """JSON integers only: refuse bools and float-shaped integers."""
    return isinstance(value, int) and not isinstance(value, bool)


def _require(obj: dict, key: str, path: str) -> Any:
    if key not in obj:
        raise SpecError(
            "missing_field", f"required field {key!r} is missing", path or key
        )
    return obj[key]


# ---------------------------------------------------------------------------
# Field validators. validate_model composes these; each owns one concern.
# ---------------------------------------------------------------------------


def _reject_unknown_fields(model: dict) -> None:
    # The shared schema closes the top level; internal keys (``_offsets``) are
    # added by this validator and are allowed on re-validation.
    unknown = sorted(
        k for k in model if not k.startswith("_") and k not in ALLOWED_MODEL_KEYS
    )
    if unknown:
        raise SpecError("bad_model", f"unknown model field(s) {unknown}", unknown[0])


def _validate_identity(model: dict) -> None:
    mid = _require(model, "id", "id")
    if not isinstance(mid, str) or not 2 <= len(mid) <= 64 or _ID_RE.match(mid) is None:
        raise SpecError(
            "bad_model",
            "id must match ^[a-z0-9_]+$ and be 2..64 characters",
            "id",
        )
    name = _require(model, "name", "name")
    if not isinstance(name, str) or not name or len(name) > 120:
        raise SpecError(
            "bad_model", "name must be a string of 1..120 characters", "name"
        )
    category = model.get("category")
    if category is not None and category not in ALLOWED_CATEGORY:
        raise SpecError(
            "bad_model",
            f"category must be one of {sorted(ALLOWED_CATEGORY)}",
            "category",
        )
    for key, limit in (("description", 2000), ("reference", 500)):
        value = model.get(key)
        if value is not None and (not isinstance(value, str) or len(value) > limit):
            raise SpecError(
                "bad_model",
                f"{key} must be a string of at most {limit} characters",
                key,
            )


def _validate_dimensions(model: dict) -> int:
    dims = _require(model, "dimensions", "dimensions")
    if not _is_int(dims) or dims not in (1, 2, 3):
        raise SpecError(
            "bad_dimensions",
            f"dimensions must be an int in 1..3, got {dims!r}",
            "dimensions",
        )
    return dims


def _validate_states(model: dict) -> int:
    states = _require(model, "states", "states")
    if not _is_int(states) or not (2 <= states <= 65536):
        raise SpecError(
            "bad_model", f"states must be an int in 2..65536, got {states!r}", "states"
        )
    return states


def _validate_dtype(model: dict) -> str:
    dtype = model.get("dtype", "int32")
    if dtype not in ALLOWED_DTYPE:
        raise SpecError(
            "bad_model", f"dtype must be one of {sorted(ALLOWED_DTYPE)}", "dtype"
        )
    model["dtype"] = dtype
    return dtype


def _validate_neighborhood(model: dict, dims: int) -> list[tuple[int, ...]]:
    nbh = _require(model, "neighborhood", "neighborhood")
    if not isinstance(nbh, dict) or "type" not in nbh:
        raise SpecError(
            "bad_model", "neighborhood must be an object with a type", "neighborhood"
        )
    unknown_nbh = sorted(set(nbh) - ALLOWED_NEIGHBORHOOD_KEYS)
    if unknown_nbh:
        raise SpecError(
            "bad_neighborhood",
            f"unknown neighborhood field(s) {unknown_nbh}",
            "neighborhood",
        )
    radius = nbh.get("radius", 1)
    if not _is_int(radius):
        raise SpecError(
            "bad_neighborhood",
            f"radius must be an integer, got {radius!r}",
            "neighborhood.radius",
        )
    if nbh["type"] == "custom":
        custom = nbh.get("offsets")
        if custom is not None:
            if isinstance(custom, (str, bytes)):
                raise SpecError(
                    "bad_neighborhood",
                    "neighborhood.offsets must be a list of offset lists",
                    "neighborhood.offsets",
                )
            try:
                entries = list(custom)
            except TypeError as exc:
                raise SpecError(
                    "bad_neighborhood",
                    "neighborhood.offsets must be iterable",
                    "neighborhood.offsets",
                ) from exc
            for entry in entries:
                if isinstance(entry, (str, bytes)):
                    raise SpecError(
                        "bad_neighborhood",
                        f"offset {entry!r} must be a list of integers",
                        "neighborhood.offsets",
                    )
                try:
                    components = list(entry)
                except TypeError as exc:
                    raise SpecError(
                        "bad_neighborhood",
                        f"offset {entry!r} must be a sequence of integers",
                        "neighborhood.offsets",
                    ) from exc
                for component in components:
                    if not _is_int(component):
                        raise SpecError(
                            "bad_neighborhood",
                            f"offset component {component!r} must be an integer",
                            "neighborhood.offsets",
                        )
    return expand_offsets(dims, nbh["type"], radius, nbh.get("offsets"))


def _validate_boundary(model: dict) -> str:
    boundary = _require(model, "boundary", "boundary")
    if boundary not in ALLOWED_BOUNDARY:
        raise SpecError(
            "unknown_boundary",
            f"boundary must be one of {sorted(ALLOWED_BOUNDARY)}",
            "boundary",
        )
    return boundary


def _validate_update(model: dict) -> str:
    update = _require(model, "update", "update")
    if update not in ALLOWED_UPDATE:
        raise SpecError(
            "unknown_update",
            f"update must be one of {sorted(ALLOWED_UPDATE)}",
            "update",
        )
    return update


# ---------------------------------------------------------------------------
# Per-rule checks, dispatched by rule type.
# ---------------------------------------------------------------------------

RuleCheck = Callable[..., None]


def _check_life(
    rule: dict, *, states: int, dtype: str, update: str, offsets: list, dims: int
) -> None:
    if states != 2:
        raise SpecError("bad_model", "life rule requires states == 2", "states")


def _check_generations(
    rule: dict, *, states: int, dtype: str, update: str, offsets: list, dims: int
) -> None:
    if states < 3:
        raise SpecError("bad_model", "generations rule requires states >= 3", "states")


def _check_three_states(
    rule: dict, *, states: int, dtype: str, update: str, offsets: list, dims: int
) -> None:
    if states != 3:
        raise SpecError(
            "bad_model", f"{rule['type']} rule requires states == 3", "states"
        )


def _check_vegetation(
    rule: dict, *, states: int, dtype: str, update: str, offsets: list, dims: int
) -> None:
    if states != 2:
        raise SpecError("bad_model", "vegetation rule requires states == 2", "states")


def _check_excitable(
    rule: dict, *, states: int, dtype: str, update: str, offsets: list, dims: int
) -> None:
    if states < 3:
        raise SpecError("bad_model", "excitable rule requires states >= 3", "states")


def _check_elementary(
    rule: dict, *, states: int, dtype: str, update: str, offsets: list, dims: int
) -> None:
    if dims != 1 or states != 2:
        raise SpecError(
            "bad_model",
            "elementary rule requires dimensions == 1 and states == 2",
            "rule",
        )
    if [tuple(o) for o in offsets] != [(-1,), (1,)]:
        raise SpecError(
            "bad_neighborhood",
            "elementary rule requires offsets exactly [(-1,), (1,)]",
            "neighborhood.offsets",
        )
    code = rule.get("code", 30)
    if not _is_int(code) or not 0 <= code <= 255:
        raise SpecError(
            "bad_rule", f"elementary code {code!r} outside 0..255", "rule.code"
        )


def _check_cyclic(
    rule: dict, *, states: int, dtype: str, update: str, offsets: list, dims: int
) -> None:
    threshold = rule.get("threshold", 1)
    if not _is_int(threshold) or threshold < 1:
        raise SpecError(
            "bad_rule",
            f"cyclic threshold {threshold!r} must be an int >= 1",
            "rule.threshold",
        )


def _check_totalistic(
    rule: dict, *, states: int, dtype: str, update: str, offsets: list, dims: int
) -> None:
    table = rule.get("table")
    if not isinstance(table, (list, tuple)) or not table:
        raise SpecError("bad_rule", "totalistic rule requires a table", "rule.table")
    expected = (
        len(offsets) * (states - 1)
        + 1
        + (states - 1 if bool(rule.get("include_center", False)) else 0)
    )
    if len(table) != expected:
        raise SpecError(
            "bad_rule",
            f"totalistic table has {len(table)} entries, expected {expected}",
            "rule.table",
        )


def _check_continuous(
    rule: dict, *, states: int, dtype: str, update: str, offsets: list, dims: int
) -> None:
    if dtype != "float32":
        raise SpecError("bad_model", "continuous rule requires dtype float32", "dtype")
    if update != "synchronous":
        raise SpecError(
            "bad_model", "continuous rule requires synchronous update", "update"
        )
    sigma = rule.get("sigma", 0.017)
    if (
        isinstance(sigma, bool)
        or not isinstance(sigma, (int, float))
        or not math.isfinite(sigma)
        or sigma <= 0
    ):
        raise SpecError("bad_rule", f"sigma {sigma!r} must be > 0", "rule.sigma")
    kernel_radius = rule.get("radius", 13)
    if (
        isinstance(kernel_radius, bool)
        or not isinstance(kernel_radius, (int, float))
        or not math.isfinite(kernel_radius)
        or not 0 < kernel_radius <= 64
    ):
        raise SpecError(
            "bad_rule",
            f"continuous radius {kernel_radius!r} must be in (0, 64]",
            "rule.radius",
        )
    # The kernel is sampled on the model's neighbourhood offsets (§5.10), so
    # the neighbourhood must cover the whole Euclidean ball |d| <= R.
    present = set(offsets)
    reach = math.ceil(kernel_radius)
    zero = (0,) * dims
    for point in itertools.product(range(-reach, reach + 1), repeat=dims):
        if point == zero:
            continue
        if (
            math.sqrt(sum(v * v for v in point)) <= kernel_radius
            and point not in present
        ):
            raise SpecError(
                "bad_rule",
                f"continuous kernel requires the neighbourhood to cover every "
                f"|d| <= {kernel_radius}; missing {list(point)}",
                "neighborhood",
            )


def _check_expression(
    rule: dict, *, states: int, dtype: str, update: str, offsets: list, dims: int
) -> None:
    from ..rules.expression import compile_expression

    src = rule.get("source") or rule.get("expression")
    if not isinstance(src, str) or not src.strip():
        raise SpecError("bad_rule", "expression rule requires 'source'", "rule.source")
    compile_expression(src)


def _check_none(
    rule: dict, *, states: int, dtype: str, update: str, offsets: list, dims: int
) -> None:
    pass


RULE_CHECKS: dict[str, RuleCheck] = {
    "life": _check_life,
    "generations": _check_generations,
    "elementary": _check_elementary,
    "totalistic": _check_totalistic,
    "cyclic": _check_cyclic,
    "majority": _check_none,
    "immigration": _check_three_states,
    "stochastic_fire": _check_three_states,
    "excitable": _check_excitable,
    "epidemic": _check_three_states,
    "vegetation": _check_vegetation,
    "continuous": _check_continuous,
    "expression": _check_expression,
}


def _validate_rule(
    model: dict,
    *,
    dims: int,
    states: int,
    dtype: str,
    update: str,
    offsets: list,
) -> None:
    rule = _require(model, "rule", "rule")
    if not isinstance(rule, dict) or "type" not in rule:
        raise SpecError("bad_model", "rule must be an object with a type", "rule")
    rtype = rule["type"]
    if rtype not in KNOWN_RULE_TYPES:
        raise SpecError(
            "unknown_rule_type",
            f"unknown rule type {rtype!r}; expected one of {sorted(KNOWN_RULE_TYPES)}",
            "rule.type",
        )
    RULE_CHECKS[rtype](
        rule, states=states, dtype=dtype, update=update, offsets=offsets, dims=dims
    )
    if rtype != "continuous" and dtype != "int32":
        raise SpecError("bad_model", f"{rtype} rule requires dtype int32", "dtype")


def _validate_background(model: dict, dtype: str) -> None:
    bg = model.get("background", 0)
    if isinstance(bg, bool) or not isinstance(bg, (int, float)):
        raise SpecError("bad_model", "background must be a number", "background")
    if not math.isfinite(bg):
        raise SpecError("bad_model", "background must be finite", "background")
    if dtype == "int32" and not float(bg).is_integer():
        raise SpecError(
            "bad_background",
            "background must be an integer for int32 grids",
            "background",
        )
    model["background"] = bg


def _validate_parameters(model: dict) -> None:
    if "parameters" in model and not isinstance(model["parameters"], dict):
        raise SpecError("bad_model", "parameters must be an object", "parameters")


def _validate_default_size(model: dict, dims: int) -> None:
    ds = model.get("defaultSize", {})
    if not ds:
        return
    if not isinstance(ds, dict):
        raise SpecError(
            "bad_default_size", "defaultSize must be an object", "defaultSize"
        )
    shape_keys = (
        ["width"]
        if dims == 1
        else (["height", "width"] if dims == 2 else ["depth", "height", "width"])
    )
    shape = []
    for key in shape_keys:
        if key in ds:
            value = ds[key]
            if not _is_int(value):
                raise SpecError(
                    "bad_default_size",
                    f"defaultSize.{key} must be an integer, got {value!r}",
                    f"defaultSize.{key}",
                )
            shape.append(int(value))
    if shape:
        validate_shape(shape, dims)


# ---------------------------------------------------------------------------
# Public entry point.
# ---------------------------------------------------------------------------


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

    _reject_unknown_fields(model)
    _validate_identity(model)
    dims = _validate_dimensions(model)
    states = _validate_states(model)
    dtype = _validate_dtype(model)
    offsets = _validate_neighborhood(model, dims)
    model["_offsets"] = offsets
    _validate_boundary(model)
    update = _validate_update(model)
    _validate_rule(
        model, dims=dims, states=states, dtype=dtype, update=update, offsets=offsets
    )
    _validate_background(model, dtype)
    _validate_parameters(model)
    _validate_default_size(model, dims)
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
        if model["id"] in lib:
            raise SpecError(
                "duplicate_model",
                f"duplicate model id {model['id']!r} in {d} ({p.name})",
                "id",
            )
        lib[model["id"]] = model
    return lib
