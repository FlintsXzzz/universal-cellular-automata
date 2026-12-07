"""Command line interface for the UCA engine: ``uca <command>``."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Sequence

from .core import Simulation, SpecError
from .core.spec import load_model_file, load_library
from .experiments.export import to_csv, to_json
from .experiments.runner import run_experiment

_REPO_ROOT = Path(__file__).resolve().parents[2]
_PATTERNS_DIR = _REPO_ROOT / "shared" / "patterns"

__all__ = ["main"]


class _CLIArgumentParser(argparse.ArgumentParser):
    """Argument parser that exits with code 1 on user-facing usage errors."""

    def error(self, message: str) -> None:
        self.print_usage(sys.stderr)
        self.exit(1, f"{self.prog}: error: {message}\n")


def _build_parser() -> argparse.ArgumentParser:
    parser = _CLIArgumentParser(
        prog="uca", description="Universal Cellular Automata CLI"
    )
    sub = parser.add_subparsers(dest="command", required=True)
    p_list = sub.add_parser("list", help="list library models")
    p_list.set_defaults(func=_cmd_list)
    p_run = sub.add_parser("run", help="run a model and print generation stats")
    p_run.add_argument("model")
    p_run.add_argument(
        "--shape", type=_parse_shape, default=None, help="grid size as WxH, e.g. 40x30"
    )
    p_run.add_argument("--steps", type=_nonnegative_int, default=10)
    p_run.add_argument("--seed", type=int, default=0)
    p_run.add_argument(
        "--init", choices=["random", "empty", "centered"], default="random"
    )
    p_run.add_argument("--density", type=_unit_float, default=0.3)
    p_run.add_argument("--stats-every", type=int, default=1)
    p_run.add_argument("--csv", default=None)
    p_run.add_argument("--gif", default=None)
    p_run.add_argument("--png", default=None)
    p_run.add_argument("--json", default=None)
    p_run.set_defaults(func=_cmd_run)
    p_val = sub.add_parser("validate", help="validate a model JSON file")
    p_val.add_argument("path")
    p_val.set_defaults(func=_cmd_validate)
    p_exp = sub.add_parser("experiment", help="run a parameter sweep")
    p_exp.add_argument("config")
    p_exp.add_argument("--out", default="experiment_out")
    p_exp.set_defaults(func=_cmd_experiment)
    p_pat = sub.add_parser("patterns", help="list available patterns")
    p_pat.set_defaults(func=_cmd_patterns)
    p_init = sub.add_parser("init", help="write a starter model JSON")
    p_init.add_argument("path")
    p_init.set_defaults(func=_cmd_init)
    return parser


def _parse_shape(text: str) -> tuple[int, int]:
    """Parse a strict ``WxH`` shape into Simulation order ``(height, width)``."""
    parts = str(text).lower().split("x")
    if len(parts) != 2 or not all(p.strip().isdigit() for p in parts):
        raise argparse.ArgumentTypeError(
            f"invalid shape {text!r}: expected WxH with positive integers, e.g. 40x30"
        )
    width, height = (int(p) for p in parts)
    if width < 1 or height < 1:
        raise argparse.ArgumentTypeError(
            f"invalid shape {text!r}: width and height must be positive"
        )
    return (height, width)


def _nonnegative_int(text: str) -> int:
    """argparse type for integer options that may not be negative."""
    try:
        value = int(text)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"expected an integer, got {text!r}") from exc
    if value < 0:
        raise argparse.ArgumentTypeError(f"must be >= 0, got {value}")
    return value


def _unit_float(text: str) -> float:
    """argparse type for probabilities in the closed interval [0, 1]."""
    try:
        value = float(text)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"expected a number, got {text!r}") from exc
    if not 0.0 <= value <= 1.0:
        raise argparse.ArgumentTypeError(f"must be between 0 and 1, got {value}")
    return value


def _load_viz_exports():
    """Import the optional matplotlib-backed exporters only when rendering."""
    try:
        from .visualization.export import save_gif, save_png
    except ImportError as exc:  # pragma: no cover - depends on the [viz] extra
        raise SpecError(
            "missing_viz",
            "rendering requires matplotlib; install the [viz] extra "
            "(e.g. pip install -e '.[viz]')",
            "matplotlib",
        ) from exc
    return save_gif, save_png


def _cmd_list(args) -> int:
    """Print a table of library models."""
    lib = load_library()
    rows = []
    for mid in sorted(lib):
        m = lib[mid]
        rows.append(
            (
                str(m.get("id") or ""),
                str(m.get("category") or ""),
                str(int(m.get("dimensions") or 0)),
                str(int(m.get("states") or 0)),
                str((m.get("rule") or {}).get("type") or ""),
            )
        )
    headers = ["id", "category", "dim", "states", "rule"]
    widths = [max(len(h), max(len(r[i]) for r in rows)) for i, h in enumerate(headers)]
    print("  ".join(h.ljust(widths[i]) for i, h in enumerate(headers)).rstrip())
    for r in rows:
        print("  ".join(r[i].ljust(widths[i]) for i in range(len(r))).rstrip())
    return 0


def _cmd_run(args) -> int:
    """Run a model and print a generation statistics table."""
    sim = Simulation(args.model, shape=args.shape, seed=args.seed)
    if args.init == "empty":
        init_cfg = {"type": "empty"}
    elif args.init == "centered":
        shp = tuple(int(s) for s in sim.shape)
        init_cfg = {
            "type": "centered",
            "width": int(shp[1]) if len(shp) > 1 else int(shp[0]),
            "height": int(shp[0]),
            "value": 1,
        }
    elif args.init == "random":
        init_cfg = {"type": "random", "density": float(args.density)}
    else:
        init_cfg = None
    sim.initialize(init_cfg)

    save_gif = save_png = None
    if args.gif or args.png:
        save_gif, save_png = _load_viz_exports()
    if args.gif:
        save_gif(args.gif, sim, steps=args.steps, fps=10)

    history: list[dict] = []
    gen = 0
    print("gen\tpopulation\tdensity\tentropy\tms")
    while gen < args.steps:
        sim.step()
        gen += 1
        st = sim.statistics()
        row = (
            gen,
            int(st["population"]),
            float(st["density"]),
            float(st["entropy"]),
            float(st["durationMs"]),
        )
        history.append(row)
        if args.stats_every <= 0 or gen % args.stats_every == 0 or gen == args.steps:
            print(f"{gen}\t{row[1]}\t{row[2]:.4f}\t{row[3]:.4f}\t{row[4]:.4f}")

    if args.png:
        save_png(args.png, sim.grid, sim.states)
    if args.csv:
        path = Path(args.csv)
        with path.open("w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["generation", "population", "density", "entropy", "ms"])
            for h in history:
                w.writerow([h[0], h[1], f"{h[2]:.6f}", f"{h[3]:.6f}", f"{h[4]:.6f}"])
    if args.json:
        Path(args.json).write_text(
            json.dumps(
                {
                    "model": args.model,
                    "generation": sim.generation,
                    "statistics": sim.statistics(),
                },
                indent=2,
            )
        )
    return 0


def _cmd_validate(args) -> int:
    """Validate a model JSON file and print ``OK <id>`` or raise."""
    model = load_model_file(args.path)
    print(f"OK {model['id']}")
    return 0


def _cmd_experiment(args) -> int:
    """Run an experiment from a JSON config and write CSV+JSON outputs."""
    try:
        config = json.loads(Path(args.config).read_text())
    except json.JSONDecodeError as exc:
        raise SpecError(
            "bad_json",
            f"{Path(args.config).name}: {exc.msg} at line {exc.lineno}",
            args.config,
        ) from exc
    if not isinstance(config, dict):
        raise SpecError(
            "bad_config", "experiment config must be a JSON object", "config"
        )
    result = run_experiment(config)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    to_csv(result, out_dir / "result.csv")
    to_json(result, out_dir / "result.json")
    return 0


def _cmd_patterns(args) -> int:
    """List available pattern files."""
    out = []
    if _PATTERNS_DIR.exists():
        for p in sorted(_PATTERNS_DIR.glob("*.json")):
            d = json.loads(p.read_text())
            w = int(d.get("width") or 0)
            h = int(d.get("height") or 0)
            dim = f"{w}x{h}"
            out.append(
                f"{d.get('id')}\t{d.get('name')}\t{dim}\t{len(d.get('cells') or [])} cells"
            )
    for line in out:
        print(line)
    return 0


def _cmd_init(args) -> int:
    """Write a starter model JSON to ``path``; the file must validate."""
    payload = {
        "id": "my_automaton",
        "name": "My Custom Automaton",
        "category": "custom",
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
    p = Path(args.path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(payload, indent=2) + "\n")
    load_model_file(p)
    print(f"WROTE {p}")
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    """Entry point for the ``uca`` console script and ``python -m uca_engine.cli``."""
    parser = _build_parser()
    args = parser.parse_args(list(sys.argv[1:]) if argv is None else list(argv))
    try:
        return int(args.func(args))
    except SpecError as exc:
        print(f"error[{exc.code}]: {exc.message}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"error[bad_path]: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:  # pragma: no cover - defensive catch-all
        print(f"error[internal]: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
