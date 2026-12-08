"""Edge cases for the experiment runner: input validation, shape resolution,
sampling and the empty-series summary."""

from __future__ import annotations

import pytest

from uca_engine.core.grid import SpecError
from uca_engine.experiments.runner import _resolve_shape, run_experiment


def test_unknown_model_is_a_structured_error():
    with pytest.raises(SpecError) as ei:
        run_experiment({"model": "not_a_model"})
    assert ei.value.code == "unknown_model"


def test_resolve_shape_falls_back_to_2d_default_size():
    model = {"dimensions": 2, "defaultSize": {"height": 6, "width": 8}}
    assert _resolve_shape({}, model) == (6, 8)


def test_resolve_shape_falls_back_to_1d_default_size():
    model = {"dimensions": 1, "defaultSize": {"width": 16}}
    assert _resolve_shape({}, model) == (16,)


def test_resolve_shape_falls_back_to_3d_default_size():
    model = {
        "dimensions": 3,
        "defaultSize": {"depth": 4, "height": 6, "width": 8},
    }
    assert _resolve_shape({}, model) == (4, 6, 8)


@pytest.mark.parametrize("shape", ["6x8", "6,8", "6 x 8"])
def test_resolve_shape_parses_string_forms(shape):
    assert _resolve_shape({"shape": shape}, {"dimensions": 2}) == (6, 8)


@pytest.mark.parametrize("bad", [[], 3])
def test_bad_parameter_values_are_structured_errors(bad):
    with pytest.raises(SpecError) as ei:
        run_experiment({"model": "game_of_life", "parameters": {"rule.birth": bad}})
    assert ei.value.code == "bad_parameter"


def test_record_every_keeps_only_sampled_generations():
    result = run_experiment(
        {
            "model": "game_of_life",
            "shape": [8, 8],
            "seeds": [1],
            "generations": 6,
            "record_every": 3,
        }
    )
    assert [s["generation"] for s in result["runs"][0]["series"]] == [3, 6]


def test_parameter_sweep_crosses_combinations_with_seeds():
    result = run_experiment(
        {
            "model": "game_of_life",
            "shape": [8, 8],
            "seeds": [0, 1],
            "generations": 1,
            "parameters": {"rule.birth": [[3], [3, 6]]},
        }
    )
    assert len(result["runs"]) == 4
    assert {tuple(r["parameters"]["rule.birth"]) for r in result["runs"]} == {
        (3,),
        (3, 6),
    }


def test_empty_series_summary_is_zeroed():
    result = run_experiment(
        {
            "model": "game_of_life",
            "shape": [8, 8],
            "seeds": [1],
            "generations": 2,
            "record_every": 5,
        }
    )
    assert result["runs"][0]["series"] == []
    assert result["summary"]["mean_population"] == 0.0
    assert result["summary"]["stdev_population"] == 0.0
    assert result["summary"]["stdev_entropy"] == 0.0
