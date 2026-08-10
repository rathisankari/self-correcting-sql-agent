"""
agent/loop.py
---------------
The Agent Loop Engine: Perceive -> Plan -> Act -> Observe.

This is the core deliverable for Cycle 1. Every stage is a separate,
clearly logged step:

  PERCEIVE  -> agent.schema_reader.get_schema()          (tool 1)
  PLAN      -> agent.planner.plan_sql()                  (real LLM call)
  ACT       -> agent.sql_executor.run_sql_query()        (tool 2)
  OBSERVE   -> inspect the result, decide: stop or retry

Termination rule (both conditions, not just one):
  1. Success condition: query executes AND returns >= 1 row
  2. Hard cap: MAX_ITERATIONS reached without success
"""

from agent.schema_reader import get_schema
from agent.sql_executor import run_sql_query
from agent.planner import plan_sql
from agent.logger import IterationLogger

MAX_ITERATIONS = 5


def run_agent(question: str) -> dict:
    logger = IterationLogger()
    history = []  # failed attempts so far, fed back into the next PLAN call

    # PERCEIVE (once, before the loop starts)
    schema = get_schema()
    print(f"[PERCEIVE] Loaded DB schema:\n{schema}\n")

    for iteration in range(1, MAX_ITERATIONS + 1):
        print(f"\n===== Iteration {iteration}/{MAX_ITERATIONS} =====")

        # PLAN
        sql = plan_sql(question, schema, history)
        thought = f"Generated SQL attempt #{iteration} based on question and {len(history)} prior failure(s)."
        print(f"[PLAN] {sql}")

        # ACT
        success, result = run_sql_query(sql)
        print(f"[ACT] Executed query. Success={success}")

        # OBSERVE
        if success:
            print(f"[OBSERVE] Success. Result: {result}")
            logger.log(iteration, thought, sql, result, True)
            print(f"\nAgent finished successfully in {iteration} iteration(s).")
            return {"success": True, "sql": sql, "result": result, "iterations": iteration}
        else:
            print(f"[OBSERVE] Failed: {result}")
            logger.log(iteration, thought, sql, result, False)
            history.append({"sql": sql, "error": result})
            # loop continues -> next PLAN call includes this failure as context

    # Hard termination: MAX_ITERATIONS reached without success
    print(f"\nStopped after {MAX_ITERATIONS} iterations without success.")
    return {"success": False, "iterations": MAX_ITERATIONS, "history": history}
