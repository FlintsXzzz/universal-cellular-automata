# Python API

This guide is for developers scripting against `uca_engine` directly. It documents
the `Simulation` class exactly as it exists in `python/uca_engine/core/simulation.py`,
plus the model reference classes in `python/uca_engine/models/__init__.py`.

## Imports

```python
from uca_engine import Simulation, SpecError, Mulberry32, load_library, validate_model
from uca_engine.models import GameOfLife, HighLife, list_models, get_model
from uca_engine.core.spec import load_model_file
```

## `Simulation` constructor

```python
Simulation(
    model: str | dict | model-ref,
    shape: Sequence[int] | None = None,
    seed: int = 0,
    *,
    history_limit: int = 64,
    initialize: bool = True,
)
```

- `model` — a library id string (e.g. `"game_of_life"`), a validated model dict,
  a path-loaded model from `load_model_file(...)`, or a model reference object such
  as `GameOfLife()` (any object exposing `to_dict()` is accepted).
- `shape` — grid shape. 1D `(width,)`, 2D `(height, width)`, 3D `(depth, height, width)`.
  Defaults to the model's `defaultSize` when omitted. Raises `missing_shape` if the
  model has no `defaultSize` and no shape is given.
- `seed` — Mulberry32 seed (default 0; seed 0 is valid and is not replaced).
- `history_limit` — number of past grids retained for `step_back` (default 64).
- `initialize` — if `True` (default), call `reset()` at construction, which applies
  the model's `initialization` config.

The constructor validates the model and shape; an invalid model raises `SpecError`
before any state is allocated.

### Attributes after construction

| Attribute | Type | Notes |
| --- | --- | --- |
| `sim.model` | `dict` | normalised model (includes `_offsets`) |
| `sim.id` | `str` | model id |
| `sim.dimensions` | `int` | 1, 2 or 3 |
| `sim.states` | `int` | state count |
| `sim.dtype` | `numpy.dtype` | `int32` or `float32` |
| `sim.shape` | `tuple[int, ...]` | validated grid shape |
| `sim.spec` | `GridSpec` | shape, boundary, background, offsets; `.cell_count` |
| `sim.rule` | `Rule` | built rule instance |
| `sim.rng` | `Mulberry32` | PRNG handle |
| `sim.seed` | `int` | |
| `sim.generation` | `int` | current generation index |
| `sim.grid` | `numpy.ndarray` | current grid |
| `sim.history_limit` | `int` | |
| `sim.last_step_ms` | `float` | wall-clock of the last step |

## Methods

| Method | Signature | Returns |
| --- | --- | --- |
| `initialize` | `initialize(self, cfg: dict \| None = None)` | `Simulation` |
| `reset` | `reset(self)` | `Simulation` (re-applies the model's init config) |
| `clear` | `clear(self)` | `Simulation` (zeros the grid, gen 0, clears history) |
| `randomize` | `randomize(self, density: float = 0.3)` | `Simulation` |
| `step` | `step(self, n: int = 1)` | `Simulation` |
| `run` | `run(self, steps: int = 100)` | `Simulation` (alias for `step(steps)`) |
| `can_step_back` | `can_step_back(self)` | `bool` |
| `step_back` | `step_back(self)` | `Simulation`; raises `SpecError("no_history", ...)` if empty |
| `statistics` | `statistics(self)` | `dict` (see below) |
| `to_dict` | `to_dict(self)` | `dict` with `model`, `shape`, `dtype`, `generation`, `data` |
| `from_dict` | `from_dict(cls, payload, model=None)` (classmethod) | `Simulation` |
| `save` | `save(self, path)` | `None` (writes `to_dict()` as JSON) |

`initialize(cfg=None)` accepts an init config dict (`{"type": "random", "density": 0.3}`,
`{"type": "from_array", "data": [...]}`, `{"type": "pattern", "name": "glider", "x": 0, "y": 0}`, …).
`None` re-applies the model's own `initialization` block.

### `statistics()` return shape

```python
{
  "generation": int,
  "population": int,        # count of cells with state != 0
  "density": float,         # population / cellCount
  "stateCounts": list[int], # histogram, index = state (continuous: [pop, rest])
  "entropy": float,         # Shannon entropy in bits
  "durationMs": float,      # wall-clock of the last step
}
```

### `to_dict()` / `from_dict()`

`to_dict()` returns `{"model": str, "shape": list, "dtype": str, "generation": int,
"data": list}`. Continuous grids round each value to 6 decimals. `from_dict(payload, model=None)`
reconstructs a `Simulation`; pass `model` to override the model id in the payload.

## Worked examples

### 1. Run a named library model

```python
from uca_engine import Simulation
from uca_engine.models import GameOfLife

sim = Simulation(GameOfLife(), shape=(20, 20), seed=7)
sim.run(5)
print(sim.statistics())
```

Output (verified):

```
{'generation': 5, 'population': 68, 'density': 0.17,
 'stateCounts': [332, 68], 'entropy': 0.6577047787442195,
 'durationMs': 0.20112200036237482}
```

`Simulation("game_of_life", shape=(20, 20), seed=7)` (string id) is equivalent.

### 2. Supply a custom model dict

```python
custom = {
    "id": "my_life", "name": "My Life", "dimensions": 2, "states": 2,
    "neighborhood": {"type": "moore", "radius": 1}, "boundary": "dead",
    "update": "synchronous",
    "rule": {"type": "life", "birth": [3], "survival": [2, 3]},
    "initialization": {"type": "empty"},
}
sim = Simulation(custom, shape=(8, 8), seed=0, initialize=False)
sim.initialize({"type": "centered", "width": 3, "height": 3, "value": 1})
sim.step(3)
print(sim.generation, sim.statistics()["population"])   # 3 12
```

You can also load a model from disk:

```python
from uca_engine.core.spec import load_model_file
m = load_model_file("shared/models/lenia.json")
sim = Simulation(m, shape=(64, 64), seed=0)
```

### 3. Use a fixed initial grid

```python
sim = Simulation("game_of_life", shape=(5, 5), seed=0, initialize=False)
sim.initialize({
    "type": "from_array",
    "data": [0,0,0,0,0, 0,1,1,1,0, 0,1,1,1,0, 0,0,1,0,0, 0,0,0,0,0],
})
print(int(sim.grid.sum()))   # 7
sim.step(1)
print(sim.statistics()["population"])   # 6
```

### 4. Step back

```python
sim.step_back()          # returns to the previous grid
print(sim.generation)    # 0
print(sim.can_step_back())  # False
```

`step_back()` raises `SpecError("no_history", "no previous generation available", "history")`
when the history buffer is empty (for example, before any `step()`). The buffer holds
the last `history_limit` grids (default 64).

### 5. Export statistics to CSV

There is no single "export stats" method; write the rows yourself from `statistics()`:

```python
import csv
sim = Simulation("game_of_life", shape=(10, 10), seed=3)
sim.initialize({"type": "random", "density": 0.3})
with open("stats.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["generation", "population", "density", "entropy", "ms"])
    for _ in range(4):
        sim.step()
        st = sim.statistics()
        w.writerow([st["generation"], st["population"],
                    f"{st['density']:.6f}", f"{st['entropy']:.6f}",
                    f"{st['durationMs']:.6f}"])
```

See `docs/guides/experiments.md` for the experiment runner's long-format CSV, which
adds `run`, `seed` and parameter columns.

### 6. Render a GIF

```python
from uca_engine.visualization.export import save_gif, save_png

sim = Simulation("game_of_life", shape=(16, 16), seed=1)
sim.initialize({"type": "random", "density": 0.3})
save_gif("life.gif", sim, steps=8, fps=10)   # captures current grid + 7 steps
save_png("life.png", sim.grid, sim.states)    # single frame
```

`save_gif(path, simulation, steps, fps=10, mode="state")` deep-copies the
simulation, captures `steps` grids, and writes an animated GIF via matplotlib's
`PillowWriter`. Requires the `viz` extra (matplotlib). `save_png(path, grid, states, mode="state")`
writes one PNG frame. `save_frames_png(dir, simulation, steps)` writes one PNG per
frame into a directory.

## Model reference classes

`uca_engine.models` generates one class per library model at import time:

```python
from uca_engine.models import GameOfLife, HighLife, list_models, get_model

ref = GameOfLife()          # <GameOfLife game_of_life>
sim = Simulation(ref, shape=(80, 60), seed=42)

# overrides replace top-level fields of the model dict
ref2 = GameOfLife(update="sequential")

print(list_models()[0])     # {'id': ..., 'name': ..., 'category': ..., ...}
print(get_model("game_of_life")["id"])   # game_of_life
```

`GameOfLife()` is equivalent to `get_model("game_of_life")` wrapped in a
`_ModelRef`; `Simulation` accepts it because `validate_model` calls `to_dict()` on
any non-dict object exposing it. Overrides are shallow (top-level keys only), so
replacing `rule` replaces the whole rule object.

## See also

- `docs/guides/installation.md`
- `docs/guides/model-authoring.md`
- `docs/guides/custom-rules.md`
- `docs/guides/experiments.md`