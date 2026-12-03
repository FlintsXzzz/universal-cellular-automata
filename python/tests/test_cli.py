"""CLI: subcommands, exit codes and user-facing error handling."""

from __future__ import annotations

import json
from pathlib import Path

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
    out = capsys.readouterr().out
    assert "error[" in out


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
