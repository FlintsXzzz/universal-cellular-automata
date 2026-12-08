# Web studio

This guide describes what the web deliverable actually ships. The interactive
studio is implemented in `web/src/` (canvas, transport controls, model picker,
rule editor, statistics, patterns, experiments, import/export, keyboard
shortcuts) on top of the complete TypeScript simulation engine and pure rendering
helpers.

## Studio shell

`web/src/App.tsx` composes the canvas, transport bar, and the panel rail
(`ModelPicker`, `RuleEditor`, `StatisticsPanel`, `PatternLibrary`,
`ExperimentPanel`, `ImportExport`, `Inspector`) around `useSimulation`,
`useViewport` and `useKeyboard`. `web/src/main.tsx` mounts `<App />` into `#root`.

### In-browser engine (`web/src/simulation/`)

The TypeScript engine mirrors the Python engine and is the part that is actually
complete and tested (307 web tests, including fixture replays and 190 parity
cases):

- `simulation.ts` — `Simulation` class with the same lifecycle as Python:
  `initialize`, `reset`, `clear`, `randomize`, `step(n)`, `stepBack`,
  `canStepBack`, `run`, `statistics`, `toDict`, `fromDict`.
- `grid.ts` — `Grid` over `Int32Array`/`Float32Array`, boundary resolution,
  `expandOffsets`, `validateShape`, `SpecError`.
- `rules.ts` — all 13 rule types with `stepSync`/`cellValue`.
- `expression.ts` — the same recursive-descent parser and evaluator.
- `spec.ts` — the same validation rules and error codes.
- `rng.ts` — Mulberry32, bit-identical to Python.
- `statistics.ts` — population, state counts, density, entropy.

Constructor shape differs from Python:

```ts
import { Simulation } from "./simulation/simulation";
const sim = new Simulation("game_of_life", { shape: [80, 60], seed: 42 });
sim.randomize(0.3);
sim.step(50);
console.log(sim.statistics().population);
```

`Simulation(model, options?)` accepts a model id string or a validated
`ModelSpec`, and `options` is `{ shape?, seed?, initialize?, historyLimit? }`.
There is no `run(steps)` default of 100 in the web engine's documented surface
beyond `step`; use `sim.step(n)`.

### Rendering helpers (`web/src/rendering/`)

These are pure functions with no DOM dependency. They exist but are not wired to any
component:

- `viewport.ts` — `fitTransform`, `cellToScreen`, `cellRect`, `screenToCell`,
  `zoomAt`, `pan`; constants `DEFAULT_MIN_SCALE = 1/16`,
  `DEFAULT_MAX_SCALE = 48`. Supports zoom anchored at a screen point and panning
  by deltas.
- `palette.ts` — `stateColor(value, nStates, mode)`, `discretePalette(nStates)`,
  `PaletteMode = "state" | "heatmap" | "density"`, `ACCENT`. The discrete palette
  uses the same golden-angle HSL wheel (hue step 137.508°) as
  `python/uca_engine/visualization/colormap.py`.

## Studio UI (`web/src/components`, `web/src/hooks`)

Shipped and wired to the engine:

- Canvas navigation (zoom/pan/pinch), cell selection and hover, with the
  `Inspector` editing the selected cell.
- Transport controls (play/pause/stop/step/step-back/reset/clear/randomize/speed).
- Model picker over the 20-model shared library.
- Rule editor with inline `{code, message, path}` validation errors.
- Live statistics panel (population, state counts, density, entropy, sparkline).
- Pattern library with canvas thumbnails; placement goes through the simulation
  controls so statistics refresh and step-back can undo it.
- In-browser parameter sweep (`ExperimentPanel`) with CSV export.
- Import/export of model JSON and grid frames.
- Keyboard shortcuts (`useKeyboard`: space, s, b, r, c, arrows, 0).

Known gaps:

- The React layer has **no automated tests**; Vitest runs in a node environment.
  Engine, rendering math and library sync are covered.
- 3D grids run in the engine but the studio renders only the `z = 0` 2D slice,
  with no slice navigation.
- Touch targets and some control labels fall short of full accessibility
  guidance; the UI is usable but not audited against WCAG.

## Running and testing

```bash
cd web
npm install
npm run dev       # http://localhost:5173
npm run build
npm test          # 372 passed
npm run typecheck # tsc --noEmit, no output on success
```

## Library synchronisation

`web/src/models/` and `web/src/patterns/` are byte-for-byte copies of
`shared/models/` and `shared/patterns/`. `tests/library-sync.test.ts` compares
them and fails if they drift. If you edit a model under `shared/`, copy the files
and re-run `npm test`:

```bash
cp shared/models/*.json web/src/models/
cp shared/patterns/*.json web/src/patterns/
```

See `docs/guides/troubleshooting.md`.

## See also

- `docs/guides/installation.md`
- `docs/guides/python-api.md`
- `docs/ARCHITECTURE.md` (layer map, designed-but-not-shipped list)