"""opensourceprojects.dev : cartes `article.project-card` sur /?page=N (≈ 12 projets par page)."""
import re

from ..dom import parse

NAME = "opensourceprojects.dev"
BASE = "https://www.opensourceprojects.dev"
IGNORED_TAGS = {"Project", "Open Source"}


def page_url(n):
    return f"{BASE}/?page={n}"


def parse_page(html):
    from . import github_slug

    root = parse(html)
    items = []
    for card in root.find_all("article", cls="project-card"):
        if "sponsor-card" in card.classes:
            continue
        repo_a = card.find("a", cls="postcard-repo-link")
        slug = github_slug(repo_a.get("href")) if repo_a else None
        if not slug:
            continue
        title_a = card.find("h3", cls="postcard-title")
        title_a = title_a.find("a") if title_a else None
        t = card.find("time")
        views = card.find("div", cls="postcard-impressions-stamp")
        views = views.find("strong") if views else None
        tags = [s.clean_text() for s in card.find_all("span", cls="postcard-tag")]
        items.append({
            "source": NAME,
            "repo": slug,
            "title": title_a.clean_text() if title_a else "",
            "description": "",
            "tags": [x for x in tags if x and x not in IGNORED_TAGS],
            "category": "",
            "language": "",
            "stars": None,
            "selected_at": (t.get("datetime") or "")[:10] if t else "",
            "source_url": BASE + title_a.get("href") if title_a and title_a.get("href", "").startswith("/") else "",
            "views": int(views.clean_text()) if views and views.clean_text().isdigit() else None,
        })
    pages = [int(m) for m in re.findall(r'href="/\?page=(\d+)"', html)]
    return items, max(pages) if pages else None
