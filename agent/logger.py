"""
agent/logger.py
------------------
Writes every loop iteration to logs/run_log.json.

Satisfies: "Log every iteration to a file (JSON or plain text) capturing
thought, action taken, and observation received."
"""

import json
import os
from datetime import datetime, timezone

LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
LOG_PATH = os.path.join(LOG_DIR, "run_log.json")


class IterationLogger:
    def __init__(self):
        os.makedirs(LOG_DIR, exist_ok=True)
        self.entries = []

    def log(self, iteration: int, thought: str, action: str, observation, success: bool):
        entry = {
            "iteration": iteration,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "thought": thought,
            "action": action,
            "observation": observation,
            "success": success,
        }
        self.entries.append(entry)
        with open(LOG_PATH, "w") as f:
            json.dump(self.entries, f, indent=2, default=str)
