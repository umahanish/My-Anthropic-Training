# Module 3: Prompt Engineering & Evaluation

**Duration:** 5 hours
**Audience:** engineers, architects, technical product owners
**Prerequisites:** Modules 1 and 2; Python basics for the stretch labs
**Learner guide (current):** [Claude_Course_Session3_Student_Lab_Guide_2026_Claude.md](Claude_Course_Session3_Student_Lab_Guide_2026_Claude.md)
**Code:** `grade_code.py`, `grade_model.py`, `run_testset.py`, `structured_contract.py` in this folder; [`lab03_eval_harness.py`](../Python-Labs-2026/lab03_eval_harness.py); root notebooks `006` to `0010`

The earlier guide (without `_2026_Claude`) is kept for reference.

## Objectives

Learners rewrite prompts with clear instructions and XML tags, use examples and step-by-step reasoning,
design a system prompt with a guardrail, get guaranteed JSON with structured outputs, and build a
graded test set. Full list:
[programme/learning-objectives.md](../../programme/learning-objectives.md#module-3-prompt-engineering--evaluation).

## Agenda

| Time | Section | Core labs | Stretch |
|---|---|---|---|
| 0:00 | 1 Clarity, specificity, XML tags | 1.1, 1.2 | |
| 0:35 | 2 Few-shot and step-by-step reasoning | 2.1, 2.2 | |
| 1:15 | 3 System prompts | 3.1 | 3.2 |
| 1:50 | Break | | |
| 2:05 | 4 Structured outputs | 4.1 | 4.2 |
| 2:40 | 5 Test sets | 5.1 | 5.2 |
| 3:25 | 6 Code and model grading | 6.1 | 6.2, 6.3 |
| 4:15 | 7.1 Complete eval harness | 7.1 | |

## Assessment

Lab 7.1, or `python lab03_eval_harness.py --mock` followed by a live run, producing a pass-rate table
the learner can explain.
