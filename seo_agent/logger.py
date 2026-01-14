# seo_agent/logger.py
import json
import os
from typing import List
from .models import ChangeLogEntry

LOG_PATH = os.path.join("reports", "change_log.json")


def save_change_logs(entries: List[ChangeLogEntry]) -> None:
    os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)

    existing = []
    if os.path.exists(LOG_PATH):
        with open(LOG_PATH, encoding="utf-8") as f:
            existing = json.load(f)

    existing.extend([e.__dict__ for e in entries])

    with open(LOG_PATH, "w", encoding="utf-8") as f:
        json.dump(existing, f, indent=2)
