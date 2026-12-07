# PRNG State Export/Restore + Seed Provenance — Design

**Date:** 2026-12-04
**Feature:** P1-03 explicit PRNG state export/restore + seed provenance
**Status:** Approved by user ("approve all"); planning only. No implementation before plan review.

## Goal
Allow a `Simulation` to serialize its deterministic PRNG state so a saved run can be resumed exactly, and record seed provenance, without changing any existing semantics.

## Current verified state (do not re-litigate)
- `Simulation.to_dict` / `toDict` serialize only `{model, shape, dtype, generation, data}` (`python/uca_engine/core/simulation.py`, `web/src/simulation/simulation.ts`).
- No `seed`, `rngState`, history, or version in output.
- `step_back` restores grid + generation only; PRNG is **not** rewound (`docs/SEMANTICS.md` §4/§9, ADR-010/014).
- Python `Mulberry32.a` (`python/uca_engine/core/rng.py`, 51 lines) and TS `Mulberry32` private `a` (`web/src/simulation/rng.ts`, 43 lines) expose no state.
- Python `from_dict` uses `seed=0`; TS `fromDict` uses `seed: 0`. `docs/SEMANTICS.md` §7 pins mulberry32; `shared/fixtures/rng_consumption.json` pins draw counts.
- `docs/SEMANTICS.md` §9: serialization = grid snapshot; checkpoint/replay deferred.
- `docs/SEMANTICS.md` §4 (parity clarification): draw consumption independent of traversal for stochastic rules; expression `r()` per cell traversal.

## Contract-first requirements
1. Additive `docs/SEMANTICS.md` §9 `rngState` + `seed`.
2. `rngState` = one unsigned 32-bit integer `a` (`& 0xFFFFFFFF` / `>>>0`); Python `& M32`, TS `|0` for storage + `>>>0` for reads. Initial `a = seed & 0xFFFFFFFF`. Each draw mutates `a += 0x6D2B79F5 mod 2^32`. `next_u32`/`nextU32` output formula unchanged.
3. `seed` provenance = the original constructor seed recorded at construction; it does **not** imply current state; `rngState` is authoritative for continuation.
4. Restore semantics: if `rngState` absent, preserve today's behavior (`seed=0` reseed / fresh `Mulberry32`); if present, restore exactly; never silently reseed; never brand as full checkpoint; `step_back` unchanged.
5. `rngState` optional, additive, no schema change needed. `schemas` `additionalProperties:false` applies to model + neighborhood, **not** serialization payload.
6. No fixture regeneration; existing `shared/fixtures`, `shared/parity` must remain byte-identical.
7. History remains excluded; `step_back` remains grid-only; no replay log. Full checkpoint is a separate later feature.
8. Original constraints hold: no Web Worker, no WebGPU, no sparse, no model-as-code, no new deps, no commits/staging.

## API
Python `python/uca_engine/core/rng.py`:
- `Mulberry32.get_state() -> int`
- `Mulberry32.set_state(state: int) -> None`

TS `web/src/simulation/rng.ts`:
- `getState(): number`
- `setState(state: number): void`

`Simulation`:
- Python `Simulation.to_dict()` adds `"seed": self.seed`, `"rngState": self.rng.get_state()`.
- TS `Simulation.toDict()` adds `seed: this.seed`, `rngState: this.rng.getState()`.
- `from_dict` / `fromDict` accept optional `seed` + `rngState`; restore `rng.set_state(...)` when `rngState` is not `None`/`undefined`.

Keep `history_limit` unchanged; keep `generation`, `data`, `shape`, `dtype`, `model`.

## Acceptance tests (known-answer, both engines)
1. Round-trip after N steps: `a = Simulation(..., seed=k); a.step(N); snap=a.to_dict(); b=from_dict(snap); assert b.step == a.step` for synchronous + one stochastic (`forest_fire`/`epidemic_sir`/`vegetation`) + `expression` `r()`. Python & TS.
2. One-draw-after-restore known-answer: create `Mulberry32(seed)`, advance `m` draws, record `state`, restore fresh instance, next `random()` equals original's next `random()`. Python & TS.
3. `rngState` = 0xFFFFFFFF boundary; seed negative wrapped `& M32`; `set_state` wraps; no throw.
4. Absent `rngState` backward compatibility: old snapshots restore `seed=0` + fresh rng exactly as today.
5. `seed` provenance preserved; not used for continuation.
6. `step_back` after restore still doesn't rewind RNG.
7. `rng_consumption.json`-style: known draw counts preserved.

## Docs
- `docs/SEMANTICS.md` §9 additive `rngState` + `seed` + restore semantics + not full checkpoint + `step_back` not undo + eager `r()`.
- `docs/research/FINAL_ROADMAP.md` mark P1-03 status after green.

## Non-goals
- no history serialization, no versioned full checkpoint, no replay log, no step_back RNG rewind, no contract change beyond additive §9, no fixture changes, no worker/GPU/sparse, no commits.
