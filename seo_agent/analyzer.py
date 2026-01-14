# seo_agent/analyzer.py
from collections import Counter
from typing import List
from bs4 import BeautifulSoup
from .models import Page, Issue


def analyze(pages: List[Page]) -> List[Issue]:
    issues: List[Issue] = []

    titles = {}
    meta_descriptions = {}

    # Collect title & meta across pages for later duplicate checks
    for p in pages:
        if not p.html:
            continue
        soup = BeautifulSoup(p.html, "html.parser")
        title = (soup.title.string or "").strip() if soup.title else ""
        desc_tag = soup.find("meta", attrs={"name": "description"})
        desc = (desc_tag.get("content") or "").strip() if desc_tag else ""

        titles[p.url] = title
        meta_descriptions[p.url] = desc

    # 1) Missing titles / metas
    for p in pages:
        url = p.url
        title = titles.get(url, "")
        desc = meta_descriptions.get(url, "")

        if not title:
            issues.append(Issue(
                url=url,
                issue_type="missing_title",
                message="Page is missing a <title> tag.",
                details={},
                impact="High",
                effort="Low",
                confidence="High",
            ))

        if not desc:
            issues.append(Issue(
                url=url,
                issue_type="missing_meta_description",
                message="Page is missing a meta description.",
                details={},
                impact="Medium",
                effort="Low",
                confidence="High",
            ))

    # 2) Duplicate titles / metas
    title_counts = Counter(titles.values())
    desc_counts = Counter(meta_descriptions.values())

    for url, title in titles.items():
        if title and title_counts[title] > 1:
            issues.append(Issue(
                url=url,
                issue_type="duplicate_title",
                message=f"Title is duplicated on {title_counts[title]} pages.",
                details={"title": title},
                impact="Medium",
                effort="Medium",
                confidence="High",
            ))

    for url, desc in meta_descriptions.items():
        if desc and desc_counts[desc] > 1:
            issues.append(Issue(
                url=url,
                issue_type="duplicate_meta_description",
                message=f"Meta description is duplicated on {desc_counts[desc]} pages.",
                details={"description": desc},
                impact="Medium",
                effort="Medium",
                confidence="High",
            ))

    # 3) H1 / heading structure
    for p in pages:
        if not p.html:
            continue
        soup = BeautifulSoup(p.html, "html.parser")
        h1s = soup.find_all("h1")
        if not h1s:
            issues.append(Issue(
                url=p.url,
                issue_type="missing_h1",
                message="Page is missing an H1.",
                details={},
                impact="Medium",
                effort="Low",
                confidence="High",
            ))
        elif len(h1s) > 1:
            issues.append(Issue(
                url=p.url,
                issue_type="multiple_h1",
                message=f"Page has {len(h1s)} H1 tags.",
                details={},
                impact="Low",
                effort="Medium",
                confidence="Medium",
            ))

    # 4) Broken internal links (within crawled set)
    pages_by_url = {p.url: p for p in pages}
    for p in pages:
        for link in p.links:
            target = pages_by_url.get(link)
            if target and target.status >= 400:
                issues.append(Issue(
                    url=p.url,
                    issue_type="broken_internal_link",
                    message=f"Broken internal link to {link}",
                    details={"target_status": target.status},
                    impact="High",
                    effort="Medium",
                    confidence="High",
                ))

    # 5) Thin content (naive word count)
    for p in pages:
        if not p.html:
            continue
        soup = BeautifulSoup(p.html, "html.parser")
        text = soup.body.get_text(" ", strip=True) if soup.body else ""
        wc = len(text.split())
        if wc < 150:
            issues.append(Issue(
                url=p.url,
                issue_type="thin_content",
                message=f"Page has low word count ({wc} words).",
                details={"word_count": wc},
                impact="Medium",
                effort="High",
                confidence="Medium",
            ))

    # 6) Canonical tag
    for p in pages:
        if not p.html:
            continue
        soup = BeautifulSoup(p.html, "html.parser")
        canon = soup.find("link", rel="canonical")
        if not canon:
            issues.append(Issue(
                url=p.url,
                issue_type="missing_canonical",
                message="Page is missing a canonical tag.",
                details={},
                impact="Low",
                effort="Low",
                confidence="Medium",
            ))

    # 7) Structured data opportunity
    for p in pages:
        if not p.html:
            continue
        soup = BeautifulSoup(p.html, "html.parser")
        has_jsonld = bool(soup.find("script", type="application/ld+json"))
        if not has_jsonld:
            issues.append(Issue(
                url=p.url,
                issue_type="missing_structured_data",
                message="Page could benefit from JSON-LD structured data.",
                details={},
                impact="Medium",
                effort="Medium",
                confidence="Medium",
            ))

    return issues
