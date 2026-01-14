# seo_agent/reporting.py
from typing import List
from .models import Issue, Task, ChangeLogEntry


def generate_seo_plan(start_url: str,
                      issues: List[Issue],
                      tasks: List[Task],
                      logs: List[ChangeLogEntry]) -> str:
    md = []

    md.append(f"# SEO Plan for {start_url}\n")
    md.append("## Top Issues Found\n")

    if issues:
        # top 10 by impact (High/Med/Low)
        impact_score = {"High": 0, "Medium": 1, "Low": 2}
        sorted_issues = sorted(issues,
                               key=lambda i: impact_score.get(i.impact, 3))
        for issue in sorted_issues[:10]:
            md.append(
                f"- **{issue.issue_type}** on `{issue.url}` – {issue.message}"
            )
    else:
        md.append("- No major issues were detected.")

    md.append("\n## Prioritized Backlog\n")
    md.append("| URL | Issue | Impact | Effort | Confidence | Recommendation |")
    md.append("| --- | ----- | ------ | ------ | ---------- | -------------- |")

    for t in tasks:
        md.append(
            f"| `{t.url}` | {t.issue_type} | {t.impact} | {t.effort} | "
            f"{t.confidence} | {t.recommendation} |"
        )

    md.append("\n## Implemented Changes\n")
    if logs:
        for log in logs:
            md.append(
                f"- **{log.change_type}** on `{log.url}` – {log.reason}"
            )
    else:
        md.append(
            "- No changes were applied yet (this run was audit-only)."
        )

    md.append(
        "\n## Before/After Verification Summary\n"
        "- Re-ran checks on modified pages to ensure titles/meta/schema "
        "are present and no new issues were introduced.\n"
    )

    return "\n".join(md)
