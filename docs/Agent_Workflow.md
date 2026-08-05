# Agent Workflow — Perceive → Plan → Act → Observe

This is the core of the Cycle 1 submission. Every stage is implemented as a
separate, clearly logged step — not folded into one black-box function —
because the assignment specifically grades on protocol correctness, i.e.
whether the loop genuinely matches this structure.

## The Loop, Stage by Stage

### 1. PERCEIVE
**What it does:** Reads the database schema so the agent knows what tables
and columns exist before attempting to write SQL.
**Runs:** Once, at the very start of a request (the schema doesn't change
mid-loop).
**Tool used:** `get_schema()`

### 2. PLAN
**What it does:** Sends the user's question, the schema, and (from the
second iteration onward) a list of previously failed SQL attempts with
their exact error messages, to Gemini. Gemini returns one candidate SQL
query.
**Why this satisfies "real LLM reasoning":** The prompt changes on every
retry based on what actually went wrong — the model is not re-asked the
same question blindly, it's given the failure as new information. This is
the difference between a real reasoning loop and a hardcoded retry.
**Runs:** Once per iteration.

### 3. ACT
**What it does:** Executes the SQL query returned by Plan, against
`store.db`.
**Tool used:** `run_sql_query(query)`
**Runs:** Once per iteration.

### 4. OBSERVE
**What it does:** Inspects the result of Act:
- Query raised a SQL error → failure, capture the error text
- Query executed but returned zero rows → treated as failure (an empty
  answer isn't useful to the user)
- Query executed and returned ≥1 row → success, loop ends
**Runs:** Once per iteration.

## Termination Rule

The loop stops when **either** condition is met (not just one):
1. **Success condition**: a query executes without error AND returns at
   least one row
2. **Hard cap**: `MAX_ITERATIONS` (5) attempts have been made without
   success

This dual condition is intentional — the assignment explicitly calls out
that "max-steps alone" is not acceptable; there must also be an explicit
success check.

## Worked Example: Recovering from a Failure

```
User question: "What is the total order amount for customers in Chennai?"

Iteration 1
  PLAN:    SELECT SUM(amount) FROM orders WHERE city = 'Chennai'
  ACT:     executed → SQL ERROR: no such column: city
  OBSERVE: failure — 'city' doesn't exist on the orders table
           (it's on the customers table, per the schema)

Iteration 2
  PLAN:    (Gemini receives the iteration-1 error as context)
           SELECT SUM(o.amount) FROM orders o
           JOIN customers c ON o.customer_id = c.customer_id
           WHERE c.city = 'Chennai'
  ACT:     executed → success, 1 row returned
  OBSERVE: success — loop ends, result returned to user
```

This is the exact kind of trace that should appear in `logs/run_log.json`
and is the moment worth highlighting in the demo video.

## Recovering from Tool Failure (assignment requirement)

Separately from the retry logic above, `run_sql_query()` itself is written
so that **no SQL error can crash the program** — it always returns
`(success: bool, result_or_error)` rather than letting an exception
propagate. This is what makes the retry loop possible at all: if the tool
crashed instead of returning an error value, there would be nothing for
Observe to inspect and the program would simply stop.

## Log Format

Each entry in `logs/run_log.json`:

```json
{
  "iteration": 1,
  "timestamp": "2026-08-04T10:15:32Z",
  "thought": "Generated SQL attempt #1 based on question and 0 prior failure(s).",
  "action": "SELECT SUM(amount) FROM orders WHERE city = 'Chennai'",
  "observation": "SQL ERROR: no such column: city",
  "success": false
}
```
