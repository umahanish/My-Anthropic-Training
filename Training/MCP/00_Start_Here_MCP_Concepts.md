# Start Here: MCP in Plain Language
### Module 6, Part A: the ideas before the code (about 30 minutes, no setup needed)

Read this before any lab. By the end you can explain MCP to a colleague in two minutes, and every lab after it will make sense.

---

## 1. The problem MCP solves

An AI model on its own can only read and write text. To be useful at work it has to **reach things**: your ticket system, a database, a file share, a monitoring API.

Before MCP, every AI app wired up every system by hand:

```mermaid
flowchart LR
    subgraph Before["Before MCP: N × M custom integrations"]
        A1[Claude Desktop] --- S1[(Jira)]
        A1 --- S2[(Database)]
        A1 --- S3[(File share)]
        A2[Your chatbot] --- S1
        A2 --- S2
        A2 --- S3
        A3[IDE assistant] --- S1
        A3 --- S2
        A3 --- S3
    end
```

3 apps × 3 systems = 9 integrations, each built and maintained separately. Add a fourth system and you build three more.

With MCP, each system gets **one MCP server**, each app gets **one MCP client**, and they all speak the same protocol:

```mermaid
flowchart LR
    subgraph After["With MCP: N + M"]
        B1[Claude Desktop] --> P{{MCP}}
        B2[Your chatbot] --> P
        B3[IDE assistant] --> P
        P --> T1[Jira MCP server]
        P --> T2[Database MCP server]
        P --> T3[Files MCP server]
    end
```

**The analogy that sticks:** MCP is **USB-C for AI tools**. Before USB, every printer, keyboard and camera had its own plug. Now any device works with any computer. MCP does the same for AI apps and the systems they use.

---

## 2. The three roles: host, client, server

```mermaid
flowchart LR
    U([You]) --> H
    subgraph H["HOST: the app you use (Claude Code, Claude Desktop, Claude.ai)"]
        M[Claude model]
        C1[MCP client 1]
        C2[MCP client 2]
        M <--> C1
        M <--> C2
    end
    C1 <-->|"one connection"| S1["MCP SERVER: contracts<br/>(you build this in the labs)"]
    C2 <-->|"one connection"| S2["MCP SERVER: GitHub"]
```

| Role | What it is | IT analogy |
|---|---|---|
| **Host** | The AI app the user works in | The web browser |
| **Client** | A connector inside the host, one per server | One browser tab talking to one site |
| **Server** | A small program that offers capabilities from one system | The website / API behind it |

You will **build servers**. The hosts (Claude Code, Claude Desktop, the Inspector) already contain the clients.

---

## 3. What a server offers: tools, resources, prompts

A server can offer three kinds of things. The easy way to remember them is **who decides to use it**:

| Primitive | What it is | Who decides to use it | Example in the labs | REST analogy |
|---|---|---|---|---|
| **Tool** | An action the model can call | **The model** ("I should look this up") | `check_contract_status("Nimbus")` | `POST /action` |
| **Resource** | Read-only data with an address (URI) | **The app or user** attaches it | `contract://nimbus-cloud-services` | `GET /item/123` |
| **Prompt** | A ready-made instruction template | **The user** picks it, often as a `/slash` command | `renewal_review_prompt` | A saved query |

Most real servers are **mostly tools**. Start there; add resources and prompts when they fit.

**What a tool looks like to the model:** a name, a description and the inputs it takes. FastMCP builds all three from your Python function:

```python
@mcp.tool()
def check_contract_status(vendor_name: str) -> dict:          # name + input type
    """Look up the renewal terms of a vendor contract."""   # description the model reads
    return CONTRACTS[vendor_name.lower()]
```

**The docstring is not a comment for humans. It is the instruction the model reads** to decide whether to call your tool. Vague docstring, wrong tool calls.

---

## 4. How one question flows through MCP

You ask Claude: *"When does the Nimbus contract end?"* Here is everything that happens:

```mermaid
sequenceDiagram
    actor You
    participant Host as Host (Claude Code)
    participant Model as Claude
    participant Server as MCP server
    Host->>Server: tools/list (what can you do?)
    Server-->>Host: check_contract_status, list_vendors, ...
    You->>Host: When does the Nimbus contract end?
    Host->>Model: your question + the tool list
    Model-->>Host: I want to call check_contract_status("Nimbus Cloud Services")
    Host->>You: Allow this tool call?
    You->>Host: Allow
    Host->>Server: tools/call check_contract_status
    Server-->>Host: {"end_date": "2026-09-25", ...}
    Host->>Model: here is the tool result
    Model-->>You: The Nimbus contract ends on 25 September 2026.
```

Three things to notice:
1. **The model never talks to the server directly.** The host does, and the host asks you before a tool runs.
2. The server doesn't know or care which AI model is asking. Same server, any MCP host.
3. Every arrow is a small JSON message. Here is the real `tools/call` your lab server answers:

```json
{"jsonrpc": "2.0", "id": 2, "method": "tools/call",
 "params": {"name": "check_contract_status", "arguments": {"vendor_name": "Nimbus Cloud Services"}}}
```
```json
{"jsonrpc": "2.0", "id": 2, "result": {
  "content": [{"type": "text", "text": "{\"end_date\":\"2026-09-25\",\"auto_renews\":true,\"notice_days\":30,\"annual_value\":63000}"}],
  "structuredContent": {"end_date": "2026-09-25", "auto_renews": true, "notice_days": 30, "annual_value": 63000},
  "isError": false}}
```

The format is **JSON-RPC 2.0**: a `method`, `params`, and an `id` that pairs each answer with its question. You never write these by hand; FastMCP and the hosts do. You read them when debugging.

---

## 5. How the messages travel: transports

| Transport | How it works | Use it when | Address |
|---|---|---|---|
| **stdio** | The host starts your server as a child process and talks over stdin/stdout | The server runs on the same machine as the host | A command: `python contract_server.py` |
| **Streamable HTTP** | Your server listens on a port; clients send HTTP POSTs | The server is shared, remote, or in a container | A URL: `http://127.0.0.1:8000/mcp` |

Same server code, two ways to reach it. Module 6 does both, and spends a whole section on **testing by URL**, because that is where most "MCP doesn't work" problems happen.

> An old third transport, HTTP+SSE (URLs ending in `/sse`), is deprecated. Don't build new servers with it.

---

## 6. MCP or a plain API tool call?

In Module 4 you gave Claude tools directly through the API. When is MCP better?

| Use direct tool calls (Module 4) when... | Use an MCP server when... |
|---|---|
| One app needs the tool | Several apps or teams need the same tool |
| The tool lives inside your app's code | The tool wraps a separate system (ticketing, CMDB, DB) |
| You control the whole stack | You want Claude Code, Claude Desktop or Claude.ai to use it too |
| Quick prototype | You want to publish, share or reuse it |

They are not rivals: an MCP server's tools *are* tool definitions, just packaged so any host can use them.

---

## 7. Security in one paragraph

An MCP server **acts with whatever access you give it**. Treat it like any service account: least privilege (read-only unless writing is the point), validate every input, never put secrets in tool results, log calls, and require authentication before a server goes on a public URL. Text a tool returns (a ticket body, a web page) can contain instructions planted by someone else, so the model must treat it as data. Lab 8.1 practises all of this.

---

## Glossary

| Term | Meaning |
|---|---|
| **MCP** | Model Context Protocol: an open standard for connecting AI apps to tools and data |
| **Host** | The AI application (Claude Code, Claude Desktop, Claude.ai) |
| **Client** | The part of the host that holds one connection to one server |
| **Server** | Your program that offers tools, resources and prompts |
| **Tool** | An action the model can call, with typed inputs |
| **Resource** | Read-only data addressed by a URI such as `contract://nimbus-cloud-services` |
| **Resource template** | A URI pattern with a placeholder: `contract://{vendor_name}` |
| **Prompt** | A reusable instruction template the user picks |
| **JSON-RPC** | The small request/response message format MCP uses |
| **stdio** | Transport where the host runs the server as a subprocess |
| **Streamable HTTP** | Transport where the server has a URL, normally ending in `/mcp` |
| **FastMCP** | The Python library used in this course to build servers (`pip install fastmcp`) |
| **MCP Inspector** | The standard testing tool for MCP servers ("Postman for MCP") |
| **Tunnel** | A service (cloudflared, ngrok) that gives a local server a temporary public HTTPS URL |

---

## ✅ Checkpoint: can you answer these? (2 minutes)

1. A colleague says "MCP is a new AI model". What is it really?
2. You want Claude to *create* a ticket in your ITSM tool. Tool, resource or prompt?
3. Your server will run on a shared VM and be used by 20 engineers. Which transport?
4. Who asks you for permission before a tool runs: the model, the host or the server?
5. Why does the docstring of a tool matter so much?

<details>
<summary>Answers</summary>

1. A **protocol** (a standard way to connect), like HTTP or USB-C. It works with any model.
2. A **tool**: it's an action the model decides to take.
3. **Streamable HTTP**, so it has a URL everyone can reach.
4. The **host**. The model only asks for a call; the host runs it, after your approval.
5. It's the **description the model reads** to decide when and how to call the tool.
</details>

**Next:** build your own server, one checked step at a time: [`build_your_own/README.md`](build_your_own/README.md).
