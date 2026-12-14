# Pre-course diagnostic

**Purpose:** place learners and set the pace. Not graded, and not shared with managers.
**Time:** 15 minutes, no notes needed. Send it with the joining instructions; ask for answers 3 working days before Day 1.

Each question has one best answer. "I don't know" is a good answer here: it tells the trainer where to slow down.

## Part A: technical prerequisites (questions 1 to 8)

1. You receive `requirements.txt` for a Python project. What do you run so the packages don't mix with other projects?
   a) `pip install -r requirements.txt` directly
   b) Create and activate a virtual environment, then `python -m pip install -r requirements.txt`
   c) Copy the packages into the project folder
   d) I don't know

2. What does this print?
   ```python
   items = [{"id": 1, "ok": True}, {"id": 2, "ok": False}]
   print([i["id"] for i in items if i["ok"]])
   ```
   a) `[1, 2]`  b) `[1]`  c) `[True]`  d) I don't know

3. A script fails with `ModuleNotFoundError: No module named 'anthropic'`. What is the most likely cause?
   a) The API key is missing
   b) The package isn't installed in the Python environment that ran the script
   c) The internet is down
   d) I don't know

4. An HTTP API returns status 429. What does it usually mean?
   a) Not found  b) Too many requests; slow down and retry later  c) Server error  d) I don't know

5. Which is valid JSON?
   a) `{'name': 'Ana'}`  b) `{"name": "Ana",}`  c) `{"name": "Ana"}`  d) I don't know

6. Why should an API key live in an environment variable or `.env` file rather than in the code?
   a) It runs faster
   b) So it isn't committed to source control and shared by accident
   c) The SDK can't read keys from code
   d) I don't know

7. You want to propose a change to a shared Git repository. What is the usual flow?
   a) Edit on the main branch and push
   b) Create a branch, commit, push it and open a pull request
   c) Email the changed files
   d) I don't know

8. In a cloud platform, what does IAM control?
   a) Who or what can access which resources
   b) The network speed
   c) The billing currency
   d) I don't know

## Part B: GenAI starting point (questions 9 to 15)

9. A large language model generates text by:
   a) Looking up answers in a database
   b) Predicting the next token, one at a time, from patterns learned in training
   c) Searching the web for every answer
   d) I don't know

10. What is a context window?
    a) The amount of text the model can consider in one request
    b) A setting that hides private data
    c) The model's training period
    d) I don't know

11. Retrieval-augmented generation (RAG) is mainly used to:
    a) Make the model faster
    b) Give the model relevant documents at request time so answers are grounded in them
    c) Retrain the model on company data
    d) I don't know

12. In tool use (function calling), who runs the tool?
    a) The model runs it inside its own servers in every case
    b) Your application runs it and sends the result back, unless it is a server tool the provider hosts
    c) The user's browser
    d) I don't know

13. What is the Model Context Protocol (MCP)?
    a) A compression format for prompts
    b) An open protocol for connecting AI applications to tools and data through servers
    c) A billing plan
    d) I don't know

14. The best way to know whether a prompt change made answers better is to:
    a) Try it once and see if it looks right
    b) Run it against a test set and compare scores with the old prompt
    c) Ask the model whether it improved
    d) I don't know

15. Which statement about AI agents is most accurate?
    a) An agent is any chatbot
    b) An agent lets the model decide which tools to call, in a loop, until the task is done
    c) Agents never need human approval
    d) I don't know

## How the trainer uses the result

| Part A score | Placement |
|---|---|
| 7 or 8 | Ready for the coding labs. Offer the 🔵 stretch labs |
| 4 to 6 | Pair with a stronger learner in coding modules; send the [lab setup](../lab-setup.md) early |
| 0 to 3 | Recommend the Foundations track, or a Python primer before Module 3 |

Part B shows where to spend time in Module 1. Keep the scores: the gain to the post-course
assessment is the programme's Kirkpatrick level 2 measure.
