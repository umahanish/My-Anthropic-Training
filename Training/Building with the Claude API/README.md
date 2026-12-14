# Module 4: Building with the Claude API

**Duration:** 6 hours
**Audience:** engineers and architects who will write code against the API
**Prerequisites:** Module 3; Python; API credentials (`ant auth login` or an API key)
**Learner guide (current):** [Claude_Course_Session4_Student_Lab_Guide_2026_Claude.md](Claude_Course_Session4_Student_Lab_Guide_2026_Claude.md)
**Code:** [`multiturn.py`](multiturn.py); [`lab04_tool_loop.py`](../Python-Labs-2026/lab04_tool_loop.py) and [`lab04_caching_effort_strict_tools.py`](../Python-Labs-2026/lab04_caching_effort_strict_tools.py); root notebooks `001` to `005` and `0011` to `0013`

The `_v2` guide is kept for reference. It uses `temperature`, which the current API rejects; teach
from the 2026 guide. See [known issues](../../programme/known-issues.md).

## Objectives

Learners make authenticated calls, manage conversation state, control depth with effort, stream,
build a complete tool-use loop with strict tools, use thinking, images, PDFs, citations, the Files API
and caching, and finish an end-to-end project. Full list:
[programme/learning-objectives.md](../../programme/learning-objectives.md#module-4-building-with-the-claude-api).

## Agenda

| Time | Section | Core labs | Stretch |
|---|---|---|---|
| 0:00 | 1 Models, endpoints, authentication | 1.1 | 1.2 |
| 0:30 | 2 Multi-turn and context windows | 2.1 | 2.2 |
| 1:00 | 3 Effort, streaming, formatting | 3.1 | 3.2 |
| 1:30 | 4 Tool use | 4.1 | 4.2 |
| 2:15 | Break | | |
| 2:30 | 5 Multiple tools, strict tools | 5.1 | 5.2 |
| 3:05 | 6 Thinking, images, PDFs | 6.1 | 6.2 |
| 3:35 | 7 Caching, citations, Files API | 7.1 | 7.2 |
| 4:10 | 9.1 Caching, effort and strict tools in code | 9.1 | |
| 4:40 | 8 Project: analyse the course dataset | Project | |
| 5:30 | Project show and tell, debrief | | |

## Assessment

The section 8 project is the module's assessed output: a working script and a short explanation of
the choices (model, effort, caching, tools).
