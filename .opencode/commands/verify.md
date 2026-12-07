---
description: Run the full gate and diagnose failures without changing code
---

Run `scripts/verify.sh $ARGUMENTS` from the repo root (set up first if `python/.venv`
or `web/node_modules` is missing, as in AGENTS.md).

Report each gate as pass or fail. For each failure give the first real error, the likely
cause, and whether it is already listed under "Known state" in AGENTS.md. Check
`git status` afterwards and mention any file the run changed. Do not edit anything.
