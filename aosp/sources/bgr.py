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
