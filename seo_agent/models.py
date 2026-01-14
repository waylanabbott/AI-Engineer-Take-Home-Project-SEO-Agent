# seo_agent/models.py
from dataclasses import dataclass
from typing import List, Dict


@dataclass
class Page:
    url: str
    status: int
    html: str
    links: List[str]


@dataclass
class Issue:
    url: str
    issue_type: str          # e.g. "missing_title"
    message: str
    details: Dict
    impact: str              # "High" / "Medium" / "Low"
    effort: str              # "High" / "Medium" / "Low"
    confidence: str          # "High" / "Medium" / "Low"


@dataclass
class Task:
    id: int
    url: str
    issue_type: str
    recommendation: str
    impact: str
    effort: str
    confidence: str
    proposed_change: Dict    # e.g. {"type": "update_meta", "field": "title"}


@dataclass
class ChangeLogEntry:
    url: str
    change_type: str         # "update_meta", "add_schema", etc.
    before: str
    after: str
    reason: str              # usually links back to the issue/task
