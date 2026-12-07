---
description: Track down a divergence between the three implementations
---

Investigate this parity failure (case id or description): $ARGUMENTS

1. Run `python/.venv/bin/python scripts/parity_check.py shared/parity/cases.json`
   (add `--only <id>` for one case).
2. Shrink it: smallest grid and fewest generations that still diverge. Name the first
   differing generation, cell, and the value from Python, TypeScript and the oracle.
3. Decide which implementation is wrong by reading `docs/SEMANTICS.md`, not by majority
   vote. If the contract is silent or ambiguous, stop and ask.
4. Fix only the wrong one, add a regression test, and run `scripts/verify.sh`.

Never edit expected files or tolerances to make it pass.
