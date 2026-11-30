# SEO Agent

A command-line agent that audits a website for technical SEO problems, turns them into a prioritized backlog, and applies the safe fixes to the site's HTML files. It runs as a dry run by default, so nothing changes until you approve it.

Built as an AI engineering take-home project.

## How it works

```
audit ──────► recommend ──────► implement ──────► implement --auto-approve
crawl + check   prioritized       preview each       write the fixes and
every page      backlog           change (dry run)   log every change
```

| Command | What it does | Output |
|---|---|---|
| `audit <url>` | Crawls up to `--max-pages` pages on the same site and checks each one | `reports/last_audit.json` |
| `recommend` | Turns the issues into a prioritized backlog of tasks | `reports/backlog.json` |
| `implement <site_dir>` | Previews the auto-fixable tasks (meta tags, structured data) against the local site files | preview only |
| `implement <site_dir> --auto-approve` | Writes those changes and records each one | `reports/change_log.json` |

## What it checks

Missing or duplicate titles and meta descriptions, missing or multiple H1s, broken internal links, thin content, missing canonical tags, and missing structured data (JSON-LD).

## Design choices

- **Safe by default.** Only fix types that can be applied mechanically (meta updates, schema) are ever written, and only with `--auto-approve`. Everything else stays in the backlog for a person.
- **Every change is logged** with a diff, so it can be reviewed or reverted.
- **Separate stages.** Crawler, analyzer, planner and executor are independent modules with typed Pydantic models between them, so each stage can be tested or replaced on its own.
- **Demo site included.** `public/` is a small sample site to audit and fix end to end.

## Run it

```bash
pip install typer pydantic requests beautifulsoup4
python -m http.server 8000 --directory public &          # serve the demo site

python -m seo_agent.main audit http://localhost:8000 --max-pages 30
python -m seo_agent.main recommend
python -m seo_agent.main implement reports/backlog.json public                  # preview
python -m seo_agent.main implement reports/backlog.json public --auto-approve   # apply
```

## Stack

Python · Typer · Pydantic · Requests · BeautifulSoup
