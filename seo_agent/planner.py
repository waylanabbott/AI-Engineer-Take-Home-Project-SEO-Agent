# seo_agent/planner.py
from typing import List
from .models import Issue, Task


def issues_to_tasks(issues: List[Issue]) -> List[Task]:
    tasks: List[Task] = []
    next_id = 1

    for issue in issues:
        if issue.issue_type == "missing_title":
            rec = "Write a unique, descriptive <title> including the primary keyword."
            proposed_change = {"type": "update_meta", "field": "title"}
        elif issue.issue_type == "missing_meta_description":
            rec = "Add a compelling meta description (120–160 chars) for this page."
            proposed_change = {"type": "update_meta", "field": "description"}
        elif issue.issue_type == "missing_structured_data":
            rec = "Add JSON-LD schema (e.g., WebSite/Organization) for richer search results."
            proposed_change = {"type": "add_schema", "schema_kind": "WebSite"}
        else:
            rec = issue.message
            proposed_change = {}

        tasks.append(Task(
            id=next_id,
            url=issue.url,
            issue_type=issue.issue_type,
            recommendation=rec,
            impact=issue.impact,
            effort=issue.effort,
            confidence=issue.confidence,
            proposed_change=proposed_change,
        ))
        next_id += 1

    # Sort by impact then effort (High impact + Low effort first)
    impact_score = {"High": 0, "Medium": 1, "Low": 2}
    effort_score = {"Low": 0, "Medium": 1, "High": 2}

    tasks.sort(key=lambda t: (impact_score[t.impact], effort_score[t.effort]))
    return tasks
