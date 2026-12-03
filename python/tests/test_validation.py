"""Spec validation: malformed input must fail loudly with a machine-readable code."""

from __future__ import annotations

import json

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
