# Roadmap

Seven milestones. Each one produced a usable artifact; none is a placeholder.
Status is honest. Anything not finished is marked so, with what remains.

## M1: Foundation ✅

Environment discovery, repo structure, normative semantics document.

- Measured the host (x86_64 Linux, Node 24, Python 3.14) and recorded the delta
  from the assumed ARM64 tablet in `TECH_STACK.md`.
- Wrote `docs/SEMANTICS.md` v1.0: grid layout, offset ordering, boundary mappings,
  update orders, all rule formulas, PRNG, statistics, serialization, and the
  explicitly documented non-equivalences.
- Wrote `shared/schemas/model.schema.json`.
- **Artifact:** a contract precise enough that two people could implement from it
  without talking.

## M2: Model library ✅

20 models and 9 patterns, each with a cited reference.

- Classical: Game of Life, HighLife, Seeds, Day & Night, Brian's Brain, Star Wars,
  Immigration.
- Elementary: Rule 30, 90, 110, 184.
- Complex: Cyclic, Forest Fire, Majority, Excitable Media, Totalistic.
- Scientific: SIR epidemic, Rock-Paper-Scissors, Vegetation, Lenia.
- Patterns verified by cell count and by behaviour (block 4, blinker 3, toad 6,
  beacon 6, glider 5, LWSS 9, r-pentomino 5, pulsar 48, Gosper gun 36).
- **Artifact:** `shared/models/`, `shared/patterns/`, all validated.

## M3: Python core ✅

- `Mulberry32` PRNG with exact 32-bit wrapping.
- `GridSpec` + padded strided accumulation for the synchronous path.
- 13 rule classes, each with `step_sync()` and `cell_value()`.
- Expression parser and NumPy evaluator.
- `Simulation` with init/reset/clear/randomize/step/step_back/run/statistics/IO.
- **Artifact:** a working engine, `523 passed, 5 skipped`.

## M4: Independent reference + fixtures ✅

- `scripts/reference_impl.py`: naive per-cell implementation sharing no code with
  the engine.
- `scripts/gen_fixtures.py`: 38 fixtures covering all 20 models plus boundary,
  update and initialisation variants.
- Fixtures caught three real bugs, including a wrong `beacon` pattern and a PRNG
  state offset caused by eager initialisation.
- **Artifact:** `shared/fixtures/` + manifest, the cross-language oracle.

## M5: Python extras ✅

Visualisation (PNG/GIF), parameter sweeps, periodicity analysis, `uca` CLI,
packaging.

- **Artifact:** a tool a researcher can script against.

## M6: Web studio ✅

- TypeScript engine: grid, RNG, 13 rules, expression evaluator, spec validation,
  simulation, statistics. The suite gates on replaying every fixture in Vitest.
- React studio: canvas with zoom/pan/inspect/edit, transport controls, model
  selector, rule editor, statistics dashboard, experiment panel, pattern library,
  visualisation modes, keyboard shortcuts.
- **Remaining:** component-level integration tests for the React layer (the UI ships; it is not covered by Vitest, which runs in a node environment).

## M7: Integration, optimisation, delivery 🔄

- Cross-platform fixture agreement report.
- Measured performance (no GPU claims; measure before optimising).
- `README.md`, `CHANGELOG.md`, `DELIVERY_REPORT.md`, user guides.
- **Milestone status (2026-12-08):** Python **523 passed, 5 skipped**, web **372 passed**, tsc clean, Vite build deterministic, fixture regeneration byte-identical, three-way parity green. Counts are current measurements; re-run `scripts/verify.sh` for the full gate. See `docs/DELIVERY_REPORT.md`, `docs/PERFORMANCE.md`, `CHANGELOG.md`.

## Post-1.0 backlog (not started, listed for honesty)

- Web Worker offload of the step loop.
- Sparse grid mode for large, very sparse patterns.
- WebGL renderer.
- 3D slice navigation in the studio.
- Rule authoring UI for the `expression` grammar with live parse errors.
