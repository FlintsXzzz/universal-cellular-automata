"""CLI: subcommands, exit codes and user-facing error handling."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

from uca_engine.cli import main
from uca_engine.core.spec import load_model_file

GOOD_MODEL = {
    "id": "cli_demo",
    "name": "CLI Demo",
    "dimensions": 2,
    "states": 2,
    "dtype": "int32",
    "neighborhood": {"type": "moore", "radius": 1},
    "boundary": "dead",
    "background": 0,
    "update": "synchronous",
    "rule": {"type": "life", "birth": [3], "survival": [2, 3]},
    "initialization": {"type": "empty"},
}


def test_cli_list_returns_zero_and_prints_models(capsys):
    rc = main(["list"])
    assert rc == 0
    out = capsys.readouterr().out
    assert "game_of_life" in out
    assert "rule110" in out


def test_cli_run_prints_generation_table(capsys):
    rc = main(["run", "game_of_life", "--steps", "3", "--seed", "3"])
    assert rc == 0
    out = capsys.readouterr().out
    assert "population" in out
    assert "density" in out
    assert "entropy" in out
    assert "ms" in out
    assert "gen" in out


def test_cli_run_with_shape_and_stats_every(tmp_path, capsys):
    rc = main(
        [
            "run",
            "game_of_life",
            "--shape",
            "12x10",
            "--steps",
            "4",
            "--seed",
            "1",
            "--stats-every",
            "2",
        ]
    )
    assert rc == 0
    out = capsys.readouterr().out
    assert "4" in out


def test_cli_validate_good_file(tmp_path, capsys):
    p = tmp_path / "good.json"
    p.write_text(json.dumps(GOOD_MODEL))
    rc = main(["validate", str(p)])
    assert rc == 0
    assert "OK cli_demo" in capsys.readouterr().out


def test_cli_validate_bad_file_returns_one(tmp_path, capsys):
    p = tmp_path / "bad.json"
    p.write_text(json.dumps({"id": "x"}))
    rc = main(["validate", str(p)])
    assert rc == 1
    captured = capsys.readouterr()
    assert "error[" in captured.err
    assert "error[" not in captured.out


def test_cli_experiment_end_to_end(tmp_path):
    config = {
        "model": "game_of_life",
        "shape": [8, 8],
        "seeds": [3],
        "generations": 2,
        "parameters": {},
        "record_every": 1,
    }
    cfg_path = tmp_path / "config.json"
    cfg_path.write_text(json.dumps(config))
    out_dir = tmp_path / "out"
    rc = main(["experiment", str(cfg_path), "--out", str(out_dir)])
    assert rc == 0
    assert (out_dir / "result.csv").exists()
    assert (out_dir / "result.json").exists()


def test_cli_patterns_returns_zero(capsys):
    rc = main(["patterns"])
    assert rc == 0
    assert "blinker" in capsys.readouterr().out


def test_cli_init_writes_valid_model(tmp_path, capsys):
    p = tmp_path / "starter.json"
    rc = main(["init", str(p)])
    assert rc == 0
    model = load_model_file(p)
    assert model["id"] == "my_automaton"
    assert "WROTE" in capsys.readouterr().out


def _usage_error(argv, capsys) -> str:
    """Usage errors must exit 1 and report on stderr, never stdout."""
    with pytest.raises(SystemExit) as exc:
        main(argv)
    assert exc.value.code == 1
    captured = capsys.readouterr()
    assert "error:" in captured.err
    assert captured.out == ""
    return captured.err


@pytest.mark.parametrize(
    "shape", ["10", "10x10x10", "10,10", "10.5x10", "0x10", "-10x10", "axb"]
)
def test_cli_rejects_non_wxh_shapes(shape, capsys):
    assert "shape" in _usage_error(
        ["run", "game_of_life", "--shape", shape, "--steps", "1"], capsys
    )


def test_cli_accepts_wxh_shape_and_unit_density(capsys):
    rc = main(
        [
            "run",
            "game_of_life",
            "--shape",
            "12x10",
            "--steps",
            "2",
            "--density",
            "0.5",
        ]
    )
    assert rc == 0
    assert "population" in capsys.readouterr().out


def test_cli_negative_steps_rejected(capsys):
    assert "steps" in _usage_error(["run", "game_of_life", "--steps", "-1"], capsys)


@pytest.mark.parametrize("density", ["-0.1", "1.1", "nan"])
def test_cli_density_out_of_range_rejected(density, capsys):
    assert "density" in _usage_error(
        ["run", "game_of_life", "--density", density], capsys
    )


def test_cli_list_and_validate_work_without_matplotlib(tmp_path, monkeypatch, capsys):
    monkeypatch.setitem(sys.modules, "matplotlib", None)
    p = tmp_path / "good.json"
    p.write_text(json.dumps(GOOD_MODEL))
    assert main(["list"]) == 0
    assert main(["validate", str(p)]) == 0
    captured = capsys.readouterr()
    assert "game_of_life" in captured.out
    assert "OK cli_demo" in captured.out
    assert "error[" not in captured.err


@pytest.mark.parametrize("flag", ["--gif", "--png"])
def test_cli_render_without_matplotlib_is_structured_error(
    flag, tmp_path, monkeypatch, capsys
):
    monkeypatch.setitem(sys.modules, "matplotlib", None)
    rc = main(["run", "game_of_life", "--steps", "1", flag, str(tmp_path / "out.bin")])
    assert rc == 1
    captured = capsys.readouterr()
    assert "error[missing_viz]" in captured.err
    assert "[viz]" in captured.err
    assert "Traceback" not in captured.err


@pytest.mark.parametrize("init", ["empty", "centered"])
def test_cli_run_empty_and_centered_init(init, capsys):
    rc = main(["run", "game_of_life", "--steps", "2", "--seed", "1", "--init", init])
    assert rc == 0
    assert "population" in capsys.readouterr().out


def test_cli_run_csv_and_json_outputs(tmp_path, capsys):
    csv_path = tmp_path / "history.csv"
    json_path = tmp_path / "final.json"
    rc = main(
        [
            "run",
            "game_of_life",
            "--steps",
            "2",
            "--seed",
            "1",
            "--csv",
            str(csv_path),
            "--json",
            str(json_path),
        ]
    )
    assert rc == 0
    capsys.readouterr()

    lines = csv_path.read_text().strip().splitlines()
    assert lines[0] == "generation,population,density,entropy,ms"
    assert len(lines) == 3  # header + one row per generation

    payload = json.loads(json_path.read_text())
    assert payload["model"] == "game_of_life"
    assert payload["generation"] == 2
    assert "population" in payload["statistics"]


def test_cli_rejects_non_numeric_steps(capsys):
    err = _usage_error(["run", "game_of_life", "--steps", "abc"], capsys)
    assert "--steps" in err
    assert "expected an integer" in err


def test_cli_rejects_non_numeric_density(capsys):
    err = _usage_error(["run", "game_of_life", "--density", "abc"], capsys)
    assert "--density" in err
    assert "expected a number" in err


def test_cli_experiment_bad_json_returns_one(tmp_path, capsys):
    cfg = tmp_path / "broken.json"
    cfg.write_text("{not json")
    rc = main(["experiment", str(cfg), "--out", str(tmp_path / "out")])
    assert rc == 1
    captured = capsys.readouterr()
    assert "error[bad_json]" in captured.err
    assert "Traceback" not in captured.err


def test_cli_experiment_non_object_config_returns_one(tmp_path, capsys):
    cfg = tmp_path / "list.json"
    cfg.write_text(json.dumps([1, 2, 3]))
    rc = main(["experiment", str(cfg), "--out", str(tmp_path / "out")])
    assert rc == 1
    assert "error[bad_config]" in capsys.readouterr().err


def test_cli_validate_missing_file_returns_one(tmp_path, capsys):
    rc = main(["validate", str(tmp_path / "does-not-exist.json")])
    assert rc == 1
    captured = capsys.readouterr()
    assert "error[bad_path]" in captured.err
    assert "Traceback" not in captured.err
