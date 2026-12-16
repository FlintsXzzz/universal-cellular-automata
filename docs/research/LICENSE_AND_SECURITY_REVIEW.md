# License and security review

> **Historical snapshot.** This document records the repository as of its writing date. For current status, see `docs/ROADMAP.md` and `README.md`.

**Research date:** 2026-12-01  
**Scope:** UCA Engine itself and evidence gathered for `docs/research/`. This is evidence collection, not legal advice and not a completed security audit. No candidate code was copied, installed, or executed. Application source was not modified.

## Executive findings

1. **UCA has no detected license.** No `LICENSE`, `COPYING`, or `NOTICE` file was found at repository root or within two directory levels. `python/pyproject.toml` has no `license` field; `web/package.json` has no `license` field. The README does not grant rights. Treat UCA as **proprietary/unlicensed until a maintainer adds explicit terms**. Do not copy UCA code, shared fixtures, shared models, schemas, or documentation into other projects without permission. [Evidence: repository root listing; `python/pyproject.toml`; `web/package.json`; `README.md`.]
2. **External candidates need separate license review.** Permissive does not mean risk-free; copyleft is not automatically prohibited but imposes obligations. No-license, unknown-license, and disallowed-license projects must not be copied.
3. **Security posture is unknown.** No vulnerability scan, dependency audit, SBOM, fuzzing, threat model, secret scan, or legal review was performed. The baseline verification only checks correctness and build health.
4. **UCA's expression language is not arbitrary code execution.** It has a restricted tokenizer/recursive-descent evaluator with an allowlist and no shell/`eval` use. However, malformed or hostile models can still attempt resource exhaustion within published limits; callers must treat model files as untrusted input if exposed to third parties. [Evidence: `docs/SEMANTICS.md`; `python/uca_engine/rules/expression.py`; `web/src/simulation/expression.ts`.]
5. **No network, account, database, or server trust boundary exists in the core.** Python and web engines read local model/pattern data. CLI file output is caller-controlled. Browser rendering is local Canvas2D. [Evidence: `docs/TECH_STACK.md`; `python/uca_engine/cli.py`; `web/src/rendering/renderer.ts`.]

## UCA license posture

| Artifact | Current state | Advice |
|---|---|---|
| Repository root | No `LICENSE`, `COPYING`, `NOTICE`. | Add explicit license; until then no reuse rights. |
| Python `uca-engine` | `name=uca-engine`, `version=1.0.0`; no `license`; `requires-python>=3.10`; `numpy>=1.26`. | Do not publish to PyPI without license. |
| Web app | `private: true`, version `0.0.0`; no `license`. | Private may reduce publishing, but not grant rights. |
| `docs/SEMANTICS.md` | Normative contract; no separate license. | Needs same project license; compatibility of forks depends on chosen terms. |
| `shared/models`, `shared/patterns`, `shared/schemas`, `shared/fixtures` | Data/fixtures; no separate notice. | Need explicit data license; generated fixtures should inherit project terms. |
| `scripts/reference_impl.py` | Independent reference; no separate notice. | Same project terms once chosen. |

### Suggested maintainer actions (not applied)

- Choose permissive vs copyleft explicitly; recommended default for cross-language interoperability is **MIT or Apache-2.0**. Apache-2.0 adds patent grant; MIT is shorter. If community forks are desired, consider copyleft, but then document compatibility. **Not verified:** no legal requirement.
- Add `LICENSE` at root. Add `license = "MIT"` / SPDX metadata to `python/pyproject.toml` and `license` to `web/package.json` only after choosing.
- Keep `docs/SEMANTICS.md`, `shared/`, and generated fixtures under same project license; consider a separate `LICENSE-DOCS` or `LICENSE-DATA` if needed.
- Add `NOTICE` / attribution file if incorporating third-party code or data. Currently no third-party code has been vendored into UCA from external candidates. **Not verified** against full git history because no commits exist.

## External project license gate

**Gate labels**

- **PERMISSIVE:** reuse allowed with notice/license retention; still review patent/attribution requirements.
- **COPYLEFT-REVIEW:** not auto-rejected; imposes source-sharing/notice/linking obligations. Requires project policy.
- **COPYLEFT-STRONG:** AGPL/GPL-family; avoid for UCA core unless legal review and project policy allow. AGPL network clause is especially relevant for web services.
- **NO-LICENSE / UNKNOWN:** do not copy; reading/research only. Obtain written permission or reimplement independently from published behavior, not source.
- **ADJACENT:** not a CA engine; apply same license review but not direct adoption.

### Verified licenses (evidence snapshot 2026-12-01; corrected 2026-12-03)

> **Correction note (2026-12-03).** FlowLenia, GPU-Cellular-Automata, casim, and HexLife entries below were rechecked against primary sources. The corrected rows supersede the 2026-12-01 snapshot. Details and evidence: `CORRECTION_LOG.md` (C-002, C-003, C-004, C-005). No license files were changed.

| Project | Canonical source | License evidence | Gate | Notes |
|---|---|---|---|---|
| CellPyLib | https://github.com/lantunes/cellpylib | Apache-2.0; `LICENSE.txt`. | PERMISSIVE | Good reference; not drop-in UCA replacement. |
| CAX | https://github.com/maxencefaldor/cax | MIT; `LICENSE`. | PERMISSIVE | JAX/Flax stack; no UCA contract parity. |
| DynamicGrids.jl | https://github.com/cesaraustralia/DynamicGrids.jl | Raw `LICENSE.md` says MIT; GitHub API `license` field `NOASSERTION`. | PERMISSIVE + VERIFY | Verify raw file in vendored version; API classification is not conclusive. |
| Golly | https://sourceforge.net/projects/golly/files/ | GPL-2.0-or-later per Lane D; exact license artifact inside release tarball not verified. | COPYLEFT-REVIEW | Strong CA reference; do not embed without GPL review. Canonical GitHub guesses `GollyGang/golly` were `NOT_FOUND`; use SourceForge. |
| Golly Ready | https://github.com/GollyGang/ready | GPL-3.0-only; `LICENSE`. | COPYLEFT-REVIEW | Research reference; OpenCL/VTK complexity. |
| Lenia | https://github.com/Chakazul/Lenia | MIT; `LICENSE`. | PERMISSIVE | Reference; not UCA contract. |
| FlowLenia | https://github.com/erwanplantec/FlowLenia | **No license found**: GitHub API `license=null`; `/license` 404; raw `LICENSE`, `LICENSE.md`, `LICENSE.txt`, `COPYING` 404; no README grant (2026-12-03). | NO-LICENSE | `maxencefaldor/FlowLenia` is 404. Research reference only; **do not copy source**. A paper license is not a software license. |
| js-revca | https://github.com/dmishin/js-revca | MIT; `LICENSE`. | PERMISSIVE | Reversible Margolus reference; initial guessed repo `agar3s/js-revca` `NOT_FOUND`. |
| CellularAutomata.jl (natj) | https://github.com/natj/CellularAutomata.jl | MIT; `LICENSE`. | PERMISSIVE | Julia reference. |
| CellularAutomata.jl (MartinuzziFrancesco) | https://github.com/MartinuzziFrancesco/CellularAutomata.jl | MIT; `LICENSE`. | PERMISSIVE | Julia reference; not UCA contract. |
| TesseraGrid | https://github.com/James-HoneyBadger/TesseraGrid | MIT; `LICENSE`. | PERMISSIVE | Benchmark methodology reference. |
| Vivarium | https://github.com/WonderYard/vivarium | MIT; `LICENSE`. | PERMISSIVE | WebGPU reference; API drift risk. |
| gpu-io | https://github.com/amandaghassaei/gpu-io | MIT; `LICENSE`. | PERMISSIVE | WebGL GPGPU reference; dormant; no CA-specific benchmarks. |
| GOLDE | https://github.com/RyanJK5/GOLDE | MIT; `LICENSE`. | PERMISSIVE | HashLife reference; Life-only. |
| Sandspiel | https://github.com/MaxBittker/sandspiel | MIT; `LICENSE`. | PERMISSIVE | Rust WASM + WebGL falling-sand reference; not general CA. |
| casim | https://github.com/JuniMay/casim | MIT root `LICENSE`; bundled `third_party/` not reviewed. | PERMISSIVE-ROOT / VERIFY | C++/Qt/OpenGL/Lua 3D simulator, not a minimal Rust engine. Root MIT does not automatically license bundled third-party code. |
| bryanoliveira/cellular-automata | https://github.com/bryanoliveira/cellular-automata | MIT; `LICENSE`. | PERMISSIVE | Dense CUDA/OpenMP reference; independently published benchmark, not rerun. |
| gpujs/gpu.js | https://github.com/gpujs/gpu.js | MIT; `LICENSE`. | PERMISSIVE | JS transpiler; no deterministic contract; CPU fallback. |
| FLAMEGPU2 | https://github.com/FLAMEGPU/FLAMEGPU2 | AGPL-3.0-only + commercial; `LICENSE`. | COPYLEFT-STRONG | Agent framework, not dense CA; avoid. |
| physics_automata | https://github.com/mikolajlubiak/physics_automata | AGPL-3.0. | COPYLEFT-STRONG | Falling-sand; not engine; avoid unless policy allows. |
| GPU-Cellular-Automata | https://github.com/dcagigas/GPU-Cellular-Automata | GPL-3.0; `LICENSE`. | COPYLEFT-REVIEW | CUDA source for GoL, Forest Fire, Cyclic CA, WireWorld; paper DOI `10.1016/j.simpat.2022.102519`. `bryanoliveira/GPU-Cellular-Automata` and `kyriakosskordilis/GPU-Cellular-Automata` are 404; `bryanoliveira/cellular-automata` is a separate MIT repo. |

### No-license / unknown cases that must not be copied

| Project | Status | Risk |
|---|---|---|
| UCA Engine itself | No license detected. | No reuse rights. |
| piellardj/game-of-life-webgl | No license file found in Lane D. | Reimplement technique only; do not copy shader. |
| Ne0nWinds/WebGPU-Cellular-Automata | No license found. | Research only. |
| mafm/Cellular-Automaton | No license found. | Research only. |
| dhool/webgl-life | No license found. | Research only. |
| sysl-lang/automata | ISC in Lane D; but project obscure. | Verify before reuse. |
| Lemire/SIMDgameoflife | No license found. | Reimplement technique only. |
| cellauto / terra / PyCA / pyca / PyEvolve / fast-automata / chirs / HexLife etc. | Unknown or no license in source review. **HexLife canonical not found:** `chirs/hexlife` and `a-statefull/HexLife` both 404 (2026-12-03). | Verify primary source before any reuse; do not cite a HexLife repo. |
| Seagull | Canonical repo not verified. | Do not cite repo; find official source. |
| gerzin | Canonical repo not verified. | Do not cite repo; find official source. |

**Important:** license status can change. Before any dependency or copy, re-check repository root, `LICENSE`, `COPYING`, `NOTICE`, package metadata, GitHub API, and for vendored projects the actual shipped archive. No candidate package was installed.

## UCA security review

### Core contract safety

| Area | Finding | Evidence / limit |
|---|---|---|
| Model-as-data | Models are JSON data; no arbitrary code in model. Unknown rule type rejected; `additionalProperties:false` is set only at the top level and in `neighborhood`, not under `rule`, `initialization`, or `defaultSize`; cross-field validation. Runtime validation is not a full JSON Schema evaluation. | `docs/SEMANTICS.md`; `shared/schemas/model.schema.json`; `python/uca_engine/core/spec.py`. **Not verified:** all malformed inputs fuzzed. |
| Expression grammar | Restricted variables/functions; no shell; no arbitrary JS/Python eval; division-by-zero defined as 0; invalid grammar rejected. | `docs/SEMANTICS.md`; `python/uca_engine/rules/expression.py`; `web/src/simulation/expression.ts`. **Not verified:** adversarial fuzz/ReDoS analysis. |
| Resource caps | `MAX_CELLS=1<<24`, `MAX_STATES=65536`, `MAX_OFFSETS=4096`, `history_limit=64` default. | `python/uca_engine/core/spec.py`; `web/src/simulation/spec.ts`. Caps reduce memory exhaustion but do not eliminate DoS via many steps, large output, or expensive expressions. |
| Determinism | int32 exact; float32 tolerance 1e-6; normative Mulberry32 draw order; byte-identical fixture regen. | `docs/SEMANTICS.md`; `python/uca_engine/core/rng.py`; `web/src/simulation/rng.ts`; `scripts/verify.sh`. Cross-version/device float behavior still **Not verified**. |
| Rendering | Canvas2D local `putImageData`; 3D renders 2D slices; no remote rendering. | `web/src/rendering/renderer.ts`. Browser-specific rendering bugs not security-audited. |
| Network/accounts | Core has no server, DB, auth, cloud calls, or telemetry in verified source. | `docs/TECH_STACK.md`. CLI/web wrappers not security-audited. |
| Secrets | No secrets were read, copied, or written. | Environment not audited. |

### CLI / web / package risks

| Risk | Status | Recommendation |
|---|---|---|
| Arbitrary model files | Untrusted model can consume CPU/memory up to caps; expression complexity can be high. | Validate; impose timeouts; cap steps/output; run in sandbox if exposed to users. |
| CLI output paths | `uca` CLI can write caller-specified files. | Do not expose to untrusted users without path allowlist. **Not verified** all write paths are safe. |
| Web import | Browser can import JSON models/patterns. | Validate before simulation; avoid rendering untrusted HTML; no eval. |
| Python package install | `python/pyproject.toml` declares NumPy; optional matplotlib. | Use `uv` or venv; no candidate installs. Current repo venv has no pip; use `uv pip install --python .venv/bin/python ...`. |
| Web dependencies | Vite/React/Vitest etc; `node_modules` present. | `npm install` non-interactive; no lifecycle scripts inspected; run `npm audit` in CI. **Not verified.** |
| Package provenance | No SBOM, no signed releases, no commits. | Not ready for supply-chain assurance. |

### What was checked

- Repository root listing; no `LICENSE`/`COPYING`/`NOTICE`.
- `python/pyproject.toml` metadata; no license.
- `web/package.json` metadata; no license; `private: true`.
- Normative semantics; schema; expression parser; CLI; renderer; package stack docs.
- `scripts/verify.sh` correctness gate passed; **not** a security gate.
- External canonical repo/license checks via `gh api` and raw `LICENSE` reads where available; guessed `NOT_FOUND` repos not cited; unknown cases marked.

### What was not checked

- Full legal review; SPDX interpretation; copyright ownership; contributor rights; patent rights; trademark; data licenses in shared models/patterns; dual-licensing.
- Dependency vulnerability audit (`npm audit`, `pip-audit`, `cargo audit`, OSV, Snyk); SBOM; lockfile audit; package lifecycle scripts; provenance; signed artifacts; typosquatting.
- Fuzzing; ReDoS; sandbox escape; symlink/path traversal; output file safety; browser security; secrets scanning; formal threat model.
- Full git history (no commits on `master`); all files untracked; no prior license removal/change history.

## Adoption license checklist

Before copying any project or pattern:

1. Confirm canonical source and exact version/tag/commit.
2. Read root `LICENSE`, `COPYING`, `NOTICE`, SPDX metadata, README license section, and shipped archive.
3. Identify transitive dependencies and generated-code obligations.
4. Separate **copy code** vs **read research** vs **reimplement independently from documented behavior**. Reimplementing concepts is not reimplementing copied source; still verify provenance.
5. For permissive: retain copyright, license, notice; add attribution.
6. For GPL/AGPL: consult maintainers/legal; review linking/distribution/network obligations; do not accidentally relicense UCA.
7. For no-license/unknown: do not copy; get written permission or independently implement from public documentation.
8. For generated outputs/fixtures/models: check project terms and source-data terms.
9. Record license evidence in PR with URL and retrieval date.
10. Re-scan dependencies and run security checks before release.

## Bottom line

UCA's correctness story is strong for its current narrow scope, but **license clarity and security assurance are not**. The safe path is to treat UCA as unlicensed/private for now, add an explicit license before sharing, keep external candidates as research-only, and adopt permissive dependencies only after license + vulnerability + provenance checks. Do not vendor unknown/no-license code; do not accept copyleft without policy.
