"""Génère README.md (liste « awesome » + mode d'emploi) et liste/*.md (catalogue complet par domaine et par besoin)."""
import collections
import json
import re
import sys

from . import licenses, taxonomy
from .search import activity, popularity
from .store import DATA, ROOT, read_jsonl, PROJECTS, utf8_stdio

TOP_README = 8
TOP_BESOIN = 15


def domain_needs():
    m = collections.defaultdict(set)
    for b in taxonomy.besoins():
        m[b["domaine"]].add(b["id"])
    return m


def readme_key(p, dn):
    """Dans une rubrique : d'abord les projets qui répondent à un besoin du domaine, puis par qualité."""
    return (0 if set(p["besoins"]) & dn.get(p["domaine"], set()) else 1, -quality(p), p["repo"].lower())


def quality(p):
    if p.get("archive") or p.get("disponible") is False:
        return 0
    return 0.35 * licenses.fit(p["licence_classe"], "noyau") + 0.35 * activity(p) + 0.30 * popularity(p)


def slug(s):
    s = s.lower()
    for a, b in (("é", "e"), ("è", "e"), ("ê", "e"), ("à", "a"), ("ç", "c"), ("ô", "o"), ("î", "i"), ("û", "u")):
        s = s.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def gh_anchor(title):
    """Ancre telle que GitHub la génère : minuscules, ponctuation retirée (accents gardés), espaces -> tirets."""
    return re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")


ORDER = ["Commerce & finance", "Relation client & ventes", "Santé, agriculture & secteurs", "Éducation & savoirs", "Contenu & médias",
         "Productivité & collaboration", "Données & infrastructure", "Sécurité", "IA & agents", "Développement logiciel", "Divers & expérimental"]


def k(n):
    return "?" if n is None else f"{n / 1000:.1f}k".replace(".0k", "k") if n >= 1000 else str(n)


def line(p):
    d = re.sub(r"[\[\]|<>`*_]", "", (p["description"] or p["repo"]).replace("\n", " ")).strip()
    d = d[:157].rstrip() + "…" if len(d) > 160 else d
    if d and d[-1] not in ".!?…":
        d += "."
    d = d[0].upper() + d[1:] if d else d
    tech = p["techno"] + (f"/{p['frameworks'][0]}" if p["frameworks"] else "")
    meta = f"`{p.get('licence') or 'sans licence'}` · {tech} · ★{k(p.get('etoiles'))} · {(p.get('dernier_commit') or '?')[:7]}"
    return f"- [{p['repo']}]({p['url']}) - {d} {meta}"


def visible(projects):
    return [p for p in projects if p["disponible"] is not False and not p.get("archive")]


def write_lists(projects):
    out_dir = ROOT / "liste"
    out_dir.mkdir(exist_ok=True)
    for f in out_dir.glob("*.md"):
        f.unlink()
    dn = domain_needs()
    by_dom = collections.defaultdict(lambda: collections.defaultdict(list))
    for p in visible(projects):
        by_dom[p["domaine"]][p["sous_domaine"]].append(p)
    for dom, subs in by_dom.items():
        lines = [f"# {dom}", "", f"[← Retour au README](../README.md) · {sum(map(len, subs.values()))} projets, triés par qualité (licence, activité, popularité).", ""]
        for sub, ps in sorted(subs.items(), key=lambda kv: -len(kv[1])):
            lines += [f"## {sub}", ""]
            lines += [line(p) for p in sorted(ps, key=lambda p: readme_key(p, dn))]
            lines.append("")
        (out_dir / f"{slug(dom)}.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    labels = {b["id"]: b for b in taxonomy.besoins()}
    lines = ["# Par besoin", "", "[← Retour au README](../README.md) · Un projet peut répondre à plusieurs besoins. "
             f"{TOP_BESOIN} meilleurs par besoin ; pour tout voir : `python -m aosp find \"<besoin>\" -n 50`.", ""]
    by_need = collections.defaultdict(list)
    for p in visible(projects):
        for b in p["besoins"]:
            by_need[b].append(p)
    for b in taxonomy.besoins():
        ps = sorted(by_need.get(b["id"], []), key=lambda p: (-quality(p), p["repo"].lower()))
        lines += [f"## {b['label']}", "", f"`{b['id']}` · {len(ps)} projets · mots-clés : {', '.join(b['fr'][:8])}", ""]
        lines += [line(p) for p in ps[:TOP_BESOIN]] or ["_Aucun projet pour l'instant._"]
        lines.append("")
    (out_dir / "par-besoin.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    return by_dom


HEADER = """# Awesome Open Source Projet [![Awesome](https://awesome.re/badge.svg)](https://awesome.re)

> Ne jamais commencer un projet de zéro. {n} dépôts open source repérés par [opensourceprojects.dev](https://www.opensourceprojects.dev), [bestgithubrepositories.com](https://bestgithubrepositories.com) et [awesome-digital-escape-tools](https://github.com/abdomk1998/awesome-digital-escape-tools), complétés par des topics GitHub choisis besoin par besoin, classés par **besoin**, **technologie** et **licence**, avec un moteur de recherche en ligne de commande pour trouver la meilleure référence de départ.

Catalogue mis à jour le {date} · {verifies} dépôts vérifiés (licence, dernier commit) · {couverture} · tri par défaut : licence utilisable, activité, popularité.

## Trouver une référence en 10 secondes

```bash
git clone https://github.com/auceps-dev-team/Awesome-Open-source-projet && cd Awesome-Open-source-projet
python -m aosp find "facturation pour PME avec mobile money" --profil auceps
python -m aosp brief "prise de rendez-vous pour salons de coiffure" > fiche.md   # fiche de départ en 4 questions
```

Python 3.10+ et rien d'autre : pas de dépendance à installer. Options utiles : `--usage noyau|pile|reference`, `--tech Laravel`, `--licence permissive`, `--actif 12`, `--json`.

| Critère | D'où vient l'information | Poids |
|---|---|---|
| Besoin | Mots du client (FR) traduits vers les motifs cherchés dans la description des projets ; les topics GitHub comptent comme étiquettes. Voir [data/besoins.json](data/besoins.json) | 45 % (pertinence) |
| Licence | Fichier LICENSE du dépôt ou API GitHub, classé selon l'usage visé | 15 % |
| Activité | Date du dernier commit, archivage | 15 % |
| Popularité | Étoiles GitHub | 10 % |
| Technologie | Langage principal et fichiers racine (composer.json, artisan, go.mod…) comparés au profil d'équipe | 10 % |
| Consensus | Retenu par au moins deux sélections (les deux sites, la liste awesome) | 5 % |

Les **usages** : `noyau` (forker et vendre : licences non libres et dépôts sans licence exclus), `pile` (dépendance), `reference` (s'inspirer sans copier : tout est permis à la lecture).

## Avec Claude Code

Ce dépôt contient un [CLAUDE.md](CLAUDE.md), un skill [`find-reference`](.claude/skills/find-reference/SKILL.md) et une commande `/reference`. Avant tout nouveau projet, Claude Code cherche la meilleure base ici, répond aux 4 questions de direction ([docs/QUESTIONS.md](docs/QUESTIONS.md)) et consigne son choix dans le [journal](docs/journal/README.md).

## Sommaire

- [Par besoin](liste/par-besoin.md)
{toc}
- [Méthode et limites](docs/METHODE.md)
- [Contribuer](CONTRIBUTING.md)

"""

FOOTER = """
## Sources et attribution

Les sélections viennent de [opensourceprojects.dev](https://www.opensourceprojects.dev), de [bestgithubrepositories.com](https://bestgithubrepositories.com) et de la liste [awesome-digital-escape-tools](https://github.com/abdomk1998/awesome-digital-escape-tools) (licence MIT, outils présentés sur [digitalescapetools.com](https://digitalescapetools.com)) ; s'y ajoutent les dépôts trouvés par l'API de recherche GitHub sur des topics choisis besoin par besoin (au moins 500 étoiles, le 5e centile des sélections éditoriales ; actifs depuis moins de 18 mois). Chaque fiche de `data/projects.jsonl` garde le lien vers sa page source. Les descriptions sont celles des sources ou des dépôts. La collecte respecte les `robots.txt`, s'identifie par son User-Agent et attend une seconde entre deux pages ; le sitemap de chaque site sert à vérifier qu'aucune fiche n'est oubliée ([data/couverture.json](data/couverture.json)). Les informations de licence sont indicatives : vérifiez la licence du commit que vous forkez.

## Licence

Code sous licence [MIT](LICENSE). Classement, taxonomie et annotations sous [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Les descriptions reprises restent la propriété de leurs auteurs. Détail : [docs/LICENCES.md](docs/LICENCES.md).
"""


def coverage_line():
    """« sitemaps : 3 205/3 205 et 1 955/1 955 fiches lues » d'après data/couverture.json (écrit par aosp scrape)."""
    path = DATA / "couverture.json"
    if not path.exists():
        return "couverture des sitemaps non mesurée"
    cov = json.loads(path.read_text(encoding="utf-8"))
    parts = [f"{c['fiches_lues']:,}/{c['fiches_du_sitemap']:,}".replace(",", " ") + f" sur {name}" for name, c in sorted(cov.items())]
    return "fiches des sitemaps lues : " + " et ".join(parts)


def generate():
    import datetime as dt

    projects = read_jsonl(PROJECTS)
    by_dom = write_lists(projects)
    order = sorted(by_dom, key=lambda d: ORDER.index(d) if d in ORDER else len(ORDER))  # métiers d'abord
    toc = "\n".join(f"- [{d}](#{gh_anchor(d)}) ({sum(map(len, by_dom[d].values()))})" for d in order)
    stats = json.loads((DATA / "stats.json").read_text(encoding="utf-8")) if (DATA / "stats.json").exists() else {}
    dn = domain_needs()
    parts = [HEADER.format(n=len(projects), date=stats.get("genere_le", dt.date.today().isoformat()), couverture=coverage_line(),
                           verifies=stats.get("verifies", 0), toc=toc)]
    for d in order:
        subs = by_dom[d]
        parts += [f"## {d}", "", f"{sum(map(len, subs.values()))} projets · [liste complète](liste/{slug(d)}.md)", ""]
        for sub, ps in sorted(subs.items(), key=lambda kv: -len(kv[1])):
            parts += [f"### {sub}", ""]
            parts += [line(p) for p in sorted(ps, key=lambda p: readme_key(p, dn))[:TOP_README]]
            parts.append("")
    parts.append(FOOTER)
    (ROOT / "README.md").write_text("\n".join(parts), encoding="utf-8", newline="\n")
    return ROOT / "README.md"


def main(argv=None):
    import argparse

    utf8_stdio()
    p = argparse.ArgumentParser(prog="aosp readme", description="Régénérer README.md et liste/*.md")
    p.parse_args(argv)
    print(generate())
    return 0


if __name__ == "__main__":
    sys.exit(main())
