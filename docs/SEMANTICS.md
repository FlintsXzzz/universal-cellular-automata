# UCA Engine — Normative Semantics

This document is the **normative contract**. The Python engine and the TypeScript
engine must produce byte-identical discrete states for any model defined here.
Where an implementation choice is ambiguous, this document decides it.

Version: `1.0`

---

## 1. Grid

A grid is a dense, row-major array of cells.

- `dimensions` ∈ {1, 2, 3}
- shape:
  - 1D → `(width,)`
  - 2D → `(height, width)`
  - 3D → `(depth, height, width)`
- Cells are indexed `[y][x]` for 2D (row `y`, column `x`).
- **Dtype**: `int32` for discrete models, `float32` for continuous models.
- A grid is *serialized* as a flat list in row-major order:
  `index = y * width + x` (2D), `index = (z * height + y) * width + x` (3D).

Resource limits (enforced by both engines; fixed module constants, not runtime
configuration):

| Limit | Default |
|---|---|
| max cells | 16,777,216 (2^24) |
| max states | 65,536 |
| max neighborhood offsets | 4,096 |

Exceeding a limit is a **hard error**, never a silent clamp.

---

## 2. Neighborhood

A neighborhood is a set of integer offsets relative to the center cell.

```json
{ "type": "moore", "radius": 1 }
{ "type": "von_neumann", "radius": 1 }
{ "type": "custom", "offsets": [[-1,-1],[-1,0],[-1,1],[0,-1],[0,1],[1,-1],[1,0],[1,1]] }
```

Built-in expansion, for offset `d = (d1..dn)` and radius `r`:

- **moore**: all `d` with `max(|d_i|) <= r`, excluding the zero offset.
  Chebyshev distance.
- **von_neumann**: all `d` with `sum(|d_i|) <= r`, excluding the zero offset.
  Manhattan distance.
- **custom**: the offsets are used verbatim; the zero offset is rejected.

The **order** of offsets is part of the contract:

> Lexicographic ascending by the tuple `(d1, d2, ..., dn)`, with negative
> numbers ordered normally (`-1 < 0 < 1`).

Both engines sort expanded offsets with this comparator before use. This makes
the neighbor *list* (not just the multiset) identical, which matters for
asynchronous/sequential update orders and for deterministic tie-breaks.

Neighbor count for the center cell `c` is `len(offsets)` — it does **not**
shrink at borders; border cells substitute out-of-bounds values per §3.

---

## 3. Boundary conditions

For a query at index `p` in axis `i` of length `n`, out-of-bounds resolution:

| Condition | Behavior |
|---|---|
| `periodic` | `p mod n` with Python/JS floored modulo (result always in `[0, n)`) |
| `dead` | value `background` (default `0`) |
| `reflective` | mirror without repeating the edge: `-1 → 0`, `n → n-1`, `-2 → 1`, … |
| `clamp` | `min(max(p, 0), n-1)` |

`reflective` formula, per axis:

```
if p < 0:        p = -p - 1
if p >= n:       p = 2*n - p - 1
```

For radius > 1 the reflection is applied repeatedly until in range
(equivalent to a triangle-wave fold). This is required for correctness with
`radius >= n`.

`dead` and `clamp` differ only for `radius > 1` at corners in 1D; both are
provided because `clamp` is the classical "fixed" boundary used in several
published CA papers.

**Floored modulo** is mandatory in both languages. JavaScript `%` truncates
toward zero, so `(-1) % 10 === -1`. Implementations MUST use
`((p % n) + n) % n`.

---

## 4. Update strategies

| Strategy | Definition |
|---|---|
| `synchronous` | every cell reads the previous generation; results written to a new buffer (double buffering) |
| `sequential` | cells are visited in row-major order; each write is visible to later cells in the same generation |
| `random` | cells are visited in a permutation drawn from a seeded PRNG; writes are visible immediately |

**Reserved, not implemented:** `asynchronous_random_subset` (update each cell with
probability `p`). The name is reserved here so it is not reused for something
different, but **neither engine implements it** and both reject it at validation
with `unknown_update`. It is not advertised in the UI.

For `random`, the permutation is generated with the **same PRNG algorithm in
both engines** (§7) so that seeded runs are reproducible across platforms. The
algorithm is fixed, not left to the standard library:

```
perm = [0, 1, ..., n-1]
for i in (n-1) down to 1:
    j = floor(random() * (i + 1))      # random() in [0,1), so j in [0, i]
    swap perm[i], perm[j]
```

Descending Fisher-Yates, one draw per iteration, `j` taken with `floor` (never
rounded). Ascending Fisher-Yates produces a different permutation for the same
draw sequence and is therefore non-conforming.

Rules that consume randomness (`stochastic_fire`, `epidemic`, `vegetation`)
draw their per-generation random values as full-grid arrays in row-major cell
order **before any cell is written**, in every update strategy. The number of
draws per generation is therefore independent of traversal order, and
`sequential`/`random` differ from `synchronous` only in when writes become
visible, not in which random values a cell receives. `expression`'s `r()` is
different: it is evaluated per cell during traversal (one draw per cell), so
under `sequential`/`random` the values follow traversal order; only the
`synchronous` order (row-major) is fixed across engines.

`sequential` and `random` are *not* equivalent to `synchronous` and this is
scientifically significant: they break the simultaneity assumption that most
published CA definitions rely on. Results from those modes must not be compared
against literature values computed synchronously.

---

## 5. Rule families

All rules are pure functions
`next(state, neighbor_states, context) -> new_state`.
`neighbor_states` is the ordered list from §2. `context` carries the cell
coordinate, generation index, PRNG handle and model parameters.

### 5.1 `life` — outer-totalistic binary (B/S)

Requires exactly 2 states.

```
n = count of neighbors with state == 1
if state == 1: next = 1 if n in survival else 0
if state == 0: next = 1 if n in birth    else 0
```

`birth` and `survival` are sorted, deduplicated lists of integers.
Notation in docs: `B3/S23`.

### 5.2 `generations` — B/S with a decay tail

Requires `states >= 3`. States `0..states-2` are "alive-ish", `states-1` is the
**dying** state.

```
n = count of neighbors with state != 0 and state != states-1   (i.e. "live")
if state == states-1:  next = 0                       # decay
elif state != 0 and n in survival: next = state       # survive, keep identity
elif state == 0 and n in birth:    next = 1           # born
elif state != 0:                   next = state + 1    # start dying
else:                              next = 0
```

`state + 1` never exceeds `states-1` because the `state == states-1` branch is
handled first.

**Brian's Brain** is `generations` with `states=3`, `birth=[2]`, `survival=[]`.

### 5.3 `elementary` — Wolfram 1D

Requires `dimensions=1`, `states=2`, neighborhood `radius=1` (offsets `[-1, +1]`).

Wolfram code `k` in `[0, 255]`. Bit index for a local triple `(left, center, right)`:

```
i = (left << 2) | (center << 1) | right      # 0..7
next = (k >> i) & 1
```

This is the standard convention: rule 30 means `00011110` in binary, so
`i=0 → 0`, `i=4 → 1`, `i=7 → 0`.

### 5.4 `totalistic` — k-color totalistic

```
s = sum(neighbor_states)                     # NOT including the center
next = table[min(s, len(table)-1)]
```

`table` has `len(offsets) * (states-1) + 1` entries. A shorter table is an
error. An optional `include_center: true` adds the center state to `s`.

### 5.5 `cyclic`

```
s = state
if count(neighbors with state == (s + 1) mod states) >= threshold:
    next = (s + 1) mod states
else:
    next = s
```

### 5.6 `majority`

```
counts = histogram of neighbor states (center excluded)
m = max count
if m * 2 > len(offsets):                     # strict majority
    next = smallest state achieving m
else:
    next = state                              # no strict majority → hold
```

### 5.7 `immigration` — 3-state colored life

States `0` empty, `1` color A, `2` color B.

```
live = neighbors with state in {1, 2}
n = len(live)
if state != 0:
    next = state if n in survival else 0
else:
    if n in birth:
        c1 = count(state==1), c2 = count(state==2)
        next = 1 if c1 > c2 else 2 if c2 > c1 else 0
    else:
        next = 0
```

Default `birth=[3]`, `survival=[2,3]`.

### 5.8 `stochastic_fire` — forest fire / wildfire

States `0` empty, `1` tree, `2` burning.

```
if state == 2: next = 0
elif state == 1:
    if any neighbor == 2: next = 2
    elif rand() < lightning: next = 2
    else: next = 1
else:
    next = 1 if rand() < growth else 0
```

`rand()` is drawn from the engine PRNG **in row-major cell order** so seeded
runs match across platforms. The rule is isotropic: an optional `wind` bias is
**not implemented** and is not read from the model, so `parameters.wind` has no
effect in either engine.

### 5.9 `excitable` — generic excitable media

States `0` resting, `1` excited, `2..k-1` refractory of decreasing depth.

```
if state == 0:
    next = 1 if count(neighbors == 1) >= threshold else 0
elif state == k-1:
    next = 0
else:
    next = state + 1
```

### 5.10 `continuous` — Lenia / SmoothLife

Float32 grid. A **kernel** `K` of radius `R` (float, sampled on the integer
lattice with `r <= R`), normalized so `sum(K) == 1`.

```
U(x)  = sum over offsets d of K(d) * A(x + d)        # potential, boundary-aware
G(U)  = 2 * exp(-((U - mu) / sigma)^2 / 2) - 1      # growth, in [-1, 1]
A'(x) = clip(A(x) + dt * G(U(x)), 0, 1)
```

Kernel sampling (normative):

```
ring(r) = exp(-((r - R) / (R/2))^2 / 2)             # gaussian ring
K(d)    = ring(|d|) if |d| <= R else 0
K       = K / sum(K)
```

The kernel is sampled on the model's neighbourhood offsets, ordered per §2:
every integer `d` with `|d| <= R` must be present in the neighbourhood (a hard
error otherwise), and offsets with `|d| > R` receive weight 0. Lenia is
evaluated synchronously only.

Floating point: both engines use IEEE-754 binary32 accumulation order given by
the ordered offset list, but Python accumulates in float64 and casts to
float32 at the end of each generation, while JS accumulates in float64 too.
Consequence: agreement is to `1e-6` absolute, not bit-exact. Tests assert
`max|Δ| <= 1e-6`.

### 5.11 `expression` — user-defined

A restricted expression evaluated per cell with bindings:

| Binding | Meaning |
|---|---|
| `s` | own state |
| `n` | number of neighbors equal to `1` |
| `t` | sum of neighbor states |
| `x` | coordinate along the **last** axis (inner, i.e. width) |
| `y` | coordinate along the axis before it (height); `0` in 1D |
| `z` | coordinate along the **first** axis (depth); `0` unless 3D |
| `g` | generation index |
| `r()` | uniform `[0,1)` from the engine PRNG |

Axis order follows 2.1: `(d, h, w)` in 3D, `(h, w)` in 2D, `(w,)` in 1D. So in
3D, `y` is the *middle* axis and `z` the first — using the first axis for both
`y` and `z` is a bug that only manifests in 3D and is covered by a regression
test in both engines.

Grammar: numbers, `+ - * / %`, comparisons, `and or not`, `if(cond, a, b)`,
`min`, `max`, `floor`, `abs`, and the bindings above. No assignment, no
function definition, no property access. Parsed by a **shared recursive-descent
parser** reimplemented identically in both engines; unparsable input is a hard
error at load time. `%` is **floored modulo** matching Python/NumPy: the
result has the sign of the divisor (or is zero), e.g. `-2 % -3 == -2`; `x % 0`
evaluates to `0`.

The expression must return an integer in `[0, states-1]`; out-of-range results
are clamped to that range (silently) rather than crashing mid-run.

Operands of `and`, `or`, and all function calls are evaluated **eagerly**, in
both engines: there is no short-circuiting. Consequently an expression that
calls `r()` in a branch that a short-circuiting implementation would skip still
consumes exactly one draw per evaluated cell. This matches the pre-drawn
`r()` value used on the synchronous path and the per-cell draw used under
`sequential`/`random`.

### 5.12 `epidemic` — lattice SIR

States `0` susceptible, `1` infectious, `2` recovered. Requires exactly 3
states. Parameters: `beta` (infection, default `0.3`), `gamma` (recovery,
default `0.1`).

Each generation draws two full-grid arrays in row-major order **before any
cell is written**: `r1` (recovery), then `r2` (infection) — `2 * cell_count`
draws, independent of update mode. For a cell with `k` infectious neighbours:

```
p_infect = 1 - (1 - beta) ** k
if state == 1: next = 2 if r1 < gamma else 1
elif state == 0: next = 1 if r2 < p_infect else 0
else: next = state            # recovered stays recovered
```

### 5.13 `vegetation` — binary patch occupancy

States `0` empty, `1` vegetation. Requires exactly 2 states. Parameters:
`growth` (default `0.02`), `mortality` (default `0.005`), `spread` (default
`0.05`).

Each generation draws three full-grid arrays in row-major order **before any
cell is written**: `r1` (mortality), `r2` (growth), `r3` (spread) —
`3 * cell_count` draws, independent of update mode. With
`near = any neighbour == 1`:

```
if state == 1: next = 0 if r1 < mortality else 1
else:          next = 1 if (r2 < growth or (r3 < spread and near)) else 0
```

Both rules are discrete (int32) only; float32 is reserved for `continuous`.

---

## 6. Initialization

| Type | Definition |
|---|---|
| `empty` | all cells `background` (0) |
| `random` | each cell is `1` with probability `density`, else `0` — drawn in row-major order |
| `random_states` | each cell is drawn uniformly from `0..states-1` — row-major, one draw per cell. If `density < 1`, a **second** row-major pass of one draw per cell keeps the drawn value with probability `density`, otherwise the cell is 0. At `density == 1` the second pass is **not drawn at all** — draw consumption is normative |
| `uniform` | all cells set to `value` |
| `centered` | a rectangular patch of size `w × h` centered, set to `value` |
| `pattern` | a named pattern from `shared/patterns/*.json` placed at an offset |
| `noise` | continuous models: uniform floats in `[0,1)` scaled by `amplitude` |
| `from_array` | explicit flat array, validated for length and state range |

`centered` is defined for 1D and 2D grids only, and `pattern` for 2D only; other
dimensions are a hard error.

All stochastic initialization draws from the engine PRNG in row-major order.

How many draws an operation consumes is part of the contract, not an
implementation detail: two engines can share a PRNG and a seed and still diverge
at generation 1 if one of them wastes a draw. `shared/fixtures/rng_consumption.json`
pins the draw count for every stochastic initialisation and every stochastic rule
step, with expectations computed from the reference PRNG.

---

## 7. Deterministic PRNG (cross-platform)

Both engines implement **mulberry32**:

```js
function mulberry32(a) {
  return function () {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
```

Python equivalent uses 32-bit wrapping arithmetic (`& 0xFFFFFFFF`) and unsigned
right shifts. Seed `0` is valid and must not be replaced by a default.

Consequence: identical seeds produce identical sequences in both languages, so
stochastic models are testable across platforms.

---

## 8. Statistics

Per generation:

- `population` — count of cells with state `!= 0`
- `stateCounts` — histogram over all states, index = state
- `density` — `population / cellCount`
- `entropy` — Shannon entropy in bits over `stateCounts` (0 if population is 0)
- `durationMs` — wall-clock of the last step, measured by the host

`entropy = -Σ p_i log2 p_i` over non-zero `p_i` where `p_i = count_i / cellCount`.

For continuous (float32) grids, `population` counts cells with value `!= 0` and
`stateCounts` is the two-entry summary `[zeroCells, nonZeroCells]`; `entropy` is
computed over those two bins.

---

## 9. Serialization

Grid → `{"shape": [h, w], "dtype": "int32", "data": [...]}` with `data` a
row-major flat array. Continuous grids use `dtype: "float32"` and rounded to
6 decimal places in JSON to keep fixtures readable; comparisons use `1e-6`.

Model JSON is validated against `shared/schemas/model.schema.json` before use.
Invalid input produces a structured error `{code, message, path}`, never a
partially-applied model.

### PRNG state and seed provenance

`Simulation.to_dict()` / `toDict()` include additive `seed` and `rngState`.
`seed` is provenance for construction/replay; it is not restored as a PRNG
override and is not the current generator state. `rngState` is the normative
current state: a single unsigned 32-bit integer `a` (`0 .. 0xFFFFFFFF`, wrapped
on input) in §7's mulberry32. `get_state`/`set_state` (Python) and
`getState`/`setState` (TypeScript) read/write it.

Restoration is explicit and additive. `from_dict` / `fromDict` preserve today's
behavior when `seed` and `rngState` are absent. When `seed` is present it sets
construction/replay provenance; when `rngState` is present it restores the
exact current `a` after construction. If both are present, `rngState` wins for
continuation; `seed` is still provenance. No silent reseed. A serialized
`rngState` restores the *next* random draw with no double-draw or skipped draw.

This is not a full checkpoint. `history` is not serialized; no replay log is
specified. `step_back` restores grid + `generation` only and does **not** rewind
or restore PRNG state (see §4). A saved snapshot must not be described as undo,
time travel, or full replay.

`expression`'s `r()` consumes exactly one PRNG draw per evaluated cell in both
engines; operands are evaluated eagerly (§5.11). A serialized `rngState` after
`r()` therefore reflects every draw already consumed, including eager branches,
and restoring it reproduces subsequent draws.

No change is made to shared model schema `additionalProperties:false`; this is
serialization-layer only.

---

## 10. What is deliberately *not* specified

- Rendering, colors, and layout (presentation only).
- Which model names exist (that is the model library's job).
- Performance characteristics.

---

## 11. Known equivalences and differences

- `generations` with `states=2` is rejected: use `life` instead.
- `life` and `elementary` are **bit-exact** across engines.
- `continuous` models agree to `1e-6` (§5.10).
- `stochastic_*` models agree exactly given the same seed (§7).
- `sequential`/`random` updates agree exactly only when the cell order is the
  same; the contract fixes the order (§4), so they do agree — but they are not
  comparable to `synchronous` results.
