"""bestgithubrepositories.com : lignes `li.row` sur /search?period=all&page=N (30 par page)."""
import re

from ..dom import parse

NAME = "bestgithubrepositories.com"
BASE = "https://bestgithubrepositories.com"


def page_url(n):
    return f"{BASE}/search?period=all&page={n}"


def parse_page(html):
    from . import stars_to_int

    root = parse(html)
    items = []
    for row in root.find_all("li", cls="row"):
        a = row.find("a", cls="row__name")
        if not a:
            continue
        href = a.get("href") or ""
        slug = href.replace(BASE + "/", "").strip("/")
        if slug.count("/") != 1:
            continue
        desc = row.find("p", cls="row__desc")
        chip = row.find("a", cls="chip")
        lang = ""
        for m in row.find_all("span", cls="meta"):
            if not m.find("time"):
                lang = m.clean_text()
        t = row.find("time")
        st = row.find("span", cls="row__stars")
        items.append({
            "source": NAME,
            "repo": slug,
            "title": "",
            "description": desc.clean_text() if desc else "",
            "tags": [],
            "category": chip.clean_text() if chip else "",
            "language": lang,
            "stars": stars_to_int(st.clean_text()) if st else None,
            "selected_at": (t.get("datetime") or "")[:10] if t else "",
            "source_url": href,
            "views": None,
        })
    pages = [int(m) for m in re.findall(r"[?;&]page=(\d+)", html)]
    return items, max(pages) if pages else None


# /search?period=all est trié par étoiles : un dépôt ajouté avec peu d'étoiles atterrit loin dans la liste, et le
# mode incrémental (arrêt après deux pages sans nouveauté) ne l'atteint pas. Mesuré le 2026-12-05 : 63 dépôts du
# sitemap absents de nos fiches, dispersés jusqu'à la page 60 sur 66. Le sitemap des dépôts sert de référence.
SITEMAP = BASE + "/sitemap.xml"
SITEMAP_CHILD = re.compile(r"sitemap-repos")  # l'index liste aussi les pages et les développeurs


def is_item_url(url):
    return url.startswith(BASE + "/") and url[len(BASE) + 1:].strip("/").count("/") == 1


def parse_item(html, url):
    """Page d'un dépôt (/<owner>/<repo>) → même fiche qu'une ligne de /search, d'après le JSON-LD
    « SoftwareSourceCode » (datePublished = date de sélection, keywords = catégorie). Lève ValueError si absent."""
    import html as htmllib
    import json

    code = None
    for block in re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', html, re.S):
        try:
            data = json.loads(block)
        except ValueError:
            continue
        for node in (data.get("@graph") or [data]) if isinstance(data, dict) else []:
            if isinstance(node, dict) and node.get("@type") == "SoftwareSourceCode":
                code = node
    if not code:
        raise ValueError(f"{url} : pas de bloc JSON-LD « SoftwareSourceCode »")
    slug = code.get("alternateName") or url[len(BASE) + 1:].strip("/")
    stars = (code.get("interactionStatistic") or {}).get("userInteractionCount")
    return {
        "source": NAME,
        "repo": slug if slug.count("/") == 1 else "",
        "title": "",
        "description": htmllib.unescape(code.get("description") or ""),
        "tags": [],
        "category": code.get("keywords") or "",
        "language": code.get("programmingLanguage") or "",
        "stars": int(stars) if isinstance(stars, (int, float)) else None,
        "selected_at": (code.get("datePublished") or "")[:10],
        "source_url": code.get("url") or url,
        "views": None,
    }
