# Universal Cellular Automata

A cellular-automata platform where a model is data, not code. The same model
definition drives a browser studio and a Python scientific engine, and both
implementations must produce the same cells.

It is not limited to Conway's Life. It supports 1D, 2D and 3D grids, any state
count, arbitrary neighbourhoods, four boundary conditions, three update orders,
and discrete or continuous cell values.

## What makes this different

Most cellular-automata projects have one implementation and an informal idea of
correctness. This project has three independent ones:

1. `docs/SEMANTICS.md`, the normative contract, written before either engine. It
   fixes offset ordering, boundary index mappings and PRNG arithmetic.
2. Two engines, Python/NumPy and TypeScript/typed arrays. Each was written
   against the contract, not translated from the other.
3. `scripts/reference_impl.py`, a naive per-cell oracle in pure Python that
   shares no code with either engine. The shared fixtures are generated from it.

Cross-platform agreement is therefore not a claim about porting quality. It is a
shared fixture and parity suite in which three independently written
implementations produce the same cells.

## Quick start: Python

```bash
cd python
python3 -m venv .venv
.venv/bin/pip install -e '.[dev]'

.venv/bin/uca list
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

## Quick start: Web studio

```bash
cd web
npm install
npm run dev      # http://localhost:5173
npm run build
```

The studio provides a canvas grid with zoom, pan and cell editing, transport
controls, a model picker, a rule editor, live statistics, a pattern library and
an in-browser parameter sweep. See `docs/guides/web-studio.md`.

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

Validation is strict and cross-field: `life` requires two states, `elementary`
requires one dimension, and `generations` requires at least three states. A bad
model fails at load with `{code, message, path}`, never silently.

### Supported

| Axis | Values |
| --- | --- |
| Dimensions | 1, 2, 3 |
| States | 2 to 65536 |
| Neighbourhoods | `moore`, `von_neumann`, `custom` offsets |
| Boundaries | `periodic`, `dead`, `reflective`, `clamp` |
| Updates | `synchronous`, `sequential`, `random` |
| Rule types | `life`, `generations`, `elementary`, `totalistic`, `cyclic`, `majority`, `immigration`, `stochastic_fire`, `excitable`, `epidemic`, `vegetation`, `continuous`, `expression` |
| Cell types | `int32` discrete, `float32` continuous |

## Library

- **Classical:** Game of Life, HighLife, Seeds, Day & Night, Brian's Brain, Star Wars, Immigration.
- **Elementary:** Rule 30, Rule 90, Rule 110, Rule 184.
- **Complex:** Cyclic, Forest Fire, Majority, Excitable Media, Totalistic.
- **Scientific:** SIR epidemic, Rock-Paper-Scissors, Vegetation, Lenia (Gaussian-kernel variant).

Every model carries a literature reference. When a model is a simplified member
of a family rather than a reproduction of a published result, its description
says so. The Lenia entry, for example, uses a Gaussian-ring kernel, not Chan's
bump function, and does not claim to reproduce Orbium.

**Patterns:** block, blinker, toad, beacon, glider, LWSS, r-pentomino, pulsar and
the Gosper glider gun. Each is verified by cell count and by behaviour (period
and translation).

## Tests

```bash
cd python && .venv/bin/python -m pytest -q
cd web    && npx vitest run
```

Shared fixtures and the parity suite are the gate. `shared/fixtures/` holds
generation-by-generation grids for the library models plus boundary,
update-order and initialization variants. Both engines replay every case: int32
exactly, float32 within `1e-6`.

## Documentation

| File | Contents |
| --- | --- |
| `docs/SEMANTICS.md` | normative cross-language contract, v1.0 |
| `docs/ARCHITECTURE.md` | layers, data flow, boundary mappings, what is not shipped |
| `docs/PROJECT_SPEC.md` | requirements, feature matrix, quality gates |
| `docs/ROADMAP.md` | milestones and status |
| `docs/TECH_STACK.md` | installed versions and the reason for each choice |
| `docs/PERFORMANCE.md` | measured throughput and deliberate non-optimizations |
| `docs/guides/` | installation, model authoring, custom rules, experiments, the web studio, troubleshooting |
| `docs/DELIVERY_REPORT.md` | what was built, measured and what remains |

## Honest limitations

- Continuous models agree to `1e-6`, not bit-exactly, because float accumulation
  order differs between NumPy and JavaScript.
- `sequential` and `random` updates are scientifically different from
  `synchronous`. They are compared only within the same mode, never against
  literature values computed synchronously.
- Stochastic rules consume PRNG draws in a fixed documented order. Changing
  that order changes results, so it is part of the contract.
- No GPU acceleration. Rendering uses Canvas 2D and simulation is
  single-threaded typed-array code. A Web Worker offload is designed but not
  implemented.
- 3D grids run in both engines, but the studio renders 2D slices only.
- Grids are dense and capped at 2^24 cells.
- The build host is x86_64 Linux (see `docs/TECH_STACK.md`). The studio is
  designed for tablet viewports but has not been run on an ARM64 Android device.
