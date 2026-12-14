# Answer key

> Keep this file away from learners for real cohorts: copy the questions into your LMS or a private
> form, and keep the key in a private location. It is in the public repository so that co-trainers can
> review it.

## Pre-course diagnostic

1 b · 2 b · 3 b · 4 b · 5 c · 6 b · 7 b · 8 a · 9 b · 10 a · 11 b · 12 b · 13 b · 14 b · 15 b

Score Part A (1 to 8) and Part B (9 to 15) separately. "I don't know" scores 0.

## Post-course assessment, Part A

| Q | Answer | Why |
|---|---|---|
| 1 | b | Documents change monthly, so retrieval at request time beats retraining. Module 1 section 10.8 |
| 2 | c | Discernment is judging the output. Diligence is responsibility and transparency for its use |
| 3 | a | Projects keep instructions and knowledge across chats. Module 2 Lab 3.1 |
| 4 | b | Structured outputs constrain the response to the schema. Prefill and temperature are not accepted on the 5.5 models |
| 5 | b | Use code where an exact check exists; use a model grader for judgement |
| 6 | c | `temperature`, `top_p` and `top_k` return 400 on API version 2026-10-21. Effort controls depth and spend |
| 7 | b | The app owns the history. Module 4 Lab 2.1 |
| 8 | b | The app runs the tool and returns a `tool_result` block |
| 9 | a | Cache the stable prefix (tools, system, documents) |
| 10 | b | Hybrid retrieval with rank fusion. Module 5 Labs 4.1 to 5.1 |
| 11 | b | Contextual chunking. Module 5 Lab 2.2 |
| 12 | b | Resources are application-attached context; tools are model-invoked actions |
| 13 | b | Least privilege, validation, untrusted content, audit log. Module 6 Lab 8.1 |
| 14 | b | Hooks run code and can block; CLAUDE.md is guidance. Module 7 Labs 6.1 and 8.2 |
| 15 | a | CLAUDE.md is loaded at the start of each session in that repository |
| 16 | b | Fixed steps call for a workflow. Agents are for open-ended tasks |
| 17 | c | Orchestrator-workers. Module 8 Lab 5 |
| 18 | b | Module 9 Lab 1 and Python Labs `lab09_model_benchmark.py` |
| 19 | b | The regression gate fails on a drop below baseline. Module 10 Lab 7.2 |
| 20 | b | Observability for debugging and audit. Module 10 Lab 1 |

## Post-course assessment, Part B

Award 1 point when the answer contains the essentials. Accept other good answers that meet the same intent.

21. Any two of: human approval above an amount or for every refund at first; a tool that enforces limits
    in code (amount cap, allow-listed accounts) rather than in the prompt; step cap on the loop; audit log
    of every tool call; evals with refusal and abuse cases; least-privilege credentials for the tool.
    The "why" must name the risk (wrong or fraudulent refunds, prompt injection).
22. Reproduce with the failing contracts; check what changed (prompt, model, retrieval, input format) using
    traces and version history; add the failures to the eval set as regression cases; fix; make the eval a
    CI gate so the same drop fails the build.
23. Smaller or structure-aware chunks with context headers (clause numbers in the header); add BM25 or
    hybrid retrieval so the exact identifier "14.2" matches; show it with a retrieval eval (hit rate or
    recall at k) before and after.
24. Any three of: publisher and source code; permissions and scopes it asks for (least privilege); where
    data goes and whether it is stored; how it treats untrusted email content (injection); logging and
    audit; maintenance and update policy; a security review or allow-listing in managed settings.
25. Pilot group with success measures agreed first; managed settings, SSO and permissions; training and
    a shared CLAUDE.md and rules; phased expansion with support. Measures such as lead time, review time,
    adoption, defects, cost per engineer, satisfaction.
