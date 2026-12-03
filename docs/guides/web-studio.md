# Web studio

This guide describes what the web deliverable actually ships today. The repository's
README advertises an interactive studio (canvas, transport controls, model picker,
rule editor, statistics, patterns, experiments, keyboard shortcuts); the code in
`web/src/` does **not** contain that UI. What ships is a minimal React shell plus a
complete in-browser simulation engine and pure rendering helpers. Every feature
below is marked as shipped or not-yet-available so you do not waste time looking for
a control that does not exist.

## What ships

`web/src/App.tsx` renders a single status line. On mount it constructs

```ts
const sim = new Simulation("game_of_life", { shape: [16, 16], seed: 0 });
sim.step(1);
```

and displays `Simulation status: ok gen=1 pop=<n>`. There is no canvas, no controls,
no panels. `web/src/main.tsx` mounts `<App />` into `#root`.

### In-browser engine (`web/src/simulation/`)

The TypeScript engine mirrors the Python engine and is the part that is actually
complete and tested (64 web tests, including 31 fixture replays):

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

## Not yet available (no UI exists)

The following features exist in the engine but have **no user interface**. The
interactive studio described in the README is not shipped:

- Canvas navigation (zoom/pan) — helpers exist in `viewport.ts`; no canvas
  component uses them.
- Selecting and editing a cell — no pointer handlers or grid editor.
- Transport controls (play/pause/step/step-back/reset/speed) — no controls.
- Choosing a model — no model picker; `App.tsx` hard-codes `game_of_life`.
- Editing a rule — no rule editor.
- Statistics panel — `statistics()` exists on `Simulation` but is not displayed.
- Placing a pattern — pattern JSON is bundled but no placement UI.
- Running an in-browser experiment — no experiment panel; `uca experiment` is
  Python-only.
- Importing/exporting — `toDict`/`fromDict` exist but no file IO in the UI.
- Keyboard shortcuts — **none**. There is no `useKeyboard` hook and no keydown
  handler anywhere in `web/src`. The shortcut list is empty.

3D grids are supported by the engine but the studio does not render them; the web
layer renders nothing at all today.

## Running and testing

```bash
cd web
npm install
npm run dev       # http://localhost:5173
npm run build
npm test          # 64 passed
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