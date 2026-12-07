---
description: Independent parity review of uncommitted changes
agent: parity-reviewer
subtask: true
---

Review the uncommitted changes. $ARGUMENTS

!`git status --short && git diff HEAD -- . ':(exclude)shared/fixtures' ':(exclude)shared/parity' ':(exclude)web/package-lock.json'`
