# seo_agent/crawler.py
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from typing import List
from .models import Page


def crawl(start_url: str, max_pages: int = 30) -> List[Page]:
    """
    Very simple internal crawler. Follows internal links up to max_pages.
    """
    to_visit = [start_url]
    seen = set()
    pages: List[Page] = []

    domain = urlparse(start_url).netloc

    while to_visit and len(pages) < max_pages:
        url = to_visit.pop(0)
        if url in seen:
            continue
        seen.add(url)

        try:
            resp = requests.get(url, timeout=5)
        except Exception:
            pages.append(Page(url=url, status=0, html="", links=[]))
            continue

        status = resp.status_code
        html = resp.text if status < 400 else ""
        links = []

        if html:
            soup = BeautifulSoup(html, "html.parser")
            for a in soup.find_all("a", href=True):
                href = urljoin(url, a["href"])
                parsed = urlparse(href)
                # internal only
                if parsed.netloc == domain:
                    links.append(href)
                    if href not in seen and href not in to_visit:
                        to_visit.append(href)

        pages.append(Page(url=url, status=status, html=html, links=links))

    return pages
