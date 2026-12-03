# Custom rules (`expression`)

This guide covers the `expression` rule type: the grammar, bindings, semantics and
worked examples. Sources: `docs/SEMANTICS.md` §5.11 and
`python/uca_engine/rules/expression.py` (mirrored in
`web/src/simulation/expression.ts`).

## When to use it

An `expression` rule lets you define a new transition without writing engine code.
The expression is evaluated per cell and must yield an integer in `[0, states-1]`;
the engine clamps out-of-range results to that range instead of crashing.

Model snippet:

```json
"rule": { "type": "expression", "source": "if(n==3, 1, if(n==2 and s==1, 1, 0))" }
```

The field is `source`; `expression` is also accepted by both engines.

## Bindings

| Binding | Meaning |
| --- | --- |
| `s` | own state |
| `n` | number of neighbours equal to `1` |
| `t` | sum of neighbour states |
| `x` | coordinate along the last axis (width) |
| `y` | coordinate along the axis before it (height); `0` in 1D |
| `z` | coordinate along the first axis (depth); `0` unless 3D |
| `g` | generation index |
| `r()` | uniform `[0,1)` draw from the engine PRNG |

Axis order is `(depth, height, width)` in 3D, `(height, width)` in 2D, `(width,)`
in 1D. In 3D, `y` is the *middle* axis and `z` the first; mapping both `y` and
`z` to the first axis is a known bug pattern covered by regression tests.

Constants: `pi`, `e`.

## Grammar

Numbers (integers or floats, including `e`/`E` exponents), identifiers, and:

- Arithmetic: `+ - * / %`
- Comparisons: `< > <= >= == !=`
- Logic: `and`, `or`, `not`
- Unary: `-x`, `+x`
- Grouping: `( ... )`
- Functions: `if(cond, a, b)`, `min(a, b)`, `max(a, b)`, `floor(x)`, `abs(x)`
- The PRNG function `r()` (no arguments)

Precedence, lowest to highest: `or` < `and` < `not` < comparisons < `+ -` <
`* / %` < unary `- +` < calls/primary. Comparisons do not chain: `a < b < c` is
parsed as `(a < b) < c`.

## What is deliberately unsupported

- Assignment, statements, or multiple expressions.
- Function definitions, lambdas, property access, indexing.
- Any variable other than the bindings above (and `pi`/`e` constants).
- `r` as a bare variable: you must call `r()`.
- Bitwise operators.
- Loops or recursion.

Unparsable input is a hard error at load time (`bad_expression`), never a mid-run
crash. Errors include `unexpected character`, `expected ')' but found ...`,
`unknown variable '...'`, `unknown function '...'`, `... expects N arguments`,
`unexpected trailing token`.

## Semantics of `/` and division by zero

Both engines define `a / b` as:

- if `b == 0`: result `0` (no exception, no `NaN`/`Infinity`).
- otherwise: `a / b` as floating point.

`%` is floored modulo: the result has the sign of the divisor, and `a % 0` is `0`
in the web engine (Python's `np.mod` returns `NaN` for a zero divisor, but the
expression path uses `np.mod` only when the divisor is non-zero in the Python
implementation's guarded form; in practice keep divisors non-zero or guard with
`if`). For portability, guard divisions: `if(b == 0, 0, a / b)`.

## Error behaviour

- Parse errors raise `SpecError("bad_expression", ..., "rule.source")` at model
  load time.
- Out-of-range results are clamped to `[0, states-1]` (Python floors `value + 0.5`
  then clamps; the web engine does the same). No exception is raised mid-run.
- Stochastic expressions using `r()` consume one PRNG draw per cell in row-major
  order, so seeded runs reproduce across platforms.

## Worked examples (verified)

### 1. Game-of-Life equivalent

```python
source = "if(n==3, 1, if(n==2 and s==1, 1, 0))"
```

Verified against the built-in `game_of_life` model: identical grids for 15 steps on a
20x20 grid (seed 4). Result after 15 steps: population 71 in both.

```python
from uca_engine import Simulation
import numpy as np

a = Simulation("game_of_life", shape=(20, 20), seed=4)
b = Simulation(expr_model(source), shape=(20, 20), seed=4)
b.grid = a.grid.copy()
for _ in range(15):
    a.step(); b.step()
assert np.array_equal(a.grid, b.grid)
```

### 2. Coordinate-dependent rule

A checkerboard that lights cells whose `x` and `y` are both even:

```python
source = "if(x % 2 == 0 and y % 2 == 0, 1, 0)"
```

Verified on a 6x6 grid: 9 live cells, forming a 3x3 checkerboard of lit cells.

```python
m = {"id": "coord", "name": "Coord", "dimensions": 2, "states": 2,
     "neighborhood": {"type": "moore", "radius": 1}, "boundary": "dead",
     "update": "synchronous",
     "rule": {"type": "expression", "source": source},
     "initialization": {"type": "empty"}}
sim = Simulation(m, shape=(6, 6), seed=0, initialize=False)
sim.step()
# sim.grid has 9 ones
```

### 3. Predator/prey-ish rule using `s`, `n`, `t`

A three-state rule (0 empty, 1 prey, 2 predator):

```python
source = (
    "if(s==0, if(t>=4, 1, 0), "
    "if(s==1, if(n>=2 and n<=3, 1, 2), 0))"
)
```

Verified on a 24x24 grid (seed 11, density 0.35): after 5 synchronous steps the
population counts are prey=259, predator=137, empty=180 (from prey=217 at gen 0).
`n` counts prey neighbours, `t` is the total neighbour state sum (so a cell near
predators has a higher `t`), and `s` selects the branch.

### Division by zero check

```python
from uca_engine.rules.expression import compile_expression
fn = compile_expression("if(n==0, 0, s/n)")
assert fn({"n": 0, "s": 1}) == 0
```

## See also

- `docs/guides/model-authoring.md`
- `docs/guides/python-api.md`
- `docs/SEMANTICS.md` §5.11