# AGENTS.md - Universal Cellular Automata

A cellular-automata platform where a model is **data, not code**. One normative
contract (`docs/SEMANTICS.md`) is implemented independently by the Python/NumPy
engine (`python/uca_engine`), the TypeScript engine + React studio (`web/src`),
and a naive reference oracle (`scripts/reference_impl.py`). Cross-platform
agreement is the primary correctness gate: run `scripts/verify.sh`.

## Non-negotiables

- **Contract first.** Read the relevant `docs/SEMANTICS.md` section before changing
  behaviour. A semantic change updates the contract, both engines, the reference,
  tests and fixtures together.
- **Keep the implementations independent.** Never import one engine into another,
  and never import either engine into `scripts/reference_*`.
- **Never hand-edit generated data.** `shared/fixtures/**` and `shared/parity/**`
  are generated: change the generator or contract, then regenerate.
- **Mirror canonical data.** `shared/models` and `shared/patterns` are copied to
  `web/src/models` and `web/src/patterns`; edit `shared/` first, then copy.
- **Fail loudly.** Invalid input raises `{code, message, path}`. No silent clamp or
  default. int32 must match exactly; float32 within `1e-6` - never loosen it.
- **Report what you ran.** Never repeat counts or status from a document; measure.

## Layout

- `python/` - `uca-engine` package, `uca` CLI, tests; `python/.venv` is the venv.
- `web/` - Vite + React + strict TypeScript studio and engine; tests in `web/tests`.
- `shared/` - canonical models, patterns, schema and generated fixtures/parity data.
- `scripts/` - `verify.sh`, generators, reference oracle, benchmark.
- `docs/` - `SEMANTICS.md` (normative), `ARCHITECTURE.md`, guides; research reports
  are historical snapshots.
- `.opencode/` + `opencode.json` - reusable commands, the parity-reviewer agent and
  permissions.

Read `docs/ARCHITECTURE.md` for the layer map; `docs/guides/` covers model
authoring, custom rules, experiments, the web studio and troubleshooting.

## Commands

Setup once (from the repo root; the uv venv has no pip):
```bash
uv pip install --python python/.venv/bin/python -e '.[dev]'
(cd web && npm install)
```

While iterating (pytest from `python/`):
```bash
.venv/bin/python -m pytest -q
.venv/bin/python -m pytest -q tests/test_semantics.py -k NAME
(cd web && npx vitest run tests/simulation.test.ts)
python/.venv/bin/python -m uca_engine.cli validate shared/models/<file>.json
```

Before saying a task is done:
```bash
scripts/verify.sh          # full gate
scripts/verify.sh --fast   # skips the fixture-regeneration determinism check
```

Requires `python/.venv` and `web/node_modules`; web gates are skipped when the
latter is missing. `verify.sh` rewrites `shared/fixtures/` during its determinism
check: expect mtime changes, never content changes.

## Gotchas

- The engine is repo-bound: `shared/` is read relative to the checkout (`cli.py`
  `parents[2]`, `spec.py` `parents[3]`). Run from the repo; `uca` exists only after
  an editable install.
- `sequential` and `random` updates are not equivalent to `synchronous`; compare
  them only within the same mode.
- PRNG draw order and count are contract. Offsets are lexicographic. JavaScript
  needs floored modulo.
- Every rule has a synchronous path and a per-cell path; change both.
- `python/tests/conftest.py` puts the repo root, `python/` and `scripts/` on
  `sys.path`; run pytest from `python/`.
- No GPU, single-threaded; worker offload is designed but not implemented; the
  studio renders 3D grids as 2D slices.
- Some docs are stale (test counts, status tables). The tree and a fresh run are
  the source of truth.
