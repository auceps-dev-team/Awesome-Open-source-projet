"""Les deux sources suivies. Chacune expose : NAME, BASE, page_url(n), parse_page(html) -> (items, last_page)."""
import re

from . import bgr, osp

SOURCES = {osp.NAME: osp, bgr.NAME: bgr}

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
