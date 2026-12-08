# AGENTS.md — Universal Cellular Automata

Cellular-automata platform: model is **data, not code**. One normative contract
(`docs/SEMANTICS.md`, v1.0) is implemented twice — Python/NumPy engine and
TypeScript/typed-arrays web studio — plus a naive independent reference
(`scripts/reference_impl.py`); shared fixtures prove all three agree.
Cross-platform agreement is the primary correctness gate; run `scripts/verify.sh`.

## Layout

- `python/` — `uca-engine` package (`uca_engine/`), `uca` CLI; venv at `python/.venv`; tests `python/tests/`.
  - `uca_engine/core/` — `rng.py` (Mulberry32, cross-language identical), `grid.py`, `spec.py` (strict validation → normalised dict + `_offsets`, `{code,message,path}` errors; `SHARED_MODELS`/`SHARED_SCHEMAS` read from repo `shared/`), `simulation.py`.
  - `uca_engine/rules/` — 13 rule types; every rule implements dual methods `step_sync` + `cell_value` (scalar path for `sequential`/`random` immediate visibility); `expression.py` grammar/evaluator.
  - `uca_engine/neighborhoods/`, `models/` (loads `shared/models`, builds per-model `_ModelRef`s at import; `GameOfLife`, …), `experiments/`, `analysis/`, `visualization/`, `cli.py`.
- `web/` — Vite 5 + React 18 + TS `strict` (`noUnusedLocals`, `noUnusedParameters`); `src/simulation/` mirrors Python API (`stepSync`/`cellValue`, same validation/error codes); `src/rendering/`, `src/components/`, `src/workers/`, `src/experiments/`; tests `web/tests/*.test.ts` (Vitest, `environment: node`); **own copies** of shared JSON in `web/src/models` + `web/src/patterns`, kept identical to `shared/` by `web/tests/library-sync.test.ts`; `web/verify.cjs` ad-hoc headless-Chrome smoke, not part of npm test or verify.sh.
- `shared/` — `models/` 20-library JSON, `schemas/` (`model.schema.json`, per-model, `initialization.json`), `patterns/`, `fixtures/` (**generated**; `manifest.json`, `rng_consumption.json`, `initialization.json`).
- `scripts/` — `verify.sh` full gate; `gen_fixtures.py`; `gen_rng_fixtures.py`; `reference_impl.py` naive reference (no `uca_engine` imports); `bench.py`.
- `docs/` — `SEMANTICS.md` **normative contract**; `ARCHITECTURE.md`; `PROJECT_SPEC.md`; `TECH_STACK.md`; `PERFORMANCE.md`; `ROADMAP.md`; `AUDIT_REPORT.md`; `DELIVERY_REPORT.md`; `guides/`. README lists honest limitations.
- No `AGENTS.md`/`CLAUDE.md` inside repo; no `.github` CI; no pre-commit/linter/formatter config; no repo `opencode.json`. `examples/` empty. Git repo `master`, HEAD `c59b924` (working tree may be dirty).

## Commands (verified)

Python (`cd python`, use `.venv/bin/…`; venv is `python/.venv`, not repo root):
```bash
# setup: repo venv is uv-created and has NO pip inside. `viz`=matplotlib; numpy>=1.26; py>=3.12
uv pip install --python .venv/bin/python -e '.[viz]'        # current repo venv; or fresh `python3 -m venv .venv` + `.venv/bin/pip install -e '.[viz]'` (README)
.venv/bin/python -m pytest -q                               # full suite (523 passed, 5 skipped)
.venv/bin/python -m pytest -q tests/test_semantics.py       # single file
.venv/bin/python -m pytest -q tests/test_semantics.py -k name # single test
# CLI verified as `python -m uca_engine.cli` (what verify.sh uses); `uca` script exists only after editable install
.venv/bin/python -m uca_engine.cli list
.venv/bin/python -m uca_engine.cli run game_of_life --shape 60x40 --steps 40
.venv/bin/python -m uca_engine.cli validate ../shared/models/lenia.json
```

Web (`cd web`):
```bash
npm install
npm run dev          # vite, http://localhost:5173
npm run typecheck    # tsc --noEmit   (also `npx tsc --noEmit`)
npx vitest run                         # full (372 passed)
npx vitest run tests/simulation.test.ts # single file
npm run build        # vite build
```

Full verification gate (repo root):
```bash
scripts/verify.sh            # python pytest + validate all shared/models + pattern check
                             # + fixture byte-identical regen + tsc + vitest + vite build
scripts/verify.sh --fast     # skip fixture regeneration
```
Requires `python/.venv` and `web/node_modules`; runs web parts only if `web/node_modules` exists.
Order inside web: **typecheck → test → build**. `verify.sh` prints `all gates green` (last run verified).

Fixtures (regenerate after any semantic change; output must be byte-identical otherwise):
```bash
python/.venv/bin/python scripts/gen_fixtures.py   # from repo root; generated from scripts/reference_impl.py
```

## Gotchas

- **Contract first.** Change `docs/SEMANTICS.md` before/with engine changes; keep Python + TS + `reference_impl.py` in sync; int32 byte-exact, float32 tolerance `1e-6` (accumulation order differs); `sequential`/`random` compared only within same mode; PRNG draw order is contract; offsets lexicographic; boundary mappings exact. Read `docs/ARCHITECTURE.md`.
- **Don't hand-edit `shared/fixtures/`.** Regenerate via `scripts/gen_fixtures.py`; verify.sh re-runs it and requires byte-identical output. If engines disagree, fix the engine; change fixture only via contract change + regen.
- **Keep copies in sync.** `shared/models` ↔ `web/src/models`, `shared/patterns` ↔ `web/src/patterns`, `shared/` ↔ Python `SHARED_MODELS`; `library-sync.test.ts` + verify.sh enforce. Edit shared JSON + schema, then `uca validate`.
- **`_REPO_ROOT = parents[2]`** in `cli.py`/`spec.py`; engine reads `shared/` relative to repo — don't move package outside repo or run from installed site-packages without editable install.
- Model validation strict/cross-field (`life`⇒2 states, `elementary`⇒1D, `generations`⇒≥3 states, etc.); hard error, never silent clamp; `uca` exits 1 on usage errors. Max cells 2^24, max states 65536, max neighbourhood offsets 4096.
- Python tests rely on `python/tests/conftest.py` adding repo root + `python/` to `sys.path`; run pytest from `python/`. `gen_fixtures.py` inserts `scripts/`+`python/` itself; run from repo root.
- `scripts/verify.sh` itself **rewrites `shared/fixtures/`** during the determinism check; expect mtime changes, not content.
- No GPU; single-threaded; Web Worker offload designed not implemented; 3D studio renders 2D slices; `docs/PROJECT_SPEC.md` quality gates reference `scripts/verify.sh`.
