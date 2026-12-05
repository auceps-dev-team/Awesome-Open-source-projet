"""awesome-digital-escape-tools : liste « awesome » (licence MIT) des outils présentés sur digitalescapetools.com.

Une seule page : le README du dépôt, généré par ses auteurs à partir des données du site. Chaque ligne a la forme
    - [Nom](https://digitalescapetools.com/tools/tool.html?id=…) - Description ⭐ 14k [Source](https://github.com/o/r)
Seules les entrées dont la source est un dépôt GitHub entrent au catalogue (le reste : services fermés, Codeberg…).
La rubrique « Editor picks » répète des entrées des autres rubriques : on la saute.
"""
import re

NAME = "awesome-digital-escape-tools"
BASE = "https://github.com/abdomk1998/awesome-digital-escape-tools"
RAW_README = "https://raw.githubusercontent.com/abdomk1998/awesome-digital-escape-tools/main/README.md"
# La liste n'a pas de date par entrée : la date retenue est celle de la première fois où l'on voit le dépôt.
# Une nouvelle date de liste ne doit donc pas recréer les 350 fiches à chaque mise à jour : clé = dépôt seul.
KEY_BY_REPO = True
SKIPPED_SECTIONS = {"editor picks", "table of contents"}

_ENTRY = re.compile(r"^- (?:\*\*)?\[(?P<name>[^\]]+)\]\((?P<page>[^)]+)\)(?:\*\*)? - (?P<rest>.*)$")
_SOURCE = re.compile(r"\[Source\]\((?P<url>[^)]+)\)")
_STARS = re.compile(r"⭐\s*([\d.,]+\s*[kKmM]?)")
_UPDATED = re.compile(r"Last updated:\s*\**\s*(\d{4}-\d{2}-\d{2})")


def page_url(n):
    return RAW_README


def parse_page(md):
    from . import github_slug, stars_to_int

    updated = _UPDATED.search(md)
    section, items, seen = "", [], set()
    for line in md.splitlines():
        h = re.match(r"^##\s+(.+?)\s*$", line)
        if h:
            section = h.group(1)
            continue
        m = _ENTRY.match(line.strip())
        if not m or section.lower() in SKIPPED_SECTIONS:
            continue
        src = _SOURCE.search(m.group("rest"))
        url = src.group("url") if src else ""
        slug = github_slug(url) if re.match(r"https?://github\.com/", url) else None
        if not slug or slug.lower() in seen:
            continue
        seen.add(slug.lower())
        stars = _STARS.search(m.group("rest"))
        desc = _SOURCE.sub("", _STARS.sub("", m.group("rest"))).strip().rstrip(" -")
        desc = re.sub(r"\s*`[^`]*`$", "", desc).strip()  # licence affichée en fin de ligne : on la lit sur GitHub
        items.append({
            "source": NAME,
            "repo": slug,
            "title": m.group("name"),
            "description": desc,
            "tags": [],
            "category": section,
            "language": "",
            "stars": stars_to_int(stars.group(1).replace(" ", "")) if stars else None,
            "selected_at": updated.group(1) if updated else "",
            "source_url": m.group("page"),
            "views": None,
        })
    return items, 1
