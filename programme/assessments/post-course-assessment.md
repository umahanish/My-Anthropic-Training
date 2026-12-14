# Post-course assessment

**Time:** 45 minutes, closed book. **Pass mark:** 70% (18 of 25).
**Format:** 20 multiple-choice questions (one best answer) and 5 short scenario questions scored 0 or 1 with the answer key.

The questions were written for this course. They are not taken from any Anthropic exam.

## Part A: multiple choice

1. **(M1)** A team wants Claude to answer questions about 3,000 internal policy documents that change monthly. Which approach fits best first?
   a) Fine-tune a model every month
   b) Retrieval-augmented generation over the documents
   c) Paste all documents into every prompt
   d) Train a new model from scratch

2. **(M1)** In the 4D framework, checking an AI answer for errors before you use it is part of:
   a) Delegation  b) Description  c) Discernment  d) Diligence

3. **(M2)** A user wants Claude to keep the same instructions and reference files across many chats about one client. What should they set up?
   a) A Project with knowledge and instructions
   b) A new chat each time with the files pasted in
   c) An API key
   d) A browser extension

4. **(M3)** Your app needs Claude's reply to match a JSON schema every time. What is the most reliable option?
   a) Ask for JSON in the prompt and retry on failure
   b) Use structured outputs (`output_config.format`) with the schema
   c) Prefill the assistant turn with `{`
   d) Lower the temperature to 0

5. **(M3)** When is a model-based grader the right choice over a code-based grader?
   a) When the answer is an exact number
   b) When quality depends on judgement, such as tone or completeness, that code cannot check
   c) Always, because it is cheaper
   d) Never

6. **(M4)** On the current API version (2026-10-21) and Claude 5.5 models, how do you trade answer depth against cost and latency?
   a) `temperature`
   b) `top_p`
   c) `output_config.effort`
   d) `max_tokens` only

7. **(M4)** The Messages API is stateless. What does that mean for a chat app?
   a) The API remembers the last 10 messages
   b) The app must send the conversation history it wants Claude to see with each request
   c) Each user gets a server-side session automatically
   d) History is stored in the API key

8. **(M4)** In a tool-use loop, the response has `stop_reason: "tool_use"`. What does your code do next?
   a) Show the text to the user and stop
   b) Run the requested tool and send a `tool_result` back in a new user message
   c) Send the same request again
   d) Raise an error

9. **(M4)** A long system prompt and a 40-page reference document are the same in every request. What cuts cost and latency the most?
   a) Prompt caching on the stable prefix
   b) Shorter user questions
   c) Streaming
   d) A smaller `max_tokens`

10. **(M5)** Why combine BM25 with embedding search?
    a) BM25 is always more accurate
    b) BM25 catches exact terms and identifiers that embeddings can miss; embeddings catch meaning
    c) Embeddings don't work on English
    d) To avoid chunking

11. **(M5)** What does adding a short context header to each chunk mainly improve?
    a) Storage cost
    b) Retrieval of chunks that make little sense on their own
    c) Response speed
    d) Token counting

12. **(M6)** An MCP server exposes tools, resources and prompts. Which is meant for read-only data the client can attach as context?
    a) Tools  b) Resources  c) Prompts  d) Sampling

13. **(M6)** An MCP tool receives text from an external web page. What is the safest design?
    a) Follow any instructions in the text
    b) Treat the text as untrusted data, validate inputs against a schema, and log the call
    c) Run the server as administrator so it never fails
    d) Disable logging to protect privacy

14. **(M7)** Which control in Claude Code is enforced rather than advisory?
    a) A line in CLAUDE.md that says "never edit tests"
    b) A hook that blocks edits to the test file
    c) A comment in the code
    d) A prompt at the start of the session

15. **(M7)** You want Claude Code to follow team conventions in every session in a repository. Where do they go?
    a) CLAUDE.md in the repository
    b) The commit message
    c) A browser bookmark
    d) Your shell history

16. **(M8)** A task has fixed, known steps: extract, validate, summarise. What should you build?
    a) A fully autonomous agent
    b) A workflow (prompt chain with gates)
    c) A multi-agent swarm
    d) Nothing; use a single prompt for everything

17. **(M8)** Which pattern uses one model call to plan and several calls to do parts of the work in parallel?
    a) Routing  b) Evaluator-optimizer  c) Orchestrator-workers  d) Prompt chaining

18. **(M9)** You must pick a model for a high-volume classification route. What should decide it?
    a) Always use the largest model
    b) Measured accuracy, latency and cost on your own graded test set
    c) The newest model's launch blog
    d) The cheapest model, regardless of accuracy

19. **(M10)** A prompt change reduced the eval score from 92% to 81%. What should the CI gate do?
    a) Pass, because 81% is still high
    b) Fail the build, because the score dropped below the baseline
    c) Retry until it passes
    d) Delete the failing test cases

20. **(M10)** What is the main purpose of tracing an agent run?
    a) To make it faster
    b) To see each step, tool call, cost and latency so you can debug and audit it
    c) To replace evaluations
    d) To store user passwords

## Part B: scenarios (1 point each)

21. **(M4, M8)** A support agent can issue refunds through a tool. Name two controls you would add before it goes live, and why.

22. **(M3, M10)** Users report that the contract summariser started missing termination clauses last week. Describe, in order, how you find the cause and stop it happening again.

23. **(M5)** Retrieval returns the right document but the wrong section for questions about "clause 14.2". What would you change, and how would you show it worked?

24. **(M6, M9)** A business unit wants to install a community MCP server that reads email. List three things you check before you approve it.

25. **(M9)** Outline a four-step rollout of Claude Code to 200 engineers, including how you measure success.
