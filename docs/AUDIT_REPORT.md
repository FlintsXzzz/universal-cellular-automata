# Engineering & scientific audit

> **Historical snapshot.** This document records the repository as of its writing date. For current status, see `docs/ROADMAP.md` and `README.md`.

Repo: `/home/hype/projects/universal-cellular-automata` (`git init`, **no commits**, nothing tracked).
Scope requested: mathematical correctness, transition rules, neighbourhoods, boundaries,
synchronous updates, JS↔Python consistency, mobile performance, dependencies, security,
UI interactions, test coverage. **No unverified claims.**

This is a **pure client-side cellular-automata library + studio**. There is **no server,
no auth, no database, no payment, no webhook, no background worker, no AI/agent surface,
no deployment config, no CI**, and **no network I/O**. Most production-readiness risks in
a web-app checklist are therefore **not applicable** — that is stated per row, not papered over.

---

## Verdict

**Engineering & scientific correctness: strong.** The mathematical core is unusually well
evidenced (normative contract + 3 independent implementations + 38 shared fixtures +
PRNG draw-consumption pinning + 293 total tests + real-Chrome verification).

**Release/operations readiness: launchable-with-caveats.** No blockers in the code, but:
no CI, no version control history, no deployed artifact, no automated accessibility check.

**Score: 82 / 100 — launchable with caveats.**
Cap analysis (`production-audit`): **not** capped at 69 (no missing auth on sensitive data;
no payment/webhook; no unsafe migration; no exposed secret; rollback trivial — nothing
persisted). **Not** capped at 84 by "CI not green" (there is no CI; the gate
`scripts/verify.sh` is green) — but **no CI + no commits + no E2E-on-a-device** keeps it
below "Strong". Blockers list is empty; caveats listed below.

---

## What was reproduced & repaired in this pass

In prior passes these real defects were found and fixed (reproduced first, regression test
added, full suite re-run). This audit re-verified each and re-ran everything.

| Bug | Reproduced how | Fix | Regression test |
| --- | --- | --- | --- |
| reference oracle `resolve()` returned `None` for `dead` boundary → all-zero fixtures | generated fixture, saw all zeros | `return p if 0<=p<n else None` | `tests/test_fixtures.py` (32→…→201) |
| reference oracle 2D shape built `[len(grid[0])]` → `IndexError` | ran generator on 2D | `[len(grid), len(grid[0])]` | fixture replay |
| `Simulation.__init__` consumed PRNG draws before gen-1 → stochastic off by one draw | `forest_fire` gen-1 diff @flat 390 | `initialize=False` kwarg; gen-0 = seeded state | `tests/test_rng_consumption.py`, fixture conformance |
| `shared/patterns/beacon.json` was **not a beacon** (two 2×2 blocks; 8-cell still life) | loaded + stepped 1 gen, population stayed 8 | correct 6-cell beacon `[[0,0],[1,0],[0,1],[3,2],[2,3],[3,3]]` | `web/tests/pattern-placement`, `tests/test_patterns.py` beacon 6→8→6 |
| unknown `rule.type` accepted at validation, failed late | built model, called step | `unknown_rule_type`; `KNOWN_RULE_TYPES == set(REGISTRY)` | `tests/test_validation.py`, `web/tests/spec.test.ts` |
| expression `/` **uninitialised memory** (`np.divide` no `out=`; NumPy warning; garbage) | `x/0`, `0/0`, `n/0` | `out=np.zeros(...)`; `x/0 → 0` | `tests/test_expression.py`, `web/tests/expression.test.ts` |
| **3D coordinate collapse** `y` & `z` → axis 0, both engines, both update paths | 3D expr, check `[d,h,w]`, `y==middle`,`z==first` | correct `x`=last,`y`=middle,`z`=first; `zeros` arrays not scalar | `tests/test_expression.py`, `web/tests/expression.test.ts` (sync+sequential+triple+2D+1D) |
| 1D constant coord returned **scalar** → grid collapses to 0-d | `if(y==0,1,0)` on `(6,)` | broadcast `np.zeros` array | `tests/test_expression.py::test_expression_coordinates_1d` |
| `uca_engine.models` `KeyError: 'HighLife'` on import | `import uca_engine.models` | `_NAME_OVERRIDES`, `_class_name`, `del _cls,_m` | `tests/test_models_module.py` (44) |
| `Simulation(GameOfLife())` advertised, rejected `bad_model` | construct from model ref | duck-typed `to_dict()` in `validate_model` (no import cycle) | `tests/test_models_module.py` |
| **cross-engine `random_states` PRNG divergence**: TS consumed extra grid draw at `density==1`, Python didn't | compared draw counts; gen-0 equal, gen-1 would diverge | skip mask pass entirely at `density==1` (both engines) | `shared/fixtures/rng_consumption.json` + py/ts `rng-consumption` suites |
| `asynchronous_random_subset` documented but unimplemented | `SEMANTICS` listed it; no code | mark **reserved, not implemented**; reject `unknown_update`; schema enum closed | `tests/test_validation`, `web/tests/spec` |
| `stochastic_fire.wind` advertised, never read | grep; set it, no effect | declared **unimplemented** in `SEMANTICS §5.8` | n/a (doc correctness) |
| **Lenia overclaim**: named "Orbium", used Gaussian ring not Chan bump fn | read kernel; checked vs Chan | renamed `Lenia (Gaussian-kernel variant)`, honest description; no math change | `library-sync`, `test_all_models_have_a_fixture` |
| validation error codes doc/code mismatch (`unknown_boundary` vs `bad_model`, `unknown_rule_type` vs `bad_rule`,…) | induced each violation; compared `ARCHITECTURE` | unified `unknown_boundary`/`unknown_update`/`unknown_rule_type`, both engines | strengthened py + ts asserts |
| my own M6 test used `s.cellCount` (not on `Statistics`) | `tsc --noEmit` | `sim.grid.cellCount` | `web/tests/studio.test.ts` |
| my own Vitest `expect(msg,msg)` 2-arg form rejected | `tsc` | `expect(value,msg).matcher()` | `web/tests/pattern-placement.test.ts` |
| `favicon.ico` 404 | real Chrome console | `web/public/favicon.svg` + link | n/a (verified console clean in Chrome) |

**Re-verified unchanged this pass:** `life` B/S; `generations` decay + dying exclusion;
`elementary` index `(l<<2)|(c<<1)|r`, bit `(code>>i)&1`, code 0–255; `totalistic`
table size `offsets*(states-1)+1`, optional `include_center`; `cyclic`; `majority`
tie-holds + smallest-wins; `immigration`; `excitable`; `stochastic_fire` draw order
(r1 lightning,r2 growth,full-grid); `epidemic` p=`1-(1-β)^k`, r1/r2; `vegetation`
r1/r2/r3; `continuous` Lenia ring kernel + growth + clip + `1e-6`; `expression`
grammar/ops/precedence/`if/min/max/floor/abs`/`r()`; Moore/von-Neumann/custom sorted
lexicographic offsets; zero-offset rejected; periodic floored-modulo (not JS `%`);
`dead`; `reflective` `-p-1`/`2n-p-1` repeated; `clamp`; `synchronous` double-buffer;
`sequential` row-major immediate; `random` descending Fisher-Yates 1 draw/iter;
mulberry32 exact 32-bit; seed 0; init types incl `random_states`, noise scaling,
`centered`, `pattern`, `from_array` len check; `population`;`stateCounts`;`density`;
entropy;`durationMs`; serialization `{shape,dtype,data}` float32 6-dp; `maxCells 2^24`,
`maxStates 65536`, `maxOffsets 4096` hard errors; row-major; int32/float32; 1D/2D/3D.

---

## Per-dimension findings

### Mathematical correctness — **STRONG**
- One written normative contract `docs/SEMANTICS.md` v1.0; both engines implement *to it*.
- **Three independent implementations**: NumPy engine, typed-array TS engine, and a naive
  pure-Python **oracle** (`scripts/reference_impl.py`, no shared code, per-cell loops).
- `shared/fixtures/`: **38 cases**, generated *from the oracle*, replayed identically by
  **all three**; int32 exact, float32 `<=1e-6`. All 20 models; boundary variants
  (periodic/reflective/clamp); update variants (sequential/random); 8 init cases.
- **PRNG draw consumption pinned** (`rng_consumption.json`, 7 cases) — not just sequence.
- `scripts/bench.py` measures real perf (below). No estimated numbers in docs.
- **Non-equivalences documented**, not hidden: float32 `1e-6`; `sequential`/`random`
  ≠ `synchronous` and not compared to literature; PRNG draw-order contract.
- Honest variant labelling: Lenia-Gaussian ≠ Chan-Orbium; Forest Fire ≠ calibrated;
  SIR ≠ forecast; RPS/vegetation = documented simplified members, said so.
- **Residual risk:** float32 summation order differs NumPy↔JS; bounded by `1e-6`
  fixture tolerance; continuous models only. No claim of bit-parity there.

### Neighbourhood calculation — **STRONG**
- Offsets expanded once, sorted lexicographic; `moore`=Chebyshev≤r; `von_neumann`=
  Manhattan≤r; `custom` verbatim minus zero; **zero offset rejected**; padded strided
  accumulation in Python; explicit resolve in TS; order affects sequential/random and is
  fixed. `maxOffsets 4096`. Tested.

### Boundary conditions — **STRONG**
- periodic `((p%n)+n)%n` (not JS `%`); `dead`→background; `reflective`→`-p-1`/`2n-p-1`
  repeated; `clamp`. Table in `ARCHITECTURE`. Both engines + oracle. Boundary-variant
  fixtures. 1D/2D/3D.

### Transition rules / synchronous updates — **STRONG**
- 13 types; pure `next(state, ordered_neighbors, ctx)`. `synchronous` true double-buffer
  (read prev, write new). `sequential` immediate visibility row-major. `random` seeded
  Fisher-Yates immediate. Stochastic draw order normative. `initialize=False` =
  gen-0-is-seeded-state. (`asynchronous_random_subset` reserved, not implemented.)
- `Statistics` identity `population==sum(stateCounts[1:])`, `density==pop/cellCount`,
  `stateCounts` sums to `cellCount`, verified by test + in studio.

### JS ↔ Python consistency — **STRONG**
- Identical PRNG arithmetic; identical offsets/boundary/rule logic; identical
  init; **38 + 7 cross-language fixtures green on both**; library **byte-identical**
  (`library-sync.test.ts`, web copies vs `shared/`, `additionalProperties:false`);
  `scripts/verify.sh` regenerates fixtures **byte-identical**.
- Web engine copies `shared/models|patterns`; **must re-sync + `npx tsc` + tests after
  editing shared JSON** (documented; `library-sync` + `tsc` enforce).

### Mobile performance — **STRONG (verified statically + real-Chrome at mobile width; NOT on a physical tablet)**
- Mobile-first 360×640 / 1024×600 / desktop CSS; landscape rail vs portrait stack;
  **≥44px** touch; pinch/drag; `prefers-reduced-motion`; touch targets;
  `devicePixelRatio`; `ImageData` single `putImageData`.
- **No GPU**; single-threaded; rAF capped to model speed; dense `2^24` cap.
- **Measured** (x86_64 Linux, Python 3.14.4, NumPy 2.5.5; `scripts/bench.py`):
  synchronous Life **~39–66 Mcells/s** (120×80→1000²); `sequential` **~300× slower**
  (Python loop; structurally not vectorisable without breaking immediate-visibility
  semantics); `forest_fire` ~2.5 steps/s@120k; Lenia 729-offset ~94 steps/s@10k;
  rule110 ~151 Mcells/s. JS in-browser `ms/step ~7–9`, `cells/s ~109–138` on Life.
- Real-Chrome verified at **390×844 + 1024×600**. **Not** verified on a physical
  ARM64 Android Galaxy Tab A9+ (host is x86_64 Linux; prompt's ARM64-Android target
  differs from reality — see `docs/TECH_STACK.md`). Performance numbers are this host;
  tablet perf is **unmeasured**. Post-1.0 perf work documented but **not implemented**.

### Dependencies — **STRONG**
- Web: `react@18.3.1`, `react-dom@18.3.1`, `vite@5.4.21`, `typescript@5.6.3`,
  `vitest@2.1.9`. **No runtime CA deps.** `cd web && npm audit` → **0 vulnerabilities**.
  `TECH_STACK` React version corrected to match installed. (NOTE: `README` says React 18.3.1
  and `TECH_STACK` now matches; an earlier claim of React 19 was wrong and fixed.)
- Python: `numpy`, `matplotlib`, `pytest`. **No SciPy/Numba/Cython** (deliberate,
  documented). PEP 621; `.venv`. `pip install -e '.[viz]'`. **Not re-scanned offline;
  no external scanner run; nothing uploaded.**

### Security — **STRONG (not a formal compliance audit)**
- **No server / no auth / no data store / no secrets / no payments / no webhooks /
  no background jobs / no AI-agent surface / no CSRF/CORS surface / no rate limiting
  needed / no uploads to a server**. Caps for auth/payment/migration/secrets **n/a**.
- **No network I/O** in the simulation core or studio; no `fetch`/`WebSocket`;
  production bundle contains no keys; secrets scan clean (only `token` in expression
  tokenizer). Instructions/data **not** exposed; prompt-injection/tool-abuse **n/a**.
- **Malformed input must not crash**: strict schema, cross-field, range, closed enums,
  `additionalProperties:false`, length/state checks; structured `{code,message,path}`,
  exit 1/2; **import errors readable, never unhandled** (`ImportExport`); expression
  sandbox **no eval/exec**, no side effects, `x/0→0`, unknown→error; `spec.py` error
  paths verified. CLI `error[<code>]:`.
- **Gaps (honest):** no automated fuzz/property test; no `npm` lockfile audit in CI;
  no CI at all; no SBOM; expression parser is hand-written (reviewed, tested, but not
  formally proven).

### UI interactions — **STRONG (engine) + real-Chrome verified; residuals listed**
- Real Chrome (headless-shell v1255): render @1024×600 + **390×844**; title; **favicon**;
  **canvas renders + clickable**; **Step 0→1→2 (pop 2898→3296→2829)**; **Back restores**;
  Reset; Play; speed; `ms/step`,`cells/s`; model list real + honest descriptions;
  **0 console errors**; screenshots `docs/screenshots/studio-{1024x600,390x844}.png`.
- `web/tests/studio.test.ts` (M6, no DOM): placePattern blinker; Step; **canStepBack/
  stepBack**; reset; **toDict/fromDict**; rule-editor effect; statistics identity.
- viewport/palette/pattern unit tests; rAF no-leak; keyboard ignores inputs;
  `prefers-reduced-motion`.
- **NOT verified:** canvas **screen-reader/keyboard semantics** (canvas not in a11y
  tree); **in-browser experiment sweep after latest rework** (engine-level tested;
  earlier browser sweep before final UI); **physical-device perf**; **one combined
  browser run of every control**; no automated `axe`. Stated, not claimed.

### Test coverage — **STRONG**
- **Python 201** + **Web 93 (11 files)** = **294**, plus 3-way fixture conformance.
- Coverage: every rule; exhaustive elementary 8-triple; boundary all-4; update modes;
  **3D coordinate regression (sync+sequential+1D/2D/3D)**; expression equiv-Life;
  draw-consumption; init parity; pattern behaviour (periods, translation, gun,
  metadata); validation codes+paths; `KNOWN_RULE_TYPES==REGISTRY`; serialization;
  CLI; viz; experiments; analysis; models-module; library-sync; M6 scenario.
- `scripts/verify.sh` (non-fast): **passed 7 / failed 0 — all gates green**, incl.
  **byte-identical fixture regeneration**. `npx tsc`,`vitest`,`vite build`,`pytest`.
- **Gaps:** no coverage % measured; no property-based/fuzz; no `@testing-library`
  (DOM component test) — engine-level chosen deliberately; no CI; no E2E-on-device.

---

## Blockers
**None.** No correctness, security, or data-integrity blocker found.

## High-value fixes (next, not blocking)
1. **Add CI** running `scripts/verify.sh` + `npm audit`. Highest leverage; none today.
2. **Make a git commit / release tag** — repo has **no commits**; rollback/“what shipped”
   is currently impossible. Nothing here blocks code, but release hygiene is absent.
3. **Add `@testing-library` + 1 DOM smoke test** for `TransportBar`/`RuleEditor`, and a
   **fresh combined real-browser sweep** incl. the in-browser experiment panel.
4. **`@playwright/test`-based E2E + `axe`** on the mobile-first studio; verify on the
   **physical ARM64 tablet** (unmeasured). Re-measure perf there.
5. **Add a property/fuzz test** for boundary + offset invariants and malformed-input
   fuzz on `validateModel`. Emit an **SBOM**; re-audit deps periodically.
6. Implement **post-1.0 backlog** only if needed (all explicitly *not* implemented):
   `asynchronous_random_subset`, Web Worker offload, sparse grids, WebGL, 3D slicing.

## Evidence checked
`docs/SEMANTICS.md`,`ARCHITECTURE`,`PROJECT_SPEC`,`ROADMAP`,`TECH_STACK`,`PERFORMANCE`,
`DELIVERY_REPORT`,`guides/`; `python/uca_engine/**`; `scripts/{reference_impl,gen_fixtures,
gen_rng_fixtures,bench,verify}.*`; `shared/{schemas,models,patterns,fixtures}/**`;
`web/src/{simulation,rendering,hooks,components,utils}/**`; `web/tests/**`;
`python/tests/**`; `web/package.json`,`python/pyproject.toml`,`tsconfig`,`vite.config`;
`git status/log`; **secrets grep**; **`npm audit`**; **`scripts/verify.sh` (full run)**;
**`pytest`**,**`vitest`**,**`tsc`**,**`vite build`** outputs; **real-Chrome (Playwright)
console + screenshots @1024×600 & 390×844**; `scripts/bench.py` measurements.

## Evidence missing (would raise confidence)
Physical ARM64 Android test + on-device perf; **CI green on a real runner**; a git
commit/release; test-coverage metric; formal property/fuzz run; automated a11y;
**a fresh combined browser run incl. in-browser experiment**; an external secret/
dependency scanner (none run — no network/source sharing); production E2E (none —
nothing deployed). Nothing here contradicts current claims; these are gaps, not defects.

## Not applicable (stated, not skipped silently)
No server/auth/authorization, DB/migrations, payments/webhooks, secrets, background
jobs, CSRF/CORS, rate-limiting, upload-to-server, AI/agent boundary, deploy/rollback
pipeline, observability/health-check (no service), **formal compliance/legal/security
certification**, **GPU**. Cap rules requiring these do not trigger.

## Next action
**Add CI** (`name: verify`; run `bash scripts/verify.sh` + `npm audit --prefix web`)
**and make the first git commit** — that closes the only launch-hygiene gaps. Code-level
blockers: **none**.
