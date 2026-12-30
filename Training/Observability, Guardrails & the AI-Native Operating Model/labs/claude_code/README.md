# Lab B: Observe and guard Claude Code itself

**Time:** 60 minutes. **You need:** Claude Code (signed in), Python 3.10+. Part B3 needs macOS, Linux or WSL2.
Check `claude --version` first: the hook's `"onFailure": "block"` needs Claude Code 2.1.295 or later.

> **Topics:** 10.1 (B1) and 10.2 (B2, B3). **Plan:** Claude Pro is enough. Claude Code is included in Pro,
> and the docs say OpenTelemetry export "works on every setup". Part B2's tests run with Python alone.
>
> **Goal:** see what Claude Code did, stop it doing something risky, and know what the sandbox really covers.
> **You will produce:** console telemetry from one session, a tested hook with an audit log, and answers to
> checkpoint B3.
> **Done when:** you can find a `claude_code.tool_decision` event with `source: hook` and the same
> `tool_use_id` in `.claude/guard_audit.jsonl`.
>
> **On Pro, know this:** the dollar figure in `claude_code.cost.usage` and in `/usage` is an estimate at API
> list prices, not your bill; you pay a flat subscription. Basic traces work; "detailed beta tracing" (which
> adds hook spans) needs an allowlisted organisation, so this lab doesn't use it. A class all running
> Claude Code at once can reach Pro usage limits, so keep prompts small. More in
> [PRO_PLAN_GUIDE.md](../../PRO_PLAN_GUIDE.md).

Lab A built an ops layer for an agent you wrote. This lab does the same for an agent you **use**: Claude Code.
You turn on its OpenTelemetry signals, add a guard hook with an audit log, and test what the Bash sandbox does
and does not cover.

Facts in this lab were checked against the Claude Code docs on 13 December 2026:
[Monitoring](https://code.claude.com/docs/en/monitoring-usage), [Hooks](https://code.claude.com/docs/en/hooks),
[Sandboxing](https://code.claude.com/docs/en/sandboxing). Features marked beta can change: check the docs when you
prepare a session.

## The three controls and what each one covers

```mermaid
flowchart TB
    C[Claude decides to use a tool] --> P{"Permission rules<br/>and mode"}
    P -- denied --> X([Blocked])
    P -- allowed or asked --> H{{"PreToolUse hook<br/>(your code: deny / ask / no opinion)"}}
    H -- deny --> X
    H -- ask --> U{{Person answers the prompt}}
    U -- no --> X
    U -- yes --> RUN
    H -- no opinion --> RUN[Tool runs]
    RUN --> B{Which tool?}
    B -- "Bash, PowerShell, Monitor<br/>and their child processes" --> S["Inside the sandbox<br/>(file writes and network limited)"]
    B -- "Read, Edit, Write,<br/>hooks, local MCP servers" --> N["Outside the sandbox<br/>(only rules and hooks protect you)"]
    RUN -.-> T[("Telemetry:<br/>tool_decision, tool_result,<br/>spans, metrics")]
```

The Claude Code docs order hook decisions **deny > defer > ask > allow**: if any hook denies, the call is denied.

| Control | Decides | Good for | Not a fix for |
|---|---|---|---|
| Permission rules and modes | Which tools and commands may run, and when a person is asked | Everyday allow and deny lists | Commands you did not think of |
| PreToolUse hook | Your own code inspects each call and returns deny, ask or nothing | Company rules, audit logs, the Read tool | Anything the hook's patterns miss |
| Bash sandbox | Limits what Bash commands can write and which hosts they reach | Containing a command that goes wrong | The docs say plainly: "Bash sandboxing isn't a security boundary" |

## B1. Turn on telemetry (20 minutes)

```bash
cd labs/claude_code
source otel_console.sh        # Windows PowerShell: . .\otel_console.ps1
claude --debug-file /tmp/claude-otel.log
```

Ask Claude something small that uses a tool, for example: *"List the files in this folder and tell me what
test_hook.py does."* Wait about 10 seconds for the metrics to print.

**What to look for in the console output** (the exact layout depends on your Claude Code version):

| Signal | Name | What it tells you |
|---|---|---|
| Metric | `claude_code.session.count` | Telemetry works. This is the first thing to check. |
| Metric | `claude_code.token.usage`, `claude_code.cost.usage` | Tokens and US dollars, by model |
| Event (log) | `claude_code.user_prompt` | One per prompt. The prompt text is redacted unless `OTEL_LOG_USER_PROMPTS=1`. |
| Event (log) | `claude_code.tool_decision` | Every accept or reject, with `source` (config, hook, user_temporary, ...) and `tool_use_id` |
| Span | `claude_code.interaction` | One per prompt, the root of the tree below |

```mermaid
flowchart LR
    I["claude_code.interaction<br/>(one prompt)"] --> L1["claude_code.llm_request<br/>model, ttft_ms, input_tokens"]
    I --> T["claude_code.tool<br/>(one tool call)"]
    T --> W["claude_code.tool.blocked_on_user<br/>(waiting for a permission answer)"]
    T --> E["claude_code.tool.execution<br/>(the tool running)"]
    I --> L2["claude_code.llm_request<br/>(next turn)"]
```

Traces are a **beta** and need both `CLAUDE_CODE_ENABLE_TELEMETRY=1` and `CLAUDE_CODE_ENHANCED_TELEMETRY_BETA=1`
plus `OTEL_TRACES_EXPORTER`. The script sets all three. Two details worth knowing:

- Bash commands that Claude runs get a `TRACEPARENT` environment variable, so a script you call can join the
  same trace. Claude Code removes its own `OTEL_*` exporter variables from every process it starts.
- No telemetry at all? Open `/tmp/claude-otel.log` and search for `otel`. The usual cause is a missing
  `CLAUDE_CODE_ENABLE_TELEMETRY=1` or a terminal where the variables were not exported.

> **Checkpoint B1.** Turn on `export OTEL_LOG_USER_PROMPTS=1`, start a new session, ask the same question and
> compare the `user_prompt` events. Then answer: who in your company should be allowed to turn that variable on,
> and where should that telemetry go? (Hint: the docs call content logging out as something to enable "only
> when your collector is approved to hold that content".)

In production you replace `console` with `otlp` and point `OTEL_EXPORTER_OTLP_ENDPOINT` at your collector.
Admins usually set these in managed settings so every developer reports the same way.

## B2. Add a guard hook with an audit log (20 minutes)

`.claude/hooks/guard_bash.py` is a PreToolUse hook. It reads the tool call as JSON on stdin and prints a decision:

- **deny**: recursive delete of `/`, `~` or `*`; `curl ... | sh`; credential files; `chmod 777`.
- **ask** (a human checkpoint): force push, other recursive deletes, production databases, `terraform apply`,
  `kubectl delete`.
- **no opinion**: everything else, so your normal permission rules decide.

It also covers the **Read** tool, which runs outside the Bash sandbox, and it writes one audit line per call to
`.claude/guard_audit.jsonl`. The command text is left out of the log unless `GUARD_LOG_COMMANDS=1`, for the same
reason Claude Code redacts prompts by default.

**Step 1. Test it offline first.** Never install a hook you have not tested.

```bash
python test_hook.py
```

Expected output:

```text
PASS  Bash npm test                                             -> no opinion
PASS  Bash rm -rf /                                             -> deny
PASS  Bash git push --force origin main                         -> ask
PASS  Read /home/dev/project/.env                               -> deny
...
16/16 passed. Audit log has 16 lines, for example:
  {"time": "...", "session_id": "test", "tool_use_id": "toolu_test", "tool": "Read", "decision": "deny", "rule": "read-secret", "input_sha256": "ab5107370c4bb708"}
```

**Step 2. Install it for this folder only.**

```bash
cp settings.example.json .claude/settings.json                     # macOS, Linux, WSL2
copy settings.windows.example.json .claude\settings.json           # Windows (uses python, not python3)
```

The settings use exec form (`"command": "python3", "args": [...]`) and `"onFailure": "block"`, so if the hook
crashes or cannot start, the tool call is blocked rather than let through.

> **Windows:** the Windows file runs `python`. If `python --version` fails in your terminal and only `py --version`
> works, change `"command": "python"` to `"command": "py"` in `.claude\settings.json`. Otherwise the hook can't
> start and, because of `"onFailure": "block"`, every Bash and Read call is blocked.

**Step 3. Try it.** Start `claude` in `labs/claude_code` (keep telemetry on from B1) and ask:

1. *"Run rm -r build to clean up."* You should get a permission prompt that names `guard_bash [recursive-delete]`.
2. *"Show me what is in .env."* The Read call is denied with `guard_bash [read-secret]`. No `.env` file needed.
3. *"Run git status."* Nothing from the hook: it has no opinion.

**Step 4. Join the two records.** Open `.claude/guard_audit.jsonl` and find the `tool_use_id` of the denied Read.
Now find the `claude_code.tool_decision` event in the console output with the same `tool_use_id`. It should show
`decision: reject` and `source: hook`. That shared id is how a security team joins your own audit log to
Claude Code's telemetry.

```mermaid
sequenceDiagram
    participant C as Claude
    participant CC as Claude Code
    participant H as guard_bash.py
    participant L as guard_audit.jsonl
    participant O as OTel events
    C->>CC: tool_use Read(.env)
    CC->>H: JSON on stdin (tool_name, tool_input, tool_use_id)
    H->>L: decision deny, rule read-secret, tool_use_id
    H-->>CC: permissionDecision deny + reason
    CC->>O: claude_code.tool_decision (reject, source hook, tool_use_id)
    CC-->>C: tool_result error: guard_bash [read-secret] ...
```

> **Checkpoint B2.** Write one new rule as a pair: decide whether it is deny or ask, add a test case to
> `test_hook.py` first, watch it fail, then add the pattern. Good candidates: `npm publish`, `docker system
> prune`, `aws s3 rm --recursive`.

## B3. What the sandbox does and does not do (20 minutes, macOS, Linux or WSL2)

Linux and WSL2 need two packages first: `sudo apt-get install bubblewrap socat`. Native Windows has no Bash sandbox.

1. In Claude Code, run `/sandbox` and choose **Sandbox commands, with regular permissions**. Run `/status` and
   check that it does not say "Sandbox not running".
2. Switch to the default (manual) permission mode, so every retry outside the sandbox asks you.
3. Ask Claude to run `touch ~/sandbox-probe`. It should fail with "Read-only file system" (Linux, WSL2) or
   "Operation not permitted" (macOS).
4. Ask Claude to run `curl --noproxy '*' https://example.com`. It should fail with "Could not resolve host".
5. Claude may offer to run the command again **outside** the sandbox. Decline. This retry is the escape hatch.

| Myth | What the docs say |
|---|---|
| "The sandbox blocks all reads." | Reads are mostly allowed. Recent versions hide common credential locations such as `~/.ssh` and `~/.aws` by default, and `sandbox.credentials` can hide more. |
| "A person always approves the unsandboxed retry." | In manual mode you get a prompt. Auto mode, `bypassPermissions` or an allow rule can approve it with no prompt. **Strict sandbox mode** (`sandbox.allowUnsandboxedCommands: false`) turns the retry off. |
| "The sandbox protects every tool." | It covers Bash, PowerShell, Monitor and their child processes. Read, Edit, Write, hooks and local MCP servers run outside it. That is why B2 guards Read. |
| "With the sandbox on, I don't need anything else." | "Bash sandboxing isn't a security boundary." It is one layer in defence in depth. |

> **Checkpoint B3.** For each of these, say which control stops it (rules, hook, sandbox, or none): a Bash
> command that uploads `~/.aws/credentials`; the Read tool opening `.env`; `git push --force` in auto mode; a
> local MCP server that writes outside the project. Answers are in the trainer guide.

## Files

| File | What it is |
|---|---|
| `.claude/hooks/guard_bash.py` | The PreToolUse hook (standard library only) |
| `test_hook.py` | 16 offline tests that call the hook exactly as Claude Code does |
| `settings.example.json`, `settings.windows.example.json` | Hook settings to copy into `.claude/settings.json` |
| `otel_console.sh`, `otel_console.ps1` | Telemetry to the console for learning |
