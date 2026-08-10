"""
main.py
--------
Entry point (CLI). Loads configuration once at startup, then runs the
agent loop for the given question.

Usage:
    python main.py "How many orders were delivered in July 2026?"
"""

import sys
from dotenv import load_dotenv

load_dotenv()  # reads .env once, before anything else runs

from agent.loop import run_agent
import json


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print('Usage: python main.py "your question here"')
        sys.exit(1)

    user_question = " ".join(sys.argv[1:])
    outcome = run_agent(user_question)
    print(f"\nFinal outcome:\n{json.dumps(outcome, indent=2, default=str)}")
