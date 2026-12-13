# Agentic patterns: cheat sheet

**Rule one:** start with one good prompt. Add a pattern only when you can name what it fixes.

| Pattern | Shape | Use when | Watch out for | Lab |
|---|---|---|---|---|
| Augmented LLM | model + tools, retrieval, memory | always: the building block | tools with vague descriptions | 0 |
| Agent loop | call, tool, result, repeat | the steps can't be listed in advance | no step limit; crashing on tool errors | 1 |
| Prompt chaining | step, gate, step, step | each step is easier than the whole | no check between steps | 2 |
| Routing | classify, then one handler | inputs fall into groups needing different treatment | trusting a low-confidence label | 3 |
| Parallelization: sectioning | split into independent parts | focused prompts beat one big prompt | parts that depend on each other | 4 |
| Parallelization: voting | same task N times | you need confidence | trusting a split vote | 4 |
| Orchestrator-workers | plan, gate, workers, synthesize | subtasks are only known at run time | no gate on the plan | 5 |
| Evaluator-optimizer | write, judge, feedback, repeat | "good" can be stated clearly | no round limit; grading facts with a model | 6 |
| Human in the loop | policy check, then approval | an action is irreversible or costs money | approval only in the prompt, not in code | 7 |
| Hosted agent | Agent + Environment + Session | long or unattended runs | reaching `localhost` from the cloud | 8 |

## API settings that matter in 2026

```python
response = client.messages.create(
    model="claude-haiku-5-5",                 # fast; "claude-sonnet-5-5" smart; "claude-opus-5-5" strongest
    max_tokens=4000,                          # leave room: thinking counts toward it
    output_config={
        "effort": "low",                      # low | medium | high | xhigh | max
        "format": {"type": "json_schema", "schema": SCHEMA},  # structured output
    },
    tools=[{"name": "...", "strict": True, "input_schema": {...}}],
    messages=[...],
)
```

| Do | Don't (HTTP 400 on Sonnet 5.5 and Opus 5.5; the labs avoid all of these) |
|---|---|
| control depth with `output_config.effort` | `temperature`, `top_p`, `top_k` |
| leave thinking adaptive (the default) | `thinking: {"type": "disabled"}` or `budget_tokens` |
| `tool_choice` auto + a clear prompt, or structured output | `tool_choice` of `any` or a named tool |
| put the instruction in the user turn | prefill the assistant's reply |
| `additionalProperties: false` + `required` on every schema object | loose schemas with structured output |

Always check `stop_reason`: `tool_use` (run the tools), `end_turn` (done), `max_tokens` (cut off), `refusal` (declined).
On Sonnet and Opus 5.5, the labs also turn on server-side refusal fallback:
`client.beta.messages.create(betas=["server-side-fallback-2026-07-01"], fallbacks="default", ...)`.

## The agent loop in 12 lines

```python
messages = [{"role": "user", "content": question}]
for step in range(MAX_STEPS):                               # 1. always ends
    r = client.messages.create(model=M, max_tokens=4000, tools=TOOLS, messages=messages)
    messages.append({"role": "assistant", "content": r.content})   # keep every block
    calls = [b for b in r.content if b.type == "tool_use"]
    if not calls:
        break                                               # final answer
    results = []
    for b in calls:
        try:
            results.append({"type": "tool_result", "tool_use_id": b.id, "content": run_tool(b)})
        except Exception as e:                              # 2. errors go back to the model
            results.append({"type": "tool_result", "tool_use_id": b.id, "content": str(e), "is_error": True})
    messages.append({"role": "user", "content": results})   # 3. all results, one message
```

## Managed Agents (beta) in five commands

```bash
ant auth login                                                     # or ANTHROPIC_API_KEY
ant apply agents/contract-analyst.md environments/contract-sandbox.yaml   # once: prints both IDs
ant beta:sessions create --agent "$AGENT_ID" --environment-id "$ENVIRONMENT_ID" --title "Run"
# send a user.message event and read the stream: see managed_agents/run_session.py
```
On Windows, run `ant` in WSL.

## Guardrails checklist

- [ ] step limit on every loop
- [ ] tool errors return `is_error`, never crash the loop
- [ ] a gate in code after every model step that feeds another
- [ ] facts checked in code; a model grades only what code can't
- [ ] write tools: policy check in code, then human approval
- [ ] audit log of every tool call and its outcome
- [ ] the agent only gets the tools this task needs
