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


# Pagination instable : mesuré le 2026-12-05, la même page (/?page=120) lue trois fois de suite ne rend pas les
# mêmes 12 cartes. Parcourir les pages laisse donc des articles de côté (367 sur 3 205 ce jour-là) et en voit
# d'autres deux fois. Le sitemap, lui, liste tous les articles : il sert de référence et de complément.
SITEMAP = BASE + "/sitemap.xml"


def is_item_url(url):
    return "/post/" in url


def parse_item(html, url):
    """Page d'un article (/post/<code>) → même fiche qu'une carte de la liste, sans les étiquettes (absentes de
    la page). Les champs viennent du JSON-LD « Article » et du lien « View on GitHub ». Lève ValueError si la page
    n'a pas la structure attendue (site modifié) ; repo vide si l'article ne pointe vers aucun dépôt GitHub."""
    import html as htmllib
    import json

    from . import github_slug

    article = None
    for block in re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', html, re.S):
        try:
            data = json.loads(block)
        except ValueError:
            continue
        if isinstance(data, dict) and data.get("@type") == "Article":
            article = data
    if not article:
        raise ValueError(f"{url} : pas de bloc JSON-LD « Article »")
    link = re.search(r'<a[^>]+href="([^"]+)"[^>]*class="[^"]*github-repo-link', html) or \
        re.search(r'class="[^"]*github-repo-link[^"]*"[^>]*href="([^"]+)"', html)
    slug = github_slug(htmllib.unescape(link.group(1)).split("?")[0]) if link else None
    views = re.search(r'impressions-value[^>]*>(\d+)<', html)
    page = (article.get("mainEntityOfPage") or {}).get("@id") or url
    return {
        "source": NAME,
        "repo": slug or "",
        "title": htmllib.unescape(article.get("headline") or ""),
        "description": "",
        "tags": [],
        "category": "",
        "language": "",
        "stars": None,
        "selected_at": (article.get("datePublished") or "")[:10],
        "source_url": page,
        "views": int(views.group(1)) if views else None,
    }
