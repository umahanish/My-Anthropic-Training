# My-Anthropic-Training

Notebooks and datasets for working through Anthropic's Claude training material, including prompt evaluation graders and tool-use examples.

## Running this as a corporate programme

Start with the **[programme guide](programme/README.md)**: audience and prerequisites, the ten modules
with hours and the current file for each, delivery formats, assessments, completion criteria,
certification mapping and evaluation.

| You are | Start here |
|---|---|
| A learner | [Lab setup](programme/lab-setup.md), then your module's learner guide from the [module table](programme/README.md#modules) |
| A trainer | [Trainer delivery checklist](programme/trainer-delivery-checklist.md) and the trainer guide in each module |
| A training buyer or L&D lead | [Programme guide](programme/README.md) and [learning objectives](programme/learning-objectives.md) |

## Repository map

| Folder | What is in it |
|---|---|
| [`programme/`](programme/README.md) | Programme guide, objectives, assessments, setup, checks |
| [`Training/`](Training) | The ten modules, shared [Python Labs](Training/Python-Labs-2026/README.md) and course materials |
| Root notebooks `001` to `0013`, `RAG.ipynb`, `mcp.ipynb` | Self-study companions to Modules 3 to 6 |
| [`python/`](python), [`scripts/`](scripts) | Demo scripts used in Modules 3 and 4 |
| [`Training/Anthropic-Engineering-Visual-Guide/`](Training/Anthropic-Engineering-Visual-Guide/README.md) | 22 Anthropic engineering articles and reports mapped to the modules, with diagram cards |
| [`Training/Consulting-Skills/`](Training/Consulting-Skills/README.md) | 21 consulting skills (problem framing to decision memos) with a guide and Pro-plan labs for installing and using Claude skills |

## Checking everything

```bash
python programme/run_all_checks.py
```

Runs every offline check with no API key. It also runs on every pull request.
