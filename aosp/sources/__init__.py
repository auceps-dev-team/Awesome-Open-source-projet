"""Les sources suivies.

Une source à pages expose NAME, page_url(n), parse_page(html) -> (items, last_page). Si elle publie un sitemap,
elle expose aussi SITEMAP, is_item_url(url) et parse_item(html, url) : le sitemap sert alors de référence pour
compléter ce que le parcours des pages a manqué. Une source par API expose collect(log) -> items.
KEY_BY_REPO = True : une fiche n'est nouvelle que si le dépôt l'est (la source n'a pas de date par entrée).
CURATED = False : sélection mécanique, qui ne compte pas pour le « consensus » entre sources.
"""
import re

from . import adet, bgr, ghtopics, osp

SOURCES = {osp.NAME: osp, bgr.NAME: bgr, adet.NAME: adet, ghtopics.NAME: ghtopics}
CURATED = {name for name, src in SOURCES.items() if getattr(src, "CURATED", True)}

_GH = re.compile(r"github\.com/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)")


def github_slug(url):
    """'https://github.com/Owner/Repo.git/' -> 'Owner/Repo' (None si pas un dépôt GitHub)."""
    m = _GH.search(url or "")
    if not m:
        return None
    slug = m.group(1)
    slug = slug[:-4] if slug.endswith(".git") else slug
    return slug.rstrip("/.")


def stars_to_int(s):
    s = (s or "").lower().replace(",", "").replace("stars:", "").strip()
    if not s:
        return None
    try:
        if s.endswith("k"):
            return int(float(s[:-1]) * 1_000)
        if s.endswith("m"):
            return int(float(s[:-1]) * 1_000_000)
        return int(float(s))
    except ValueError:
        return None
