import json
from pathlib import Path

import typer

from seo_agent.config import Config
from seo_agent.crawler import crawl
from seo_agent.analyzer import analyze
from seo_agent.planner import plan_tasks
from seo_agent.executor import execute_tasks

app = typer.Typer(help="SEO Agent: audit, recommend, and safely implement SEO changes.")


@app.command()
def audit(
    start_url: str = typer.Argument(..., help="Starting URL to crawl."),
    max_pages: int = typer.Option(30, help="Max number of pages to crawl."),
    output: str = typer.Option("reports/last_audit.json", help="Path to save raw audit data."),
):
    """
    Audit Mode: Crawl from start_url and output raw page data + issues.
    """
    config = Config(start_url=start_url, max_pages=max_pages)
    pages = crawl(config)
    issues = analyze(pages)

    pages_json = {str(url): p.model_dump(mode="json") for url, p in pages.items()}
    issues_json = [i.model_dump(mode="json") for i in issues]

    Path(output).parent.mkdir(parents=True, exist_ok=True)
    with open(output, "w", encoding="utf-8") as f:
        json.dump(
            {
                "start_url": start_url,
                "pages": pages_json,
                "issues": issues_json,
            },
            f,
            indent=2,
        )

    typer.echo(f"Audit complete. Pages: {len(pages)}, Issues: {len(issues)}")
    typer.echo(f"Raw audit saved to {output}")



@app.command()
def recommend(
    audit_file: str = typer.Argument("reports/last_audit.json", help="Path to previous audit JSON."),
    backlog_file: str = typer.Option("reports/backlog.json", help="Where to save tasks/backlog."),
):
    """
    Recommendation Mode: Generate prioritized backlog from audit issues.
    """
    with open(audit_file, "r", encoding="utf-8") as f:
        audit = json.load(f)

    from seo_agent.models import Issue
    issues = [Issue(**i) for i in audit["issues"]]
    tasks = plan_tasks(issues)

    Path(backlog_file).parent.mkdir(parents=True, exist_ok=True)
    with open(backlog_file, "w", encoding="utf-8") as f:
        json.dump([t.model_dump() for t in tasks], f, indent=2)

    typer.echo(f"Generated {len(tasks)} tasks.")
    typer.echo(f"Backlog saved to {backlog_file}")


@app.command()
def implement(
    backlog_file: str = typer.Argument("reports/backlog.json", help="Backlog JSON from recommend step."),
    site_root_dir: str = typer.Argument(..., help="Local site root folder to modify."),
    auto_approve: bool = typer.Option(
        False,
        "--auto-approve",
        help="If set, actually write changes instead of dry-run.",
    ),
):
    """
    Implementation Mode: Safely apply auto-fixable tasks (meta_update, schema_add)
    to local HTML files with logging and diff.
    """
    from seo_agent.models import Task
    from seo_agent.config import Config as Cfg

    with open(backlog_file, "r", encoding="utf-8") as f:
        raw_tasks = json.load(f)

    tasks = [Task(**t) for t in raw_tasks]

    for t in tasks:
        if t.category in ("meta_update", "schema_add"):
            t.approved = True if auto_approve else False

    config = Cfg(
        start_url="http://local.site",
        site_root_dir=Path(site_root_dir),
    )

    execute_tasks(tasks, config=config, logs_dir=Path("logs"), auto_approve=auto_approve)


if __name__ == "__main__":
    app()
