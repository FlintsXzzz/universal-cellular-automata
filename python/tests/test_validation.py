"""Spec validation: malformed input must fail loudly with a machine-readable code."""

from __future__ import annotations

import json
import math

import pytest

from uca_engine import Simulation
from uca_engine.core.grid import SpecError
from uca_engine.core.spec import load_model_file, load_library, validate_model

LIB = load_library()


def base():
    return json.loads(json.dumps(LIB["game_of_life"]))


def test_library_models_all_validate():
    for mid, model in LIB.items():
        out = validate_model(model)
        assert out["id"] == mid
        assert out["_offsets"], f"{mid} produced no offsets"


@pytest.mark.parametrize(
    "field", ["id", "name", "dimensions", "states", "neighborhood", "rule"]
)
def test_missing_required_field_is_reported(field):
    m = base()
    m.pop(field)
    with pytest.raises(SpecError) as ei:
        validate_model(m)
    assert ei.value.code in {"missing_field", "bad_model"}
    assert ei.value.path == field or field in ei.value.path


def test_life_rule_requires_two_states():
    m = base()
    m["states"] = 3
    with pytest.raises(SpecError):
        validate_model(m)


def test_elementary_requires_one_dimension():
    m = base()
    m["rule"] = {"type": "elementary", "code": 30}
    with pytest.raises(SpecError):
        validate_model(m)


def test_elementary_requires_two_states():
    m = json.loads(json.dumps(LIB["rule30"]))
    m["states"] = 3
    with pytest.raises(SpecError):
        validate_model(m)


def test_generations_requires_three_states():
    m = base()
    m["rule"] = {"type": "generations", "birth": [3], "survive": [2, 3]}
    with pytest.raises(SpecError):
        validate_model(m)


def test_unknown_boundary_rejected():
    m = base()
    m["boundary"] = "toroidal"
    with pytest.raises(SpecError) as ei:
        validate_model(m)
    assert ei.value.code == "unknown_boundary"
    assert ei.value.path == "boundary"


def test_unknown_update_rejected():
    m = base()
    m["update"] = "continuous"
    with pytest.raises(SpecError) as ei:
        validate_model(m)
    assert ei.value.code == "unknown_update"
    assert ei.value.path == "update"


def test_unknown_rule_type_rejected():
    m = base()
    m["rule"] = {"type": "nope"}
    with pytest.raises(SpecError) as ei:
        validate_model(m)
    assert ei.value.code == "unknown_rule_type"
    assert ei.value.path == "rule.type"


def test_states_out_of_range_rejected():
    m = base()
    m["states"] = 1
    with pytest.raises(SpecError):
        validate_model(m)


def test_dimensions_out_of_range_rejected():
    m = base()
    m["dimensions"] = 4
    with pytest.raises(SpecError):
        validate_model(m)


def test_unknown_model_id_raises():
    with pytest.raises(SpecError) as ei:
        Simulation("not_a_model", shape=(8, 8))
    assert ei.value.code == "unknown_model"


def test_malformed_json_file_raises_spec_error(tmp_path):
    p = tmp_path / "broken.json"
    p.write_text("{not json")
    with pytest.raises(SpecError) as ei:
        load_model_file(p)
    assert ei.value.code == "bad_json"


def test_spec_error_serialises_to_dict():
    try:
        validate_model({})
    except SpecError as exc:
        d = exc.as_dict()
        assert set(d) == {"code", "message", "path"}
        assert isinstance(d["message"], str) and d["message"]
    else:  # pragma: no cover
        pytest.fail("expected SpecError")


def test_spec_error_dict_shape():
    try:
        validate_model({})
    except SpecError as exc:
        d = exc.as_dict()
        assert set(d) == {"code", "message", "path"}
    else:  # pragma: no cover
        pytest.fail("expected SpecError")


def test_known_rule_types_match_registry():
    from uca_engine.rules import REGISTRY
    from uca_engine.core import spec as spec_mod

    assert spec_mod.KNOWN_RULE_TYPES == set(REGISTRY)


def test_shape_must_match_dimensions():
    with pytest.raises(SpecError):
        Simulation("game_of_life", shape=(4,))


def test_oversized_grid_rejected():
    with pytest.raises(SpecError):
        Simulation("game_of_life", shape=(8192, 8192))


def test_model_without_default_size_and_no_shape_raises():
    m = base()
    m.pop("defaultSize", None)
    with pytest.raises(SpecError) as ei:
        Simulation(m)
    assert ei.value.code == "missing_shape"


def test_validate_model_does_not_mutate_input():
    m = base()
    snapshot = json.dumps(m, sort_keys=True)
    validate_model(m)
    assert json.dumps(m, sort_keys=True) == snapshot


# ------------------------------------------------------- parameter validation
def _with_rule(base_id: str, **rule):
    m = json.loads(json.dumps(LIB[base_id]))
    m["rule"] = dict(rule)
    return m


@pytest.mark.parametrize(
    "model_id,states",
    [("immigration", 2), ("forest_fire", 2), ("epidemic_sir", 4)],
)
def test_three_state_rules_require_exactly_three_states(model_id, states):
    m = base()
    m["states"] = states
    m["rule"] = json.loads(json.dumps(LIB[model_id]["rule"]))
    with pytest.raises(SpecError) as ei:
        validate_model(m)
    assert ei.value.path == "states"


def test_vegetation_requires_two_states():
    m = json.loads(json.dumps(LIB["vegetation"]))
    m["states"] = 3
    with pytest.raises(SpecError):
        validate_model(m)


def test_excitable_requires_at_least_three_states():
    m = json.loads(json.dumps(LIB["excitable_media"]))
    m["states"] = 2
    with pytest.raises(SpecError):
        validate_model(m)


def test_elementary_code_and_offsets_are_checked_at_validation():
    m = json.loads(json.dumps(LIB["rule30"]))
    m["rule"]["code"] = 256
    with pytest.raises(SpecError) as ei:
        validate_model(m)
    assert ei.value.path == "rule.code"

    m = json.loads(json.dumps(LIB["rule30"]))
    m["neighborhood"] = {"type": "custom", "offsets": [[-2], [1]]}
    with pytest.raises(SpecError) as ei:
        validate_model(m)
    assert ei.value.path == "neighborhood.offsets"


def test_cyclic_threshold_and_continuous_sigma_are_checked():
    m = _with_rule("cyclic", type="cyclic", threshold=0)
    with pytest.raises(SpecError) as ei:
        validate_model(m)
    assert ei.value.path == "rule.threshold"

    m = json.loads(json.dumps(LIB["lenia"]))
    m["rule"]["sigma"] = 0
    with pytest.raises(SpecError) as ei:
        validate_model(m)
    assert ei.value.path == "rule.sigma"


def test_expression_source_is_parsed_at_validation():
    m = _with_rule("game_of_life", type="expression", source="bogus(1)")
    with pytest.raises(SpecError) as ei:
        validate_model(m)
    assert ei.value.code == "bad_expression"


def test_continuous_requires_float32_and_synchronous_update():
    m = json.loads(json.dumps(LIB["lenia"]))
    m["dtype"] = "int32"
    with pytest.raises(SpecError) as ei:
        validate_model(m)
    assert ei.value.path == "dtype"

    m = json.loads(json.dumps(LIB["lenia"]))
    m["update"] = "sequential"
    with pytest.raises(SpecError) as ei:
        validate_model(m)
    assert ei.value.path == "update"

    with pytest.raises(SpecError):
        Simulation(m, shape=(4, 4))


def test_discrete_rule_rejects_float32_dtype():
    m = json.loads(json.dumps(LIB["game_of_life"]))
    m["dtype"] = "float32"
    with pytest.raises(SpecError) as ei:
        validate_model(m)
    assert ei.value.path == "dtype"


@pytest.mark.parametrize(
    "field,value",
    [
        ("dimensions", 2.0),
        ("states", 3.0),
        ("defaultSize", {"width": 10.5, "height": 8}),
    ],
)
def test_non_integer_fields_are_rejected(field, value):
    m = base()
    m[field] = value
    with pytest.raises(SpecError):
        validate_model(m)


def test_non_integer_neighborhood_parts_are_rejected():
    m = base()
    m["neighborhood"] = {"type": "moore", "radius": 1.5}
    with pytest.raises(SpecError) as ei:
        validate_model(m)
    assert ei.value.path == "neighborhood.radius"

    m = json.loads(json.dumps(LIB["rule30"]))
    m["neighborhood"] = {"type": "custom", "offsets": [[-1.5], [1]]}
    with pytest.raises(SpecError) as ei:
        validate_model(m)
    assert ei.value.path == "neighborhood.offsets"


def test_non_integral_background_rejected_for_int32():
    m = base()
    m["background"] = 0.5
    with pytest.raises(SpecError) as ei:
        validate_model(m)
    assert ei.value.code == "bad_background"

    m = json.loads(json.dumps(LIB["lenia"]))
    m["background"] = 0.5
    assert validate_model(m)["background"] == 0.5


def test_duplicate_model_id_in_library_raises(tmp_path):
    for filename in ("a.json", "b.json"):
        (tmp_path / filename).write_text(json.dumps(base()))
    with pytest.raises(SpecError) as ei:
        load_library(tmp_path)
    assert ei.value.code == "duplicate_model"


def test_unknown_model_and_neighborhood_keys_rejected():
    m = base()
    m["surprise"] = 1
    with pytest.raises(SpecError) as ei:
        validate_model(m)
    assert ei.value.code == "bad_model"
    assert ei.value.path == "surprise"

    m = base()
    m["neighborhood"] = {"type": "moore", "radius": 1, "torus": True}
    with pytest.raises(SpecError) as ei:
        validate_model(m)
    assert ei.value.code == "bad_neighborhood"
    assert ei.value.path == "neighborhood"


def test_schema_identity_and_metadata_bounds():
    for bad_id in ("Bad ID!", "t", "x" * 65):
        m = base()
        m["id"] = bad_id
        with pytest.raises(SpecError) as ei:
            validate_model(m)
        assert ei.value.path == "id"

    m = base()
    m["category"] = "not-a-category"
    with pytest.raises(SpecError) as ei:
        validate_model(m)
    assert ei.value.path == "category"

    m = base()
    m["name"] = "x" * 121
    with pytest.raises(SpecError) as ei:
        validate_model(m)
    assert ei.value.path == "name"


def test_continuous_neighborhood_must_cover_kernel_radius():
    m = json.loads(json.dumps(LIB["lenia"]))
    assert validate_model(m)["_offsets"]

    m["rule"] = dict(m["rule"], radius=14)  # neighbourhood radius is 13
    with pytest.raises(SpecError) as ei:
        validate_model(m)
    assert ei.value.code == "bad_rule"
    assert ei.value.path == "neighborhood"

    m["rule"] = dict(m["rule"], radius=65)
    with pytest.raises(SpecError) as ei:
        validate_model(m)
    assert ei.value.path == "rule.radius"


# ------------------------------------------------- field-shape guard branches
@pytest.mark.parametrize(
    "field,value",
    [("description", "x" * 2001), ("description", 42), ("reference", "y" * 501)],
)
def test_description_and_reference_bounds_are_enforced(field, value):
    m = base()
    m[field] = value
    with pytest.raises(SpecError) as ei:
        validate_model(m)
    assert ei.value.code == "bad_model"
    assert ei.value.path == field


def test_unknown_dtype_rejected():
    m = base()
    m["dtype"] = "int128"
    with pytest.raises(SpecError) as ei:
        validate_model(m)
    assert ei.value.path == "dtype"


@pytest.mark.parametrize("neighborhood", ["moore", {}, []])
def test_neighborhood_must_be_object_with_type(neighborhood):
    m = base()
    m["neighborhood"] = neighborhood
    with pytest.raises(SpecError) as ei:
        validate_model(m)
    assert ei.value.path == "neighborhood"


@pytest.mark.parametrize(
    "offsets",
    [
        "1,0",  # offsets itself is a string, not a list
        5,  # offsets itself is not iterable
        ["1,0"],  # offset entry is a string
        [5],  # offset entry is not a sequence
    ],
)
def test_custom_neighborhood_offsets_shape_errors(offsets):
    m = base()
    m["neighborhood"] = {"type": "custom", "offsets": offsets}
    with pytest.raises(SpecError) as ei:
        validate_model(m)
    assert ei.value.code == "bad_neighborhood"
    assert ei.value.path == "neighborhood.offsets"


def test_totalistic_rule_without_table_rejected():
    m = base()
    m["rule"] = {"type": "totalistic"}
    with pytest.raises(SpecError) as ei:
        validate_model(m)
    assert ei.value.code == "bad_rule"
    assert ei.value.path == "rule.table"


def test_expression_rule_without_source_rejected():
    m = base()
    m["rule"] = {"type": "expression"}
    with pytest.raises(SpecError) as ei:
        validate_model(m)
    assert ei.value.code == "bad_rule"
    assert ei.value.path == "rule.source"


@pytest.mark.parametrize("rule", ["life", {}, []])
def test_rule_must_be_object_with_type(rule):
    m = base()
    m["rule"] = rule
    with pytest.raises(SpecError) as ei:
        validate_model(m)
    assert ei.value.path == "rule"


@pytest.mark.parametrize("background", [True, "zero"])
def test_non_numeric_background_rejected(background):
    m = base()
    m["background"] = background
    with pytest.raises(SpecError) as ei:
        validate_model(m)
    assert ei.value.code == "bad_model"
    assert ei.value.path == "background"


def test_non_finite_background_rejected():
    m = base()
    m["background"] = math.inf
    with pytest.raises(SpecError) as ei:
        validate_model(m)
    assert ei.value.code == "bad_model"
    assert ei.value.path == "background"


def test_non_object_parameters_rejected():
    m = base()
    m["parameters"] = ["rule.birth"]
    with pytest.raises(SpecError) as ei:
        validate_model(m)
    assert ei.value.path == "parameters"


def test_non_object_default_size_rejected():
    m = base()
    m["defaultSize"] = [8, 8]
    with pytest.raises(SpecError) as ei:
        validate_model(m)
    assert ei.value.code == "bad_default_size"
    assert ei.value.path == "defaultSize"


@pytest.mark.parametrize("raw", [["not", "a", "model"], "game_of_life", 42])
def test_non_dict_model_rejected(raw):
    with pytest.raises(SpecError) as ei:
        validate_model(raw)
    assert ei.value.code == "bad_model"


def test_load_library_missing_directory_returns_empty(tmp_path):
    assert load_library(tmp_path / "missing-dir") == {}
