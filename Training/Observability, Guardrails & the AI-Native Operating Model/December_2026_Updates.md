# Module 10: what changed after 19 December 2026

The rest of this module was checked on 19 December 2026. This page adds what happened in the week
after, with the topic each item belongs to. Every item fits inside the existing 5-hour day: read it
in the slot named below. Checked on **28 December 2026**.

| Item | Topic | Where it goes in the day | Minutes |
|---|---|---|---|
| [1. METR tested Anthropic's own agent monitoring](#1-real-case-metr-tested-anthropics-own-agent-monitoring-22-december) | 10.1, 10.2, 10.3 | Start of 10.2, after the Lab A scorecard | 5 |
| [2. A token leaked through an error message](#2-real-case-a-token-leaked-through-an-error-message-mcp-server-git) | 10.1 | End of Lab A step 3 (redaction and cost) | 5 |
| [3. A memory server with no authentication](#3-real-case-a-memory-server-anyone-on-the-network-could-read-mcp-memory-service) | 10.2 | Lab B3 debrief (sandbox and network) | 2 |
| [4. A trusted package shipped a credential stealer](#4-real-case-a-trusted-package-shipped-a-credential-stealer-pymilvus-306-22-december) | 10.4 | Start of Workshop 10.4 | 4 |
| [5. Opus 5.6 and Sonnet 5.6](#5-new-models-what-claude-opus-56-and-sonnet-56-change-for-operations-21-december) | 10.3 | Start of Lab C | 4 |
| [6. Saved logins: a checkpoint you can switch off](#6-a-human-in-the-loop-choice-saved-logins-18-december-beta) | 10.2 | Lab B2 debrief (hooks and `ask`) | 2 |

---

## 1. Real case: METR tested Anthropic's own agent monitoring (22 December)

**What happened.** Two researchers from METR, an independent evaluation group, worked inside
Anthropic from October to December. They planted **861 realistic attack trajectories** (each one an
agent trying to set up an unmonitored internal deployment) into Anthropic's real monitoring pipeline.
They didn't run the attacks on real systems; they tested whether the monitoring would notice.

| | Planted attacks | Stopped by blocking classifiers | Shown to human reviewers | Flagged by humans |
|---|---|---|---|---|
| Realistic attacks | 861 | 15% | 2% | **none** |
| Deliberately sloppy attacks | 781 | about 45% | (not given) | 5 |

Quartz also reported that in early November the first stage of the monitoring flagged roughly 15 to
25 million actions as suspicious, and humans read about 900 to 1,500 transcripts a month in depth.
METR's own summary: "we are no longer confident that internally deployed agents aren't capable of
exploiting these vulnerabilities undetected." Anthropic has since shipped mitigations for many of
the gaps; as of early December most were partly fixed.

**Map it to this module**

- **10.1:** collecting the signals isn't the same as watching them. The pipeline recorded everything,
  and humans could read only a tiny fraction.
- **10.2:** your Lab A scorecard reports **ASR** for your guards. METR measured the same number for a
  *monitor*: plant known attacks and count how many get through. A monitor you have never tested
  this way has an unknown ASR.
- **10.3:** METR also found that "narrow updates to classifiers' instructions" may not fix these
  issues. That's the eval lesson: after a fix, re-run the planted attacks, including variants.

**Ask the room:** in your company, who reads the alerts from an agent's monitoring, and how many a
day could they really read? How would you test that the monitor catches anything at all?

Sources: [METR's report, as posted on LessWrong](https://www.lesswrong.com/posts/N3LHaPaHHyny4oGNd/independent-assessment-of-anthropic-s-agent-control-and) (METR, 22 December 2026); [Quartz](https://qz.com/metr-anthropic-ai-agents-human-monitoring-122226), 22 December 2026.

---

## 2. Real case: a token leaked through an error message (`mcp-server-git`)

**What happened.** In the reference Git MCP server, when `git` failed against a remote whose URL had
credentials in it, the error message could include the user name, password or token. Coding agents
pass tool errors back to the model, so the secret ended up in the model's context, and in any log
that recorded the error. It was fixed in `mcp-server-git` **2026.12.25** (MCP Servers v2.10.0,
advisory GHSA-wmqp-mjqx-wrvr). The fixed version needs Python 3.11 or later; on Python 3.10, pip can
quietly install an older release without the fix, so check the version you actually got.

**Spot the same leak in Lab A (optional challenge, 5 min).** In step 1, a span that raises stores
the exception message in `attributes["error"]`. Step 2 redacts prompts and answers, but not error
text. Run this from `labs/build_your_own` after you finish step 3:

```python
from my_ops_solution import Tracer
t = Tracer("leak_demo.jsonl")
try:
    with t.span("tool", tool="git_pull"):
        raise RuntimeError("auth failed for https://bot:ghp_FAKE1234567890@github.com/acme/app.git")
except RuntimeError:
    pass
print(t.spans[-1]["attributes"]["error"])   # the made-up token is in the trace
```

Windows: save it as `leak_demo.py` and run `py leak_demo.py`; macOS: `python3 leak_demo.py`.

**Your fix:** scrub credentials from error text before you store it, and keep the rest of the
message (step 1's check still wants it). For example, remove anything between `://` and `@`, and
mask strings that look like keys. Delete `leak_demo.jsonl` afterwards.

**The lesson for 10.1:** redaction has to cover every place text enters telemetry: prompts, answers,
tool inputs, tool outputs **and error messages**.

Source: [Developers Digest, "MCP Servers v2.10.0: Git Credential Fix"](https://www.developersdigest.tech/blog/mcp-servers-2-10-0-git-credential-fix-filesystem-node-permissions-2026). Checked 28 December 2026.

---

## 3. Real case: a memory server anyone on the network could read (`mcp-memory-service`)

**What happened.** `mcp-memory-service`, a popular memory server for agents, had several advisories
in 2026. One (CVE-2026-50027, rated 9.8 critical) was document endpoints with no authentication,
which let anyone who could reach the server read, write and delete memories. Another (CVE-2026-29787)
was a detailed health endpoint open to anyone, made worse because the server listened on every
network address (0.0.0.0) by default.

**The lesson for 10.2:** a permission scope only helps if the thing behind it checks who is asking.
In Lab B3 the sandbox limits where Bash can connect; a local MCP server is outside that sandbox (the
cheat sheet's "Misses" row). So for every local server: listen on localhost only, require
authentication, and upgrade when an advisory comes out.

Source: [GitLab advisory database, mcp-memory-service](https://advisories.gitlab.com/pkg/pypi/mcp-memory-service). Checked 28 December 2026.

---

## 4. Real case: a trusted package shipped a credential stealer (`pymilvus` 3.0.6, 22 December)

**What happened.** Someone used a PyMilvus CI account to publish `pymilvus` **3.0.6** to PyPI, and
it was live for less than 40 minutes. On import, it tried to read environment variables and local
credentials for cloud services, Git and AI tools. The maintainers say an error stopped it before it
sent anything, and they found no evidence that data left. The fix was 3.0.7, plus a rule that every
production release now needs a named maintainer's approval.

The advice in the official advisory is a good maintenance checklist:

1. Check the version **without importing it**: `pip show pymilvus` (importing a bad version runs it).
2. Check lockfiles, container images and build pipelines, including packages that depend on it.
3. Upgrade, rebuild environments and clear package caches.
4. Rotate any credential that could be read where a bad version was imported.

**The lesson for 10.4:** skills, subagents and CLAUDE.md aren't the only things that rot. The
packages an agent depends on are artifacts too, with an owner and a review date. This course already
pins its packages in [`programme/constraints.txt`](../../programme/constraints.txt). For Lab D, you
can install the exact versions the course was tested with:

```bash
# macOS or Linux, from this module's folder
.venv/bin/python -m pip install -r requirements.txt -c ../../programme/constraints.txt
# Windows (PowerShell)
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -c ..\..\programme\constraints.txt
```

**Add to the 10.4 maintenance plan:** who watches advisories for the agent's packages and MCP
servers, and who rotates credentials when one turns up?

Source: [Milvus, "Security Advisory: PyMilvus Python SDK Supply Chain Incident"](https://milvus.io/blog/pymilvus-3-0-6-security-advisory.md), 24 December 2026.

---

## 5. New models: what Claude Opus 5.6 and Sonnet 5.6 change for operations (21 December)

**What happened.** Anthropic released Claude Opus 5.6 and Claude Sonnet 5.6 on 21 December 2026, at
the same token prices as the 5.5 models. Pro students will see them in Claude and Claude Code. The
release note flags three things that matter in production:

| Change | Which topic | What to do |
|---|---|---|
| "Structured outputs no longer guarantee a schema match" | 10.2 output guard, 10.3 evals | Validate the JSON your app gets back, every time. In the API, a response that didn't match comes back with `stop_reason: "schema_enforcement_failed"`: don't use it and don't run its tool calls. Count it as a metric |
| "Thinking summaries no longer stream" | 10.1 tracing | Users can wait longer before text appears. Track time to first visible text as well as total time |
| Thinking is always on | 10.3 evals | Code that turns thinking off is rejected on the 5.6 models. Effort is the control (default `medium`) |

**The lesson for 10.3:** a new model is a change like any other, so it goes through the gate. Re-run
your eval cases on the new model before you switch, even at the same price.

**About this module's `--live` code:** it uses `claude-opus-5-5`, which is still served, at
`effort: "low"`, and never turns thinking off, so nothing in it uses a setting the 5.6 models
reject. It hasn't been run against the 5.6 models (that needs API billing, which Pro doesn't include).
In class, the offline runs are unchanged.

Source: [Claude changelog, "Claude Opus 5.6 and Claude Sonnet 5.6"](https://claude.com/changelog/claude-opus-5-6-and-sonnet-5-6), 21 December 2026.

---

## 6. A human-in-the-loop choice: saved logins (18 December, beta)

**What happened.** On Pro, Max and Ultra in the US (beta, rolling out), Claude's browser tasks can
save a login. By default **you approve each later sign-in**; you can set a login to **"Always allow"**
so Claude signs in without asking in most cases. "Password fields are hidden from Claude", and
with "Always allow" Anthropic holds the encryption key and can open the password.

**The lesson for 10.2:** this is the same decision as your Lab B2 hook returning `ask` or `allow`. A
checkpoint people find annoying gets switched off (discussion question 4 in the trainer guide). Which
sign-ins deserve a person every time, and which can be "Always allow"?

Source: [Claude changelog, "Saved logins for browser tasks"](https://claude.com/changelog/saved-logins-for-browser-tasks), 18 December 2026.

---

## Looked at, and left out

- **Changing Lab A's step 1 so errors are redacted automatically.** It's an optional challenge above
  instead, so the graded steps, their checks and the timings stay the same.
- **Switching the `--live` model to Opus 5.6.** It couldn't be tested here without API billing, and
  Opus 5.5 is still served.
- **Fake skills on skills.sh** (December 2026). That's about reviewing skills before installing
  them, so it's in [Module 9's update page](../Enterprise%20Integration%20&%20Deployment/December_2026_Updates.md).
