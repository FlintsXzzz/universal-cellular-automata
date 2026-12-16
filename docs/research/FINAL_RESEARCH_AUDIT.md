# Final research audit — UCA dossier

> **Historical snapshot.** This document records the repository as of its writing date. For current status, see `docs/ROADMAP.md` and `README.md`.

**Audit date:** 2026-12-03  
**Scope:** independent revalidation and correction of the UCA research dossier in `docs/research/`, including the four audit documents created on 2026-12-01.  
**Mode:** read-only research correction. No application source, test, fixture, package, or license file was modified. No package was installed and no candidate code was copied. No Git commit, stage, reset, clean, or branch switch was performed.  
**Authoritative companions:** `CORRECTION_LOG.md`, `ADR_DECISION_REGISTER.md`, `RESEARCH_CONSOLIDATION.md`, `FINAL_ROADMAP.md`.

## 1. Scope and questions

The audit answered five questions:

1. Which prior audit findings are factually correct?
2. Which original research statements required correction, qualification, or removal?
3. Which sources support each material claim?
4. Which proposed architecture decisions should be recommended, rejected, deferred, or investigated?
5. Is the resulting dossier reliable enough to guide future UCA development?

In scope: all files in `docs/research/`; UCA source relevant to semantics, PRNG, schema, history, serialization, and rendering; canonical repositories, licenses, source trees, and release metadata for the shortlisted external projects. Out of scope: implementation, performance re-measurement, legal advice, and external code reuse.

## 2. Methodology

1. **Baseline inspection.** Verified `pwd`, `uname -m` (`x86_64`), Git branch/status, the complete `docs/research/` inventory, README/CHANGELOG, and the relevant UCA source.
2. **Independent revalidation.** Rechecked each prior finding against primary evidence rather than trusting the prior audit. Findings were classified as confirmed, confirmed with qualification, partially confirmed, unconfirmed, incorrect, superseded, or unable to verify.
3. **Primary-source hierarchy.** Repository source and license files first; official docs/releases second; papers and registries third; search results only for discovery.
4. **Source inspection.** Read UCA `simulation.py`, `spec.py`, `rules/`, `expression.py`, `rng.py`, the TS simulation/rule/expression modules, the shared schema, and the verification scripts.
5. **External checks.** Used GitHub API/tree/raw files, SourceForge RSS, and repository READMEs. Recorded access date 2026-12-03 for mutable facts.
6. **Correction, not rewriting.** Original research and audit documents were preserved; corrections were applied as targeted edits with dated notes, and superseded conclusions were logged in `CORRECTION_LOG.md`.
7. **No false test claims.** The full `scripts/verify.sh` gate was **not re-run** because no application source changed. The last recorded result (2026-12-01: 201 Python tests, 93 web tests, 11 web files, byte-identical fixtures, 7 gates green) is reported as historical evidence, not as a fresh run.

## 3. Corrections completed

| Class | Count | Examples |
|---|---:|---|
| Factual corrections | 17 | FlowLenia license; GPU-CA canonical URL; casim stack; HexLife canonical; `dtype`; `background`; expression `n/t/g/r()`; PRNG reset; history cap; schema strictness; CAX/CellPyLib/DynamicGrids paths; non-finite JSON; MIT snapshot |
| Qualifications | 8 | Parity scope; snapshot vs checkpoint; scoring; CAX 8× claim; NetLogo; security wording; Golly release; `SOURCE_INSPECTED` |
| Retained with evidence | 5 | Golly SourceForge; paper≠license; CAX≠CellPyLib; 3D limitations; license-as-gate |
| Deferred decisions | 3 | UCA license; worker; WebGPU/WebGL |
| Application code changes | 0 | No correctness bug required a source change |

Detailed entries, original claims, independent verification, and evidence references are in `CORRECTION_LOG.md` (C-001 through C-029).

### Key corrected facts

- **FlowLenia:** canonical `erwanplantec/FlowLenia`; **no license found**; `maxencefaldor/FlowLenia` is 404; do not copy.
- **GPU-Cellular-Automata:** canonical `dcagigas/GPU-Cellular-Automata`; GPL-3.0; CUDA; paper DOI `10.1016/j.simpat.2022.102519`; the `bryanoliveira` and `kyriakosskordilis` URLs are 404.
- **casim:** C++/Qt/OpenGL/Lua 3D simulator, not a minimal Rust engine; MIT root, `third_party/` unreviewed.
- **HexLife:** both candidate repositories are 404; no canonical source.
- **UCA model:** `dtype` (not `cellType`); top-level `background` (not `boundary.background`); `boundary` is a string.
- **Expression:** `n` = count of neighbours equal to 1; `t` = neighbour sum; `g` = generation; `r()` = PRNG function; `pi`/`e` are constants.
- **PRNG:** `reset`, `clear`, `randomize`, and `step_back` do not reseed or restore the PRNG; `randomize` consumes draws.
- **History:** `history_limit` defaults to 64 and is configurable; no source hard cap.
- **Schema:** `additionalProperties:false` only at top level and in `neighborhood`; runtime is not full JSON Schema.
- **Serialization:** `to_dict` is a model/grid/generation/stats snapshot, not a full checkpoint.

## 4. Unresolved findings

These are not contradictions; they are limits that remain after the correction pass.

| ID | Unresolved issue | Severity | Why it remains | Next evidence needed |
|---|---|---|---|---|
| U-01 | UCA has no license | **Major** | Owner decision; research must not choose | Explicit maintainer decision and legal review |
| U-02 | Cross-engine parity is not proven for every rule × boundary × update × dimension | **Major** for parity claims | Current fixtures cover synchronous broadly; sequential/random and continuous boundaries are incomplete | Generated parity matrix and per-combination fixtures |
| U-03 | Scoring methodology and rank are inconsistent | **Major** for adoption decisions | Original totals conflict with breakdowns; no tie policy | Revised methodology and recomputation |
| U-04 | Continuous boundary parity is not guaranteed | Medium | Python pads; TS skips OOB | Pinned contract + tests |
| U-05 | 3D centering/pattern behavior is asymmetric | Medium | Partial implementations | 3D placement spec + fixtures |
| U-06 | No full checkpoint/replay format | Medium | Snapshot-only API | ADR-014 design + round-trip tests |
| U-07 | Worker benefit is unmeasured | Low | Not implemented | Main-thread profiling |
| U-08 | WebGPU benefit/parity is unmeasured | Low | Not implemented | Per-rule prototype + CPU equality |
| U-09 | External performance claims are not reproduced | Medium | No independent benchmark run | Reproducible benchmark protocol |
| U-10 | UCA version metadata is inconsistent | Low | Four labels | Release-label cleanup |
| U-11 | No committed Git baseline | Medium | Repository has no commits | Maintainer commit or explicit baseline decision |

## 5. Evidence quality

| Evidence class | Quality | Notes |
|---|---|---|
| UCA source facts | **High** | Direct reads of `simulation.py`, `spec.py`, `rules/`, `expression.py`, `rng.py`, TS counterparts, and shared schema. |
| UCA test result | **Medium-high, historical** | Recorded 2026-12-01 result; not re-run in this pass. The audit does not claim a fresh green gate. |
| External canonical URLs | **High** | GitHub API/tree checks on 2026-12-03; 404s confirmed. |
| External licenses | **Medium-high** | Raw license files and API fields checked; mutable and not legal review. |
| External maintenance dates | **Medium** | `pushed_at`/release dates are mutable; recorded with access date. |
| External performance | **Low** | No external benchmark was reproduced; most claims are `PROJECT_REPORTED`. |
| Scoring | **Low** | Arithmetic conflicts; retained only as `ORIGINAL_CLAIM`. |
| Papers | **Medium** | Citations checked for identity, not independently reviewed for scientific claims. |

Evidence labels used: `VERIFIED`, `PROVEN-LOCAL`, `PROVEN-EXTERNAL`, `PROJECT_REPORTED`, `UNVERIFIED`, `EXPERIMENTAL`, `UNNECESSARY`, `UNKNOWN`, `NOT_VERIFIED`, `NOT_FOUND`, `NO_LICENSE_FOUND`.

## 6. Contradiction audit

| Contradiction | Original state | Resolution |
|---|---|---|
| FlowLenia URL and license | `maxencefaldor` + MIT vs `erwanplantec` + MIT | Canonical `erwanplantec`; no license found; MIT removed |
| GPU-CA URL | `bryanoliveira` vs `kyriakosskordilis` vs `dcagigas` | Canonical `dcagigas`; GPL-3.0; other URLs 404 |
| casim stack | “Minimal Rust” vs C++/Qt/OpenGL/Lua | C++/Qt/OpenGL/Lua 3D; score stale |
| HexLife | Two repository names presented as real | Both 404; no canonical |
| UCA background | `boundary.background` vs top-level `background` | Top-level `background`; `boundary` is a string |
| UCA cell type | `cellType` vs `dtype` | `dtype` |
| PRNG reset | “`randomize` resets” vs source | `randomize` consumes draws, does not reset |
| Expression | `n` live count/sum; `t` generation; `r` variable | `n` count==1; `t` neighbour sum; `g` generation; `r()` function |
| History | “64-frame cap” vs configurable limit | Default 64; configurable; no hard cap |
| Schema | “Strict additionalProperties” vs partial | Top level + `neighborhood` only; no full JSON Schema |
| Serialization | “Checkpoint” vs snapshot | Snapshot only; full checkpoint separate |
| Scores | Table totals vs breakdowns vs rank | Retained as `ORIGINAL_CLAIM`; no recomputation |
| UCA license | “Add Apache/MIT” vs no decision | Deferred to maintainer; no license chosen |
| Version | 1.0.0 / v0.1.0 / v1.0 / 0.0.0 | Documented mismatch; no functional claim |

All contradictions now have one authoritative statement in `RESEARCH_CONSOLIDATION.md` and one traceable entry in `CORRECTION_LOG.md`.

## 7. License audit

### UCA

- No `LICENSE`, `LICENSE.txt`, `COPYING`, or `NOTICE` at the repository root.
- `python/pyproject.toml`: `uca-engine` 1.0.0, no `license` field.
- `web/package.json`: `universal-cellular-automata-web` 0.0.0, `private: true`, no `license` field.
- **Status: Unknown / no license found.** Public visibility is not a reuse grant.
- **No license file was added or modified. No license was selected.**

### External projects relevant to reuse

| Project | License | Reuse posture |
|---|---|---|
| FlowLenia | `NO_LICENSE_FOUND` | Do not copy; research reading only |
| GPU-Cellular-Automata | GPL-3.0 | Copyleft review required |
| Golly | GPL-2.0-or-later | Copyleft review required |
| Golly Ready | GPL-3.0-only | Copyleft review required |
| FLAME GPU 2 | AGPL-3.0-only + commercial | Strong copyleft; avoid casual reuse |
| NetLogo | GPL-2.0 | Copyleft; agent platform |
| casim | MIT root; `third_party/` unreviewed | Root license does not cover bundled code |
| CAX, CellPyLib, DynamicGrids, Lenia, js-revca, TesseraGrid, Vivarium, gpu-io, GOLDE, Sandspiel, GPU.js, bryanoliveira/cellular-automata | Permissive (MIT/Apache-2.0/BSD) | Attribution/notice obligations; still requires review |
| HexLife | `NOT_FOUND` | Do not cite or copy |

### Neutral options for the maintainer

| License | Trade-off |
|---|---|
| MIT | Simple and permissive; minimal patent language. |
| Apache-2.0 | Permissive with explicit patent grant and notice requirements. |
| BSD-3-Clause | Permissive with attribution and no-endorsement clause. |
| MPL-2.0 | File-level copyleft; compatible with larger proprietary works under conditions. |
| GPL-3.0 | Strong copyleft; derivative distribution must comply. |

This is technical due diligence, not legal advice. ADR-016 remains deferred.

## 8. ADR review

All 17 proposals were reviewed. **No ADR is accepted.** “Recommend accept” is an engineering recommendation requiring maintainer approval.

| ADR | Title | Disposition |
|---|---|---|
| ADR-001 | Contract-first, model-as-data | Recommend accept |
| ADR-002 | Synchronous CPU semantics normative | Recommend accept |
| ADR-003 | Python/TS/naive-reference lockstep | Recommend accept |
| ADR-004 | Exact Mulberry32 + explicit PRNG state | Recommend accept |
| ADR-005 | Sequential/random distinct semantics | Recommend accept |
| ADR-006 | CPU reference + runtime-safe fallback | Recommend accept |
| ADR-007 | Optional one-module worker + transferables | Defer |
| ADR-008 | Dense bounded default; sparse separate | Recommend accept |
| ADR-009 | Staged output vs work-array immediate writes | Recommend accept |
| ADR-010 | Snapshot history + step_back; no silent PRNG rewind | Recommend accept |
| ADR-011 | Simulation separate from rendering; Canvas2D baseline | Recommend accept |
| ADR-012 | Optional WebGPU/WebGL for eligible synchronous rules | Defer |
| ADR-013 | 3D semantics separate from 2D slice rendering | Recommend accept |
| ADR-014 | Versioned, distinct serialization formats | Recommend accept |
| ADR-015 | No unsandboxed arbitrary-code plugins | Recommend accept |
| ADR-016 | UCA license decision deferred | Deferred — maintainer decision required |
| ADR-017 | Optimize only after profiling and output equality | Recommend accept |

Full reasoning, alternatives, trade-offs, evidence, determinism/parity, performance, compatibility, testing, risks, and reasons are in `ADR_DECISION_REGISTER.md`.

## 9. Final confidence assessment

| Area | Confidence | Basis |
|---|---|---|
| UCA source facts | **High** | Direct source inspection |
| UCA semantic contract | **High** | `docs/SEMANTICS.md` + both engines + fixtures |
| Canonical external URLs | **High** | Dated GitHub/SourceForge checks |
| External licenses | **Medium-high** | Raw files checked; not legal review |
| External maintenance | **Medium** | Mutable metadata; dated |
| External performance | **Low** | Not reproduced |
| Scoring | **Low** | Arithmetic conflicts |
| Parity completeness | **Medium** | Strong synchronous evidence; gaps elsewhere |
| Licensing decision | **None** | Maintainer decision outstanding |
| Roadmap priorities | **Medium-high** | Evidence-based, but no schedule or cost estimate |

The dossier is now **internally consistent** on the corrected facts and **honest about its limits**. The remaining uncertainty is concentrated in external performance, scoring, licensing, and untested parity combinations.

## 10. Release-readiness verdict

**Verdict for the research dossier: `VALIDATED WITH UNRESOLVED MAJOR ISSUES`.**

The research content is reliable enough to guide engineering direction: the UCA baseline is verified, the external landscape is corrected, the ADRs are evaluated, and the roadmap is evidence-based. It is **not** release-ready as an adoption or distribution package because:

1. UCA has no license, so external reuse and distribution rights are undefined.
2. Cross-engine parity is not proven for every rule × boundary × update × dimension combination.
3. The original project scores are internally inconsistent and cannot support adoption ranking.
4. External performance claims are unreproduced.
5. No Git baseline exists.

**What is safe to do next:** maintain the current synchronous dense engine, preserve the fixture gate, correct documentation and version labels, and obtain a maintainer licensing decision.

**What is not supported by the evidence:** claiming full parity, full 3D support, worker offload, GPU acceleration, full checkpointing, validated external benchmarks, or a chosen license.
