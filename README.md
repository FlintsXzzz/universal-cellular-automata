# Universal Cellular Automata

A cellular-automata platform where the model is **data, not code** — and where the
same model definition provably produces the same evolution in a browser studio and
in a Python scientific engine.

Not limited to Conway's Life: arbitrary dimensions (1D/2D/3D), arbitrary state
counts, arbitrary neighbourhoods, four boundary conditions, three update orders,
and both discrete and continuous cell values.

## What makes this different

Most CA projects are one implementation with an informal idea of correctness. This
one has three:

1. **`docs/SEMANTICS.md`** — a normative contract written before either engine:
   exact offset ordering, exact boundary index mappings, exact PRNG arithmetic.
2. **Two independent engines** — Python/NumPy and TypeScript/typed-arrays, written
   against the contract, not translated from each other.
3. **A naive reference implementation** (`scripts/reference_impl.py`) — pure Python
   per-cell loops sharing no code with either engine. The shared fixtures were
   generated from *it*.

So "the two platforms agree" is not a claim about porting quality; it is 38 fixtures
where three independently written implementations produce the same cells.

## Quick start — Python

```bash
cd python
python3 -m venv .venv
.venv/bin/pip install -e '.[viz]'

.venv/bin/uca list                                    # 20 library models
.venv/bin/uca run game_of_life --shape 60x40 --steps 40
.venv/bin/uca run rule110 --steps 80
.venv/bin/uca run forest_fire --steps 100 --seed 3 --gif fire.gif --csv fire.csv
.venv/bin/uca validate ../shared/models/lenia.json
.venv/bin/uca experiment sweep.json --out results/
```

```python
from uca_engine import Simulation
from uca_engine.models import GameOfLife

sim = Simulation(GameOfLife(), shape=(80, 60), seed=42)
sim.run(50)
print(sim.statistics()["population"])
```

## Quick start — Web studio

```bash
cd web
npm install
npm run dev      # http://localhost:5173
npm run build
```

Canvas grid with zoom/pan/cell editing, transport controls, model picker, rule
editor, live statistics, pattern library and an in-browser parameter sweep.

## The model format

```json
{
  "id": "game_of_life",
  "name": "Conway's Game of Life",
  "dimensions": 2,
  "states": 2,
  "neighborhood": { "type": "moore", "radius": 1 },
  "boundary": "dead",
  "update": "synchronous",
  "rule": { "type": "life", "birth": [3], "survival": [2, 3] }
}
```

Validation is strict and cross-field (`life` requires 2 states, `elementary`
requires 1 dimension, `generations` requires ≥3 states). A bad model fails at load
with `{code, message, path}` — never silently.

### Supported

| Axis | Values |
| --- | --- |
| Dimensions | 1, 2, 3 |
| States | 2 … 65536 |
| Neighbourhoods | `moore`, `von_neumann`, `custom` offsets |
| Boundaries | `periodic`, `dead`, `reflective`, `clamp` |
| Updates | `synchronous`, `sequential`, `random` |
| Rule types | `life`, `generations`, `elementary`, `totalistic`, `cyclic`, `majority`, `immigration`, `stochastic_fire`, `excitable`, `epidemic`, `vegetation`, `continuous`, `expression` |
| Cell types | `int32` discrete, `float32` continuous |

## Library

**Classical:** Game of Life, HighLife, Seeds, Day & Night, Brian's Brain, Star Wars,
Immigration.
**Elementary:** Rule 30, 90, 110, 184.
**Complex:** Cyclic, Forest Fire, Majority, Excitable Media, Totalistic.
**Scientific:** SIR epidemic, Rock-Paper-Scissors, Vegetation, Lenia (Gaussian-kernel
variant).

Every model carries a literature reference. Where a model is a *simplified* member of
a family rather than a reproduction of a published result, its description says so —
see the Lenia entry, which is explicitly not Chan's bump-function kernel and does not
claim to reproduce Orbium.

**Patterns:** block, blinker, toad, beacon, glider, LWSS, r-pentomino, pulsar, Gosper
glider gun. Each is verified by both cell count and behaviour (periods, translation).

## Tests

```bash
cd python && .venv/bin/python -m pytest -q          # 483 passed, 5 skipped
cd web    && npx vitest run                          # 307 passed
```

The fixtures are the gate: `shared/fixtures/` holds generation-by-generation grids
for all 20 models plus boundary, update-order and initialisation variants. Both
engines replay every one; int32 exactly, float32 within `1e-6`.

## Documentation

| File | Contents |
| --- | --- |
| `docs/SEMANTICS.md` | normative cross-language contract, v1.0 |
| `docs/ARCHITECTURE.md` | layers, data flow, boundary mappings, what is *not* shipped |
| `docs/PROJECT_SPEC.md` | requirements, feature matrix, quality gates |
| `docs/ROADMAP.md` | milestones and honest status |
| `docs/TECH_STACK.md` | versions actually installed and why each choice was made |
| `docs/PERFORMANCE.md` | measured throughput per model and grid size, and what was deliberately not optimised |
| `docs/guides/` | model authoring, custom rules, experiments, troubleshooting |
| `DELIVERY_REPORT.md` | what was built, measured, and what remains |

## Honest limitations

- Continuous models agree to `1e-6`, not bit-exactly: float accumulation order
  differs between NumPy and JavaScript.
- `sequential` and `random` updates are scientifically different from `synchronous`;
  they are compared only within the same mode, never against literature values
  computed synchronously.
- Stochastic rules consume PRNG draws in a fixed documented order. Changing that
  order changes results — it is part of the contract.
- **No GPU acceleration.** Rendering is Canvas 2D, simulation is single-threaded
  typed-array code. A Web Worker offload is designed but not implemented.
- 3D grids are supported by both engines; the studio renders 2D slices only.
- Grids are dense and capped at 2^24 cells.
- The build host is x86_64 Linux (see `docs/TECH_STACK.md`); the studio is *designed*
  and tested for tablet viewports, but was not built on an ARM64 Android device.
