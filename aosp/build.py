"""Fusion des sources + enrichissement → data/projects.jsonl (une ligne par dépôt), puis index de recherche."""
import collections
import datetime as dt
import json
import re
import sys

from . import licenses, taxonomy
from .sources import SOURCES
from .store import DATA, ENRICHMENT, PROJECTS, RAW, raw_path, read_jsonl, utf8_stdio, write_jsonl


def merge_sources():
    repos = {}
    files = [raw_path(name) for name in SOURCES] + sorted(f for f in RAW.glob("*.jsonl") if f not in {raw_path(n) for n in SOURCES})
    for path in files:  # les sources, puis les ajouts manuels (data/raw/manuel.jsonl…)
        for x in read_jsonl(path):
            if not x.get("repo"):
                continue  # article lu mais sans dépôt GitHub : gardé dans data/raw pour le relevé de couverture
            k = x["repo"].lower()
            r = repos.setdefault(k, {"repo": x["repo"], "description": "", "title": "", "tags": set(), "categories": set(),
                                     "language": "", "stars": None, "sources": set(), "source_urls": set(), "dates": [], "views": None,
                                     "besoins": set()})
            if x.get("description") and len(x["description"]) > len(r["description"]):
                r["description"] = x["description"]
            if x.get("title") and not r["title"]:
                r["title"] = x["title"]
            r["tags"] |= set(x.get("tags") or [])
            if x.get("category"):
                r["categories"].add(x["category"])
            r["language"] = r["language"] or x.get("language") or ""
            if x.get("stars"):
                r["stars"] = max(r["stars"] or 0, x["stars"])
            if x.get("views"):
                r["views"] = max(r["views"] or 0, x["views"])
            r["sources"].add(x["source"])
            r["besoins"] |= set(x.get("besoins") or [])  # besoin qui a fait entrer le dépôt (source par topics)
            if x.get("source_url"):
                r["source_urls"].add(x["source_url"])
            if x.get("selected_at"):
                r["dates"].append(x["selected_at"])
    return repos


LIST_RX = re.compile(r"awesome|curated|\blist of|\blists?\b|resources|roadmap|cheat ?sheet|interview|tutorials?|handbook|free books|"
                     r"collection of|\bguides?\b|\bcourse\b|prompts? (collection|library)", re.I)


def repo_type(repo, desc, family, files):
    """'liste' pour les listes de liens et cours (pas une base de code), sinon 'code'."""
    name = repo.split("/")[-1]
    if LIST_RX.search(name) or (LIST_RX.search(desc or "") and family == "Non précisé"):
        return "liste"
    return "code"


def build_project(r, e):
    e = e or {}
    files = e.get("files") or []
    desc = (r["description"] or e.get("gh_description") or r["title"] or "").strip()
    topics = e.get("topics") or []
    prose = " ".join([r["repo"].replace("/", " ").replace("-", " ").replace("_", " "), desc, r["title"],
                      " ".join(r["tags"]), " ".join(r["categories"])])
    text = prose + " " + " ".join(topics)  # techno et hébergement : les topics (flutter, laravel…) y restent utiles
    domaine, sous = taxonomy.tree_node(prose, topics)
    language = e.get("language") or r["language"]
    family, frameworks, deploy = taxonomy.tech_for(language, files, text)
    spdx = e.get("license_api_spdx")
    if spdx in (None, "NOASSERTION", "OTHER"):
        spdx = e.get("license_text_spdx") or (spdx if spdx == "OTHER" else None)
        if spdx is None and e.get("license_file"):
            spdx = "NOASSERTION"
    checked = "git_checked_at" in e or "github_checked_at" in e
    lic_class = licenses.classify(spdx) if checked else "inconnue"
    if checked and spdx is None and e.get("git_error"):
        lic_class = "inconnue"
    stars = e.get("stars") if e.get("stars") is not None else r["stars"]
    return {
        "repo": e.get("canonical") or r["repo"],
        "url": "https://github.com/" + (e.get("canonical") or r["repo"]),
        "description": desc,
        "titre_source": r["title"] if r["title"] and r["title"] != desc else "",
        "sources": sorted(r["sources"]),
        "source_urls": sorted(r["source_urls"]),
        "categories_source": sorted(r["categories"] | r["tags"]),
        "selection_premiere": min(r["dates"]) if r["dates"] else "",
        "selection_derniere": max(r["dates"]) if r["dates"] else "",
        "vues_osp": r["views"],
        "etoiles": stars,
        "etoiles_source": "github" if e.get("stars") is not None else ("bestgithubrepositories.com" if r["stars"] else None),
        "forks": e.get("forks"),
        "langage": language or "",
        "topics": topics,
        "dernier_commit": (e.get("pushed_at") or e.get("last_commit") or "")[:10],
        "archive": e.get("archived"),
        "disponible": not bool(e.get("git_error") == "introuvable" or e.get("github_error")) if checked else None,
        "licence": spdx,
        "licence_classe": lic_class,
        "open_core": licenses.open_core_flags(files),
        "domaine": domaine,
        "sous_domaine": sous,
        "besoins": taxonomy.needs_for(prose, topics) + sorted(set(r.get("besoins") or ()) - set(taxonomy.needs_for(prose, topics))),
        "techno": family,
        "frameworks": frameworks,
        "deploiement": deploy,
        "hebergement": taxonomy.hosting_hint(family, frameworks, deploy, text),
        "type": repo_type(r["repo"], desc, family, files),
        "verifie_le": max(e.get("git_checked_at") or "", e.get("github_checked_at") or "")[:10] or None,
    }


def build():
    repos = merge_sources()
    enr = {e["repo"].lower(): e for e in read_jsonl(ENRICHMENT)}
    projects = []
    for k, r in repos.items():
        projects.append(build_project(r, enr.get(k)))
    # un dépôt renommé (URL canonique GitHub) peut apparaître sous deux noms : on fusionne
    uniq = {}
    for p in projects:
        k = p["repo"].lower()
        if k in uniq:
            q = uniq[k]
            q["sources"] = sorted(set(q["sources"]) | set(p["sources"]))
            q["source_urls"] = sorted(set(q["source_urls"]) | set(p["source_urls"]))
        else:
            uniq[k] = p
    projects = sorted(uniq.values(), key=lambda p: p["repo"].lower())
    write_jsonl(PROJECTS, projects)
    stats = {
        "genere_le": dt.date.today().isoformat(),
        "projets": len(projects),
        "par_source": collections.Counter(" + ".join(p["sources"]) for p in projects),
        "par_domaine": collections.Counter(p["domaine"] for p in projects),
        "par_besoin": collections.Counter(b for p in projects for b in p["besoins"]),
        "par_techno": collections.Counter(p["techno"] for p in projects),
        "par_licence": collections.Counter(p["licence_classe"] for p in projects),
        "verifies": sum(1 for p in projects if p["verifie_le"]),
        "archives": sum(1 for p in projects if p["archive"]),
        "indisponibles": sum(1 for p in projects if p["disponible"] is False),
    }
    stats = {k: (dict(v.most_common()) if isinstance(v, collections.Counter) else v) for k, v in stats.items()}
    (DATA / "stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    from .index import build_index
    build_index(projects)
    return projects, stats


def main(argv=None):
    import argparse

    utf8_stdio()
    p = argparse.ArgumentParser(prog="aosp build", description="Fusionner sources et enrichissement puis reconstruire l'index")
    p.parse_args(argv)
    projects, stats = build()
    print(json.dumps({k: stats[k] for k in ("projets", "verifies", "par_licence")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
