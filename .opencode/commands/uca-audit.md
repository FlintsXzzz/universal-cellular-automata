---
description: Perform a read-only engineering, scientific correctness, and repository health audit for UCA
---

Perform a **READ-ONLY** audit of this Universal Cellular Automata repository for the scope: $ARGUMENTS

Read root `AGENTS.md`, `docs/SEMANTICS.md`, `docs/ARCHITECTURE.md`, `docs/PROJECT_SPEC.md`, relevant guides, implementation, tests, fixtures, scripts, and Git status. Verify claims against current code and commands; do not trust stale test counts, milestone statuses, or audit documents without reproduction.

Audit the relevant areas:
- Mathematical and semantic conformance to the normative contract.
- Python ↔ TypeScript ↔ independent-reference agreement; fixture coverage and generation integrity.
- PRNG algorithm and draw-consumption determinism, boundaries, dimensions, update-order visibility, dtype/tolerance, validation and structured errors.
- Model/schema/data-library correctness and synchronization with web copies.
- UI/rendering behaviour, accessibility/touch use, performance, and honest shipped-vs-planned status where relevant.
- Dependency health, build/test reproducibility, WSL environment assumptions, and maintainability.

Rules:
- Do not modify, create, delete, regenerate, format, or commit any file.
- Do not run commands that rewrite fixtures or other generated artifacts. Inspect generators rather than executing them.
- Run only read-only checks and non-mutating tests/builds when safe. Inspect scripts before invoking them; a script that rewrites generated files is not read-only.
- Report findings first, ordered Critical / High / Medium / Low. Each finding must include file and line references, evidence, impact, and a concrete minimal remediation.
- Separate verified defects from risks, suggestions, and items that could not be tested. State exact commands run and skipped checks.
- End with a prioritized remediation plan, but do not implement it.
