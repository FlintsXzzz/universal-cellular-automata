# Installation

This guide covers installing the Python scientific engine and the web studio, verifying
the install, and running both test suites. It assumes a competent developer on a
Linux/macOS/WSL-style shell; the versions below are the ones actually verified on
the build host.

## Versions verified

| Component | Version | Source |
| --- | --- | --- |
| OS / arch | Linux x86_64 | `uname -m` |
| Python | 3.14.4 | `python3 --version` |
| Node | v24.21.0 | `node --version` |
| npm | 11.19.0 | `npm --version` |
| numpy | >= 1.26 (installed as dependency) | `python/.venv` |
| matplotlib | >= 3.8 (optional, `viz` and `dev` extras) | `python/.venv` |
| pytest | >= 7 (`dev` extra) | `python/.venv` |

See `docs/TECH_STACK.md` for the full rationale behind each choice.

## Python engine

Create `python/.venv` with uv (the uv-created venv has **no** `pip` inside), then
install from `python/`, where `pyproject.toml` lives:

```bash
uv venv python/.venv
cd python
uv pip install --python .venv/bin/python -e '.[dev]'
```

Or use a standard pip venv:

```bash
cd python
python3 -m venv .venv
.venv/bin/pip install -e '.[dev]'
```

All remaining commands in this section assume you are in `python/`.

The `dev` extra pulls in pytest and matplotlib (which the PNG/GIF exporters need);
`viz` is the matplotlib-only extra. The core engine (simulation, CLI, experiments,
CSV/JSON export) works without either.

Verify the CLI and the library. Run the module from `python/` (the `uca` console
script exists only after an editable install):

```bash
.venv/bin/python -m uca_engine.cli list
```

Expected: a table of 20 library models (`game_of_life`, `rule110`, `forest_fire`, …)
with columns `id category dim states rule`.

Run a model:

```bash
.venv/bin/python -m uca_engine.cli run game_of_life --shape 60x40 --steps 40
.venv/bin/python -m uca_engine.cli run rule110 --steps 80
.venv/bin/python -m uca_engine.cli run forest_fire --steps 100 --seed 3 --gif fire.gif --csv fire.csv
```

`--shape` is strictly `WxH` with positive integers; `--steps` must be `>= 0` and
`--density` must be in `[0, 1]`. Usage errors exit 1 with a message on stderr.

Validate a model file:

```bash
.venv/bin/python -m uca_engine.cli validate ../shared/models/lenia.json
```

Expected: `OK lenia`.

### If matplotlib is missing

Rendering (`--png`, `--gif`, `save_png`, `save_gif`) loads matplotlib on first use.
Without the extra these commands print a structured `error[missing_viz]` message
naming `[viz]` on stderr and exit 1 (no traceback). `list` and `validate` never
import matplotlib. Fix by installing the extra:

```bash
uv pip install --python .venv/bin/python -e '.[viz]'   # uv venv
# or: .venv/bin/pip install -e '.[viz]'                # pip venv
```

### Running the Python test suite

```bash
.venv/bin/python -m pytest -q -p no:cacheprovider
```

Expected: all tests pass. The suite replays every shared fixture in
`shared/fixtures/` against both the NumPy engine and the naive reference
implementation; a failure here means a contract regression, not a flaky test.

## Web studio

```bash
cd web
npm install
npm run dev      # http://localhost:5173
npm run build
```

`npm run dev` starts the Vite dev server. The current UI is a minimal shell (see
`web-studio.md`); `npm run build` produces a static bundle in `web/dist/`.

### Running the web test suite

```bash
cd web
npm test          # vitest run
npm run typecheck # tsc --noEmit
```

Expected: `372 passed` (18 test files). `npm run typecheck` should print nothing
(success). The fixtures test (`tests/fixtures.test.ts`) is the web-side conformance
gate: it replays all 38 shared fixtures against the TypeScript engine.

## Cross-checking the two engines

Both engines are validated against the same `shared/fixtures/` oracle. If you edit a
model in `shared/models/`, re-sync the web copies and re-run both suites:

```bash
cp shared/models/*.json web/src/models/
cp shared/patterns/*.json web/src/patterns/
cd python && .venv/bin/python -m pytest -q
cd ../web && npm test
```

See `troubleshooting.md` for the `library-sync` test that enforces this.

## See also

- `docs/guides/web-studio.md`
- `docs/guides/python-api.md`
- `docs/guides/troubleshooting.md`