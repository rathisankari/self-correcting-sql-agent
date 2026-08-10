# Self-Correcting SQL Agent

**Cycle 1 — Agent Loop** | Agentic AI Skill-Building Assignment

An agent that takes a natural-language question, generates SQL for it using
Google Gemini, executes the query against a local SQLite database, and —
if the query fails or returns no results — automatically revises the query
and retries, until it succeeds or a maximum number of attempts is reached.

## Problem Statement

Writing SQL requires technical knowledge many users don't have, and even
for those who do, going from a plain-English question to a correct query
against an unfamiliar schema takes trial and error. This agent automates
that loop: perceive the schema, plan a query via a real LLM, act by
running it, observe whether it worked, and self-correct if it didn't.

## Architecture

```
                       User
              (Natural Language Question)
                         │
                         ▼
                Application Entry Point
                       (main.py)
                         │
                         ▼
                  Agent Loop Engine
         (Perceive → Plan → Act → Observe)
            ┌────────────┼────────────┐
            ▼            ▼            ▼
        Prompts      Gemini LLM      Logger
      (Templates)  (SQL Generation) (run_log.json)
                         │      ▲
                         │      │ startup config only
                         │  Configuration (.env)
                         │      GEMINI_API_KEY
                         ▼
                    SQL Executor
                   (SQLite Queries)
                         │
                         ▼
                   SQLite Database
                   (Sample Database)
                         │
                         ▼
                Query Result / Error
                         │
              ┌──────────┴──────────┐
              ▼                     ▼
          Error /               Success
         Zero Rows?
              │                     │
              ▼                     ▼
       Observe & Retry        Return Result
      Update prompt with     Final answer sent
      error context, loop     back to the user
         back to PLAN
```

Full diagram: `docs/System_Architecture.png` (flat image) and
`docs/System_Architecture.drawio` (editable source).

![Architecture Diagram](docs/System_Architecture.png)

## Tech Stack

| Component | Choice | Why |
|---|---|---|
| Language | Python 3.12 | Stable, no version-conflict issues (see Development Log) |
| LLM | Google Gemini API (`gemini-3.6-flash`) | Genuine free tier, no credit card required |
| SDK | `google-genai` (official) | Current recommended library for the Gemini Developer API |
| Database | SQLite | Zero external setup — anyone can clone and run immediately |
| Config | `python-dotenv` | Loads `.env` once at startup |

## Project Structure

```
self-correcting-sql-agent/
├── agent/
│   ├── loop.py            — the Perceive→Plan→Act→Observe engine
│   ├── planner.py          — calls Gemini to generate/revise SQL
│   ├── schema_reader.py     — Tool 1: reads DB schema (Perceive)
│   ├── sql_executor.py      — Tool 2: runs SQL, never crashes (Act)
│   └── logger.py            — writes logs/run_log.json
├── database/
│   ├── setup_db.py          — creates the sample database
│   └── connection.py         — shared DB connection helper
├── prompts/
│   └── sql_prompt.py         — prompt template, separate from logic
├── tests/
│   └── test_sql_executor.py  — proves failure recovery works
├── docs/                      — full documentation set
├── logs/                      — generated run_log.json (gitignored)
├── main.py                    — entry point, loads .env once at startup
├── requirements.txt
├── .env.example
└── .gitignore
```

## Setup & Run Instructions

```powershell
# 1. Create and activate a virtual environment (Python 3.12)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set your Gemini API key
copy .env.example .env
# edit .env and paste your real key from https://aistudio.google.com/apikey

# 4. Create the sample database
python database\setup_db.py

# 5. Run the failure-recovery tests (no API key needed)
python tests\test_sql_executor.py

# 6. Run the agent
python main.py "How many orders were delivered in July 2026?"
```

## Sample Input / Output

**Input:**
```
python main.py "How many orders were delivered in July 2026?"
```

**Output:**
```
[PERCEIVE] Loaded DB schema: ...

===== Iteration 1/5 =====
[PLAN] SELECT COUNT(*) FROM orders WHERE status = 'delivered'
       AND strftime('%Y-%m', order_date) = '2026-07'
[ACT] Executed query. Success=True
[OBSERVE] Success. Result: {'columns': ['COUNT(*)'], 'rows': [(4,)]}

Agent finished successfully in 1 iteration(s).
```

**Second example — a join across tables:**
```
python main.py "What is the total order amount for customers in Chennai?"
```
```
[PLAN] SELECT SUM(orders.amount) FROM orders
       JOIN customers ON orders.customer_id = customers.customer_id
       WHERE customers.city = 'Chennai'
[ACT] Executed query. Success=True
[OBSERVE] Success. Result: {'columns': ['SUM(orders.amount)'], 'rows': [(2240.0,)]}

Agent finished successfully in 1 iteration(s).
```

**Third example — genuine multi-iteration self-correction:**
```
python main.py "List all orders with status shipped"
```
Since no `'shipped'` status exists in the sample data, the agent retries
5 times with progressively different query strategies (exact match →
case-insensitive → wildcard → broader wildcard → semantic broadening),
each iteration informed by the previous failure. Full trace captured in
`logs/run_log.json`. See `docs/Development_Log.md` for the complete
iteration-by-iteration breakdown and an honest discussion of this run's
result.

Every run's full iteration trace (thought, action, observation, success)
is written to `logs/run_log.json`.

## Termination Rule

The loop stops when **either**:
1. A query executes successfully **and** returns at least one row, or
2. `MAX_ITERATIONS` (5) is reached without success

## Known Limitation

When a question has no valid answer in the data (e.g. asking about an
order status that doesn't exist), the agent may broaden its query enough
by the final iteration to return *a* result — but not necessarily the
*correct* one. The termination rule checks "did it succeed technically"
(no error, non-empty result), not "is this semantically correct." This is
a known trade-off of LLM-based self-correction without a separate
verification step, observed directly in this project's own test runs
(see `docs/Development_Log.md`).

## Testing

```powershell
python tests\test_sql_executor.py
```
Verifies the SQL executor tool returns structured errors (not exceptions)
for: non-existent columns, non-existent tables, zero-row results, and
confirms valid queries still succeed normally.