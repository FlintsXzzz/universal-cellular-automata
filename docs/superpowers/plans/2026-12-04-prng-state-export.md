# PRNG State Export/Restore + Seed Provenance Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Additive PRNG state export/restore + seed provenance for Python + TS `Simulation`, contract-first, no behavior change when field absent, no fixture regen.

**Architecture:** One-word state (`a`, u32) with `get_state`/`set_state` / `getState`/`setState`; `Simulation.to_dict`/`toDict` add `seed` + `rngState`; `from_dict`/`fromDict` restore when present. `docs/SEMANTICS.md` §9 updated. Shared fixtures untouched.

**Tech Stack:** Python 3.14 + NumPy, TypeScript strict, Vitest, pytest, `scripts/verify.sh`. No new deps.

**Spec:** `docs/superpowers/specs/2026-12-04-prng-state-export-design.md`

## Global Constraints
- Contract first; preserve current behavior when `rngState` absent; no silent reseed.
- `rngState` u32 `a`; Python `& 0xFFFFFFFF`, TS `>>>0`, initial `a = seed & 0xFFFFFFFF`; `next_u32`/`nextU32` output unchanged; no change to RNG draw order.
- Not full checkpoint; history excluded; `step_back` not RNG rewind; no replay log; no `step_back` RNG rewind.
- No Web Worker, WebGPU, sparse, model-as-code, new deps, fixture regen, hand-editing `shared/fixtures`, commits/staging.
- `schemas` `additionalProperties:false` only model+neighborhood; not serialization.
- Model-as-data; shared model copies unchanged.
- `scripts/verify.sh` full gate once at end.
- No `git reset`/`clean`/delete/stage/commit/branch switch.

## Review Focus
- Old snapshot without `rngState` must restore exactly today's `seed=0` + fresh rng.
- Stochastic restore must not double-draw or skip draw; `expression` `r()` + `sequential`/`random` traversal order must match.
- `step_back` after restore must not rewind PRNG; history still grid-only.
- u32 boundary `0xFFFFFFFF`, negative seed wrap, `set_state` wrap.
- `seed` provenance must not be conflated with `rngState`.
- `to_dict`/`toDict` additive keys must not break existing consumers/tests.

---

### Task 1: RNG state get/set
**Files:** `python/uca_engine/core/rng.py`, `web/src/simulation/rng.ts`, `python/tests/test_rng.py`, `web/tests/rng.test.ts`
**Interfaces:** `Mulberry32.get_state()->int`, `set_state(int)->None`; `getState():number`, `setState(number):void`.
- [ ] Write failing known-answer test (seed→advance→snapshot→restore→same next `random`, including `0xFFFFFFFF`).
- [ ] Run targeted; confirm fail.
- [ ] Implement minimal; wrap u32; no output-formula change.
- [ ] Run `cd python && .venv/bin/python -m pytest -q tests/test_rng.py` and `cd web && npx vitest run tests/rng.test.ts`.
- [ ] No commit (repo safety).

### Task 2: Simulation serialization additive keys
**Files:** `python/uca_engine/core/simulation.py`, `web/src/simulation/simulation.ts`, `python/tests/`, `web/tests/`.
**Interfaces:** `to_dict`/`toDict` add `seed`,`rngState`; `from_dict`/`fromDict` optional `seed`,`rngState`.
- [ ] Add tests: `to_dict` includes `seed`,`rngState`; round-trip; absent field backward-compatible; not history.
- [ ] Implement; preserve existing `model,shape,dtype,generation,data`.
- [ ] `seed` stored at construction; not used for continuation.
- [ ] Targeted tests both engines.

### Task 3: Contract §9
**Files:** `docs/SEMANTICS.md`, `docs/research/FINAL_ROADMAP.md`.
- [ ] Add §9 `rngState`+`seed`+restore+not-checkpoint+step_back-not-undo+eager `r()`.
- [ ] Mark P1-03 status only after verify green. No schema change.

### Task 4: Full verification
- [ ] `cd web && npm run typecheck`.
- [ ] `scripts/verify.sh` once → expect existing counts preserved + new tests; `all gates green`.
- [ ] `git status`; no staging/commits.

## Self-Review
- Spec coverage: RNG, serialization, restore, backward-compat, contract, tests, docs, no regen. 
- Type consistency: `get_state/set_state`, `getState/setState`, `rngState`, `seed`. 
- No worker/sparse/GPU. No commits. 

**Plan complete and saved to `docs/superpowers/plans/2026-12-04-prng-state-export.md`. Please review.**

**No execution method supplied.** Recommend **Subagent-driven** for independent review across Python/TS boundaries. Choose **Subagent-driven** or **Native**. Nothing implemented before review.

Note: original repo safety overrides skill commit steps — **no commits/staging**.
