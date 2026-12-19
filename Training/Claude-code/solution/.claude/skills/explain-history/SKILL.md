---
name: explain-history
description: Explain what changed recently and why
disable-model-invocation: true
context: fork
agent: Explore
---

Recent commits:
!`git log --oneline -5`

Explain in plain words what these commits changed and which files they touched.
Answer in at most 8 lines.
