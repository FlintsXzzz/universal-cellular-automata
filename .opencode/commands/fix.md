---
description: Fix a bug, test first
---

Bug: $ARGUMENTS

1. Find the behaviour the contract or UI should have. Quote the source.
2. Reproduce it with a failing test and show the failure.
3. State the root cause. Check whether the other engine and the oracle have it too.
4. Fix the cause with the smallest change.
5. Run the new test, then `scripts/verify.sh`.
6. If simulation behaviour changed, have the parity-reviewer subagent check the diff.

Finish with: cause, files changed, commands run and their results, anything unverified.
