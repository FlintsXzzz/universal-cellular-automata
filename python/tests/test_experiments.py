"""Experiment runner, parameter overrides and serialisation."""

from __future__ import annotations

import csv

import pytest

from uca_engine.core import SpecError
from uca_engine.core.spec import load_library
from uca_engine.experiments.export import to_csv, to_json
from uca_engine.experiments.parameters import set_parameter
from uca_engine.experiments.runner import run_experiment

LIB = load_library()


def _sweep_config() -> dict:
    return {
        "model": "forest_fire",
        "shape": [8, 8],
        "seeds": [1, 2],
        "generations": 3,
        "parameters": {"rule.growth": [0.002, 0.005, 0.01]},
        "record_every": 1,
    }


def test_forest_fire_growth_sweep_three_values_two_seeds_yields_six_runs():
    result = run_experiment(_sweep_config())
    assert len(result["runs"]) == 6
    assert len(result["summary"]) > 0


def test_experiment_result_contains_series_and_summary():
    result = run_experiment(
        {
            "model": "game_of_life",
            "shape": [8, 8],
            "seeds": [3],
            "generations": 2,
            "parameters": {},
            "record_every": 1,
        }
    )
    run = result["runs"][0]
    assert run["seed"] == 3
    assert len(run["series"]) == 2
    assert set(run["series"][0]) == {
        "generation",
        "population",
        "density",
        "stateCounts",
        "entropy",
    }


def test_experiment_csv_long_format_header_and_rows(tmp_path):
    result = run_experiment(
        {
            "model": "forest_fire",
            "shape": [8, 8],
            "seeds": [3],
            "generations": 2,
            "parameters": {"rule.growth": [0.005]},
            "record_every": 1,
        }
    )
    csv_path = tmp_path / "result.csv"
    to_csv(result, csv_path)
    lines = csv_path.read_text().splitlines()
    assert len(lines) == 3  # header + one run x two generations
    header = lines[0].split(",")
    assert {"run", "seed", "generation", "population", "density", "entropy"} <= set(
        header
    )
    assert "rule_growth" in header
    assert len(lines[1].split(",")) == len(header)


def test_experiment_to_json_writes_file(tmp_path):
    result = run_experiment(
        {
            "model": "game_of_life",
            "shape": [8, 8],
            "seeds": [3],
            "generations": 1,
            "parameters": {},
            "record_every": 1,
        }
    )
    jpath = tmp_path / "result.json"
    to_json(result, jpath)
    assert jpath.exists()


def test_dotted_parameter_override_applies_and_copies():
    m = set_parameter(LIB["forest_fire"], "rule.growth", 0.05)
    assert m["rule"]["growth"] == 0.05
    assert m is not LIB["forest_fire"]
    m2 = set_parameter(LIB["forest_fire"], "parameters.seed", 7)
    assert m2["parameters"]["seed"] == 7


def test_dotted_parameter_override_bad_path_raises_spec_error():
    with pytest.raises(SpecError) as ei:
        set_parameter(LIB["game_of_life"], "rule.nope", 1)
    assert ei.value.code == "bad_parameter_path"


def test_dotted_parameter_override_empty_path_raises_spec_error():
    for path in ("", "."):
        with pytest.raises(SpecError) as ei:
            set_parameter(LIB["forest_fire"], path, 1)
        assert ei.value.code == "bad_parameter_path"


def test_dotted_parameter_override_through_scalar_raises_spec_error():
    # rule.growth is a number, so descending through it must fail cleanly
    # rather than raising AttributeError/TypeError.
    with pytest.raises(SpecError) as ei:
        set_parameter(LIB["forest_fire"], "rule.growth.deeper", 1)
    assert ei.value.code == "bad_parameter_path"
