"""
prompts/sql_prompt.py
------------------------
Prompt template used in the PLAN stage.

Kept separate from agent logic so prompts can be revised without touching
the loop/planner code (this was the reasoning behind creating a dedicated
prompts/ folder in Phase 2 of the project).
"""


def build_sql_prompt(question: str, schema: str, history: list) -> str:
    """
    Builds the prompt sent to Gemini to generate (or revise) a SQL query.

    `history` is a list of dicts: [{"sql": "...", "error": "..."}, ...]
    representing prior FAILED attempts in this loop run. Including them
    lets the model learn from its own mistakes instead of repeating them.
    """
    history_text = ""
    if history:
        history_text = "\n\nPrevious attempts that FAILED (learn from these, do not repeat them):\n"
        for h in history:
            history_text += f"- SQL: {h['sql']}\n  Error: {h['error']}\n"

    return f"""You are a SQL generation agent for a SQLite database.

Schema:
{schema}

User question: "{question}"
{history_text}

Write ONE valid SQLite SELECT query that answers the question.
Respond with ONLY the raw SQL query — no explanation, no markdown fences."""
