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
| matplotlib | >= 3.8 (optional, `viz` extra) | `python/.venv` |

See `docs/TECH_STACK.md` for the full rationale behind each choice.

## Python engine

```bash
cd python
python3 -m venv .venv
.venv/bin/pip install -e '.[viz]'
```

The `.[viz]` extra pulls in matplotlib, which the PNG/GIF exporters need. The core
engine (simulation, CLI, tests, experiments, CSV/JSON export) works without it.

Verify the console script and the library:

```bash
.venv/bin/uca list
```

Expected: a table of 20 library models (`game_of_life`, `rule110`, `forest_fire`, …)
with columns `id category dim states rule`.

Run a model:

```bash
.venv/bin/uca run game_of_life --shape 60x40 --steps 40
.venv/bin/uca run rule110 --steps 80
.venv/bin/uca run forest_fire --steps 100 --seed 3 --gif fire.gif --csv fire.csv
```

Validate a model file:

```bash
.venv/bin/uca validate ../shared/models/lenia.json
```

Expected: `OK lenia`.

### If matplotlib is missing

Commands that render (`--png`, `--gif`, `save_png`, `save_gif`) import matplotlib at
call time and fail with an `ImportError`/`ModuleNotFoundError` if it is not
installed. Fix by installing the extra:

```bash
.venv/bin/pip install -e '.[viz]'
# or, equivalently:
.venv/bin/pip install 'matplotlib>=3.8'
```

The rest of the engine (stepping, statistics, experiments, validation) does not
import matplotlib and is unaffected.

### Running the Python test suite

```bash
cd python
.venv/bin/python -m pytest -q
```

Expected: `147 passed`. The suite replays every shared fixture in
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

Expected: `64 passed` (6 test files). `npm run typecheck` should print nothing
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