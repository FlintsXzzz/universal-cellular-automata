# Performance

Measurements taken on the build host (Linux x86_64, Python 3.14.4, NumPy 2.5.5)
with `python/.venv/bin/python scripts/bench.py`. Every row is a real run: 3 warm-up
steps, then the stated number of timed steps, `mean` over all of them. Population is
whatever the seeded random fill evolved into, included so the numbers are traceable.

No GPU path exists. Nothing here is estimated or extrapolated.

These numbers are Python/NumPy only. The TypeScript engine has no benchmark
harness in the tree and its `stepSync` is scalar per-cell, so its throughput is
**unmeasured**; do not extrapolate the table below to the web studio.

| case | cells | mean ms/step | p95 ms | steps/s | Mcells/s | population |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| life/120×80 | 9,600 | 0.65 | 0.59 | 1,533 | 14.7 | 753 |
| life/400×300 | 120,000 | 1.81 | 2.63 | 553 | 66.4 | 13,689 |
| life/1000×1000 | 1,000,000 | 25.5 | 31.9 | 39 | 39.2 | 179,186 |
| life/120×80 sequential | 9,600 | 194 | 417 | 5.1 | 0.05 | 3,701 |
| brian/400×300 | 120,000 | 4.11 | 5.46 | 243 | 29.2 | 6,877 |
| forest_fire/400×300 | 120,000 | 392 | 661 | 2.5 | 0.31 | 32,619 |
| rock_paper_scissors/400×300 | 120,000 | 2.12 | 2.73 | 472 | 56.6 | 120,000 |
| cyclic/200×200 | 40,000 | 2.92 | 3.91 | 342 | 13.7 | 40,000 |
| lenia/100×100 | 10,000 | 10.6 | 13.0 | 94 | 0.94 | 1,790 |
| rule110/1×40000 | 40,000 | 0.27 | 0.37 | 3,765 | 151 | 22,586 |

## What the numbers say

**The synchronous path is genuinely vectorised.** Game of Life sits at 39–66
million cell-updates per second, which is normal for NumPy with a padded
accumulation and nowhere near a CPU limit. 1,000,000 cells in 25 ms is 39 steps per
second — comfortably interactive at a quarter-million cells and above.

**Neighbourhood size is the real cost, not cell count.** Lenia uses a radius-13
Moore neighbourhood: 729 offsets. Its 10,000 cells cost 10.6 ms, more than 100,000
Life cells. This is arithmetic, not a defect, but it means continuous models run at
smaller grid sizes.

**`sequential` is ~300× slower than `synchronous`** (194 ms vs 0.65 ms at 120×80).
This is expected and structural: synchronous updates are one vectorised pass, while
sequential updates must visit every cell in row-major order and let each write be
visible to the next. That ordering is part of the semantics contract
(`SEMANTICS.md` §4) and cannot be vectorised without changing results. At 5 steps/s
a 120×80 sequential run is usable but visibly slow; it is opt-in on every model.

**Stochastic rules are slow for a second reason**: they draw several full-grid
random arrays per step (`forest_fire`: 392 ms at 400×300). The draw *order* is
normative — the fixtures depend on it — so this is also not free to change.

## Deliberate non-optimisations

Ordered by expected payoff, none of them implemented at v0.1.0:

1. **Precomputed neighbour index tables** for the sequential/random path. Boundary
   resolution currently happens per cell per neighbour per step even though the
   mapping is static for a given shape + boundary. Expected 3–10× on that path.
2. **Sparse active-set tracking.** Most Life-like grids are >95% dead; stepping only
   cells with a live neighbour would beat a full pass on large sparse grids.
3. **Web Worker offload.** Would not make stepping faster, but would stop long steps
   from blocking paint. Designed, not built (see `ARCHITECTURE.md`).
4. **WebGL rendering.** The web renderer writes one `ImageData` buffer per frame,
   which is already the correct Canvas 2D approach; WebGL would only matter for
   canvases far larger than the 2^24-cell cap allows.

The project rule was to measure before optimising. These are the measurements; the
optimisations above are labelled as not done, and no performance claim elsewhere in
these docs depends on them.

## Web engine (TypeScript)

`web/bench/engine.bench.ts`, run with `cd web && npm run bench` (`vitest bench`).
Indicative numbers from one WSL2 host (Node 24, shared machine; the browser JIT
will differ):

| case | mean ms/step | steps/s |
| --- | ---: | ---: |
| life 120×80 synchronous | 2.49 | 401 |
| life 400×300 synchronous | 36.5 | 27.4 |
| forest_fire 400×300 synchronous | 27.1 | 36.9 |
| lenia 100×100 synchronous | 66.5 | 15.0 |
| life 120×80 sequential | 2.89 | 411 |

Before the allocation diet on the same host: 4.26 / 45.5 / 78.8 / 276 / 8.84 ms.
Runs are noisy (relative margin of error up to 22%), so compare orders of
magnitude, not decimals.

The TS engine is scalar per-cell code over typed arrays; it is not expected to
match the Python/NumPy throughput on large grids. Its hot path now avoids
per-neighbour index arrays, writes flat indices directly, and caches the Lenia
kernel's non-zero pairs.

## Reproducing

```bash
cd /home/hype/projects/universal-cellular-automata
python/.venv/bin/python scripts/bench.py
cd web && npm run bench
```

Timings vary with CPU, thermal state and NumPy build; the ordering of the rows is
stable, absolute values are not.
