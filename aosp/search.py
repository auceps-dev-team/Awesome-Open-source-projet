"""Recherche de la meilleure référence de départ : besoin × technologie × licence × activité × popularité.

    python -m aosp find "facturation pour PME avec mobile money" --tech Laravel
    python -m aosp find "whatsapp support client" --usage pile --json
"""
import datetime as dt
import json
import math
import re
import sys
import unicodedata
from pathlib import Path

from . import licenses, taxonomy
from .index import all_projects, connect, search as fts_search
from .sources import CURATED
from .store import DATA, utf8_stdio

WEIGHTS = {"pertinence": 0.45, "licence": 0.15, "activite": 0.15, "popularite": 0.10, "pile": 0.10, "consensus": 0.05}
# Multiplicateurs appliqués au score total (mesurés le 2026-12-05 sur « budget android ») :
# - techno demandée explicitement (requête ou --tech) et absente : le poids « pile » (10 %) ne coûtait que
#   8,5 points, et une appli web Go sortait n° 2 devant les applis Android ;
# - licence non reconnue en usage noyau : sur 130 fichiers lus à la main ce jour-là, la plupart des licences
#   restées « inconnues » limitent l'usage commercial (licences « communautaires », Apache modifiées).
TECH_MISMATCH = 0.8
UNKNOWN_LICENCE_NOYAU = 0.85
DIRECT_MIN = 0.5  # techno demandée : sans besoin métier couvert, il faut au moins ce score direct relatif

STOP = set("""a au aux avec ce ces dans de des du en et la le les leur mon ma mes notre nos ou par pour qui que sur un une une
           the a an and or for of to in on with my our app application applications logiciel outil outils solution solutions
           besoin besoins faire prise projet projets plateforme plateformes systeme simple open source libre gratuit""".split())
EXTRA_FR_EN = {"gratuit": "free", "leger": "lightweight", "auto-heberge": "self-hosted", "hors-ligne": "offline",
               "tableau": "dashboard", "employes": "employee", "magasin": "store", "abonnement": "subscription"}

TECH_WORDS = {}
for fam in set(taxonomy.LANG_FAMILY.values()):
    for w in re.split(r"[/ ]", fam):
        TECH_WORDS[w.lower()] = fam
for _, (fam, fw) in taxonomy.FILE_SIGNS:
    if fw:
        TECH_WORDS[fw.lower()] = fw
TECH_WORDS.update({"js": "JavaScript/TypeScript", "ts": "JavaScript/TypeScript", "node": "JavaScript/TypeScript", "nodejs": "JavaScript/TypeScript",
                   "react": "JavaScript/TypeScript", "vue": "JavaScript/TypeScript", "golang": "Go", "flutter": "Flutter", "dotnet": "C#/.NET"})
for k in ("c", "go"):  # trop ambigus en langage naturel ; utiliser --tech
    TECH_WORDS.pop(k, None)
# Une plateforme n'est pas une pile : une appli Android peut être écrite en Kotlin ou en Flutter.
PLATFORMS = {"android": ["Kotlin/Android", "Dart/Flutter"], "ios": ["Swift/iOS", "Dart/Flutter"]}


def norm(s):
    s = unicodedata.normalize("NFKD", s.lower())
    return "".join(c for c in s if not unicodedata.combining(c))


def _plain_terms(pattern):
    """Extrait des mots simples d'un motif regex de besoin ('e-?commerce' -> ['ecommerce','commerce'])."""
    p = pattern.replace("\\b", " ").replace("-?", "").replace("?", "").replace("\\", "")
    p = re.sub(r"\[[^\]]*\]", "", p)
    return [w for w in re.findall(r"[a-z0-9]{3,}", p.lower())]


def understand(query, tech=None):
    """Découpe la requête en : besoins reconnus, termes directs (mots de la requête, traduits), termes d'expansion, technos."""
    q = norm(query)
    needs, expanded, techs, direct = [], [], [], []
    # Les expressions les plus longues d'abord, et on les « consomme » : « mobile money » ne doit pas
    # déclencher aussi « mobile », ni « notes vocales » le besoin « école (notes) ».
    lex = taxonomy.lexique()
    kws = sorted(((norm(k), b["id"]) for b in taxonomy.besoins() for k in b["fr"]), key=lambda kv: -len(kv[0]))
    lex_multi = {k: None for k in lex if " " in k}
    rest_n = q
    for k in sorted(lex_multi, key=len, reverse=True):  # une expression du lexique masque ses mots pour les besoins
        if k not in dict(kws):
            rest_n = re.sub(r"(?<![a-z0-9])" + re.escape(k) + r"(?![a-z0-9])", " " + k.replace(" ", "_") + " ", rest_n)
    masked = rest_n  # requête où les expressions du lexique sont figées (« agents_de_securite »)
    found, triggers = [], {}
    for k, bid in kws:
        rx = r"(?<![a-z0-9_])" + re.escape(k) + r"(?![a-z0-9_])"
        m = re.search(rx, rest_n)
        if m:
            found.append((m.start(), bid))
            triggers.setdefault(bid, set()).add(k)
            rest_n = re.sub(rx, " ", rest_n)
    # Un mot ambigu resté seul ne déclenche rien, pas même par les motifs anglais des besoins : mesuré le
    # 2026-12-06, « agents collecteurs » déclenchait le besoin IA par « \bagents?\b ». Ses formes précises
    # (« agents IA », « tickets de caisse ») ont été consommées juste au-dessus. Il reste un terme direct.
    for w in taxonomy.ambigus():
        rest_n = re.sub(r"(?<![a-z0-9_])" + re.escape(norm(w)) + r"(?![a-z0-9_])", " ", rest_n)
    # Une expression du lexique masquée plus haut (« agents_de_securite ») ne doit pas non plus déclencher un
    # besoin par un motif anglais sans borne de mot : « secur » y trouvait la cybersécurité (mesuré le 2026-12-06).
    rest_n = re.sub(r"\S*_\S*", " ", rest_n)
    first_pos = {}
    for pos, bid in found:
        first_pos[bid] = min(pos, first_pos.get(bid, pos))
    found = sorted(first_pos, key=first_pos.get)
    ordered = found + [b["id"] for b in taxonomy.besoins() if b["id"] not in found]
    by_id = {b["id"]: b for b in taxonomy.besoins()}
    for b in (by_id[i] for i in ordered):
        # l'identifiant tapé tel quel (« securite »), mais pas à l'intérieur d'une expression du lexique
        if (b["id"] in found or re.search(r"(?<![a-z0-9_-])" + re.escape(b["id"]) + r"(?![a-z0-9_-])", masked)
                or b["_rx"].search(rest_n)):  # requête en anglais
            needs.append(b["id"])
            expanded += b.get("termes") or [t for pat in b["en"] for t in _plain_terms(pat)]
    rest = q
    for fr in sorted((k for k in lex if " " in k or "-" in k), key=len, reverse=True):
        if re.search(r"(?<![a-z0-9])" + re.escape(fr) + r"(?![a-z0-9])", rest):
            direct += lex[fr].split()
            rest = re.sub(r"(?<![a-z0-9])" + re.escape(fr) + r"(?![a-z0-9])", " ", rest)
    platforms = []
    for w in re.findall(r"[a-z0-9][a-z0-9+#.]*", rest):
        if w in PLATFORMS:
            techs += PLATFORMS[w]
            platforms.append(w)
        elif w in TECH_WORDS:
            techs.append(TECH_WORDS[w])
        elif w in lex:
            direct += lex[w].split()
        elif w not in STOP and len(w) >= 2:
            direct.append(EXTRA_FR_EN.get(w, w))
    if tech:
        for t in tech:
            techs += PLATFORMS.get(t.lower()) or [TECH_WORDS.get(t.lower(), t)]
            if t.lower() in PLATFORMS:
                platforms.append(t.lower())
    clean = lambda ts: list(dict.fromkeys(t.strip(".-") for t in ts if t.strip(".-")))
    direct = clean(direct)
    # « android » déclenche à la fois la plateforme (techs) et le besoin « mobile » : ce besoin-là ne dit
    # rien du métier demandé, il ne doit pas suffire à rendre un candidat pertinent.
    platform_needs = [n for n in needs if triggers.get(n) and triggers[n] <= set(PLATFORMS)]
    return {"needs": needs, "needs_plateforme": platform_needs, "direct": direct, "terms": clean(direct + expanded),
            "expanded": [t for t in clean(expanded) if t not in direct], "techs": list(dict.fromkeys(techs)),
            "platforms": list(dict.fromkeys(platforms))}


def on_platform(p, platform):
    """Le dépôt se dit-il fait pour cette plateforme ? Topic « android », « android-app »… ou le mot dans sa
    description. Une appli Android écrite en Java a la famille « Java » : le langage seul ne suffit pas."""
    if any(t.lower().startswith(platform) for t in p.get("topics") or []):
        return True
    return bool(re.search(r"(?<![a-z])" + re.escape(platform) + r"(?![a-z])", p.get("description") or "", re.I))


def fts_query(terms):
    """OR des termes ; un terme composé ('self-hosted', 'point-of-sale') devient une expression exacte."""
    parts = []
    for t in terms:
        words = re.sub(r"[^\w]", " ", t).split()
        if len(words) > 1:
            parts.append('"' + " ".join(words) + '"')
        elif words:
            w = words[0]
            parts.append(f'"{w}"*' if len(w) >= 4 else f'"{w}"')
    return " OR ".join(dict.fromkeys(parts))


def load_profile(name):
    if not name:
        return None
    path = Path(name) if name.endswith(".json") else DATA / "profils" / f"{name}.json"
    return json.loads(path.read_text(encoding="utf-8"))


def activity(p, today=None):
    if p.get("archive"):
        return 0.0
    d = p.get("dernier_commit")
    if not d:
        return 0.5
    today = today or dt.date.today()
    age = (today - dt.date.fromisoformat(d[:10])).days
    return 1.0 if age <= 90 else 0.8 if age <= 365 else 0.5 if age <= 730 else 0.2


def popularity(p):
    s = p.get("etoiles")
    return 0.3 if s is None else min(1.0, math.log10(s + 1) / 5)


def stack_fit(p, techs, profile, platforms=()):
    names = {p.get("techno"), p.get("langage"), *p.get("frameworks", [])} - {None, ""}
    if techs:
        # « Flutter » demandé reconnaît la famille « Dart/Flutter » même si le framework n'a pas été repéré à la
        # racine du dépôt (application dans un sous-dossier) : la pénalité TECH_MISMATCH ne doit pas le frapper.
        names |= set((p.get("techno") or "").split("/")) - {""}
        if names & set(techs) or any(on_platform(p, pl) for pl in platforms):
            return 1.0
        return 0.15
    if not profile:
        return 0.5
    if names & set(profile.get("frameworks_preferes", [])):
        s = 1.0
    elif p.get("techno") in profile.get("familles_preferees", []):
        s = 0.85
    elif p.get("techno") in profile.get("familles_acceptables", []):
        s = 0.55
    else:
        s = 0.25
    if p.get("hebergement") == "lourd" and profile.get("budget_hebergement") == "faible":
        s *= 0.4
    return s


def warnings(p, usage, today=None):
    w = []
    if p.get("open_core"):
        w.append(f"open core : dossier(s) {', '.join(p['open_core'])} sous licence différente")
    if p["licence_classe"] == "copyleft-reseau" and usage != "reference":
        w.append("AGPL/OSL : publier le code modifié aux utilisateurs du SaaS")
    if p["licence_classe"] in ("non-libre", "aucune"):
        w.append("pas de produit commercial : lecture seule")
    if p.get("licence") == licenses.MIXED_ID:
        w.append("licence libre et licence non libre dans le même fichier (changement de licence ?) : lire celle du commit visé")
    elif p["licence_classe"] == "inconnue":
        w.append("licence à lire à la main")
    # Archivé ou introuvable : caché par défaut, visible avec --tout. L'alerte doit dire pourquoi ; mesuré le
    # 2026-12-06, un dépôt archivé ne portait que « peu actif », puisque activity() le met à zéro.
    if p.get("archive"):
        w.append(f"archivé : plus maintenu (dernier commit {p.get('dernier_commit') or 'inconnu'})")
    elif p.get("dernier_commit") and activity(p, today) <= 0.5:
        w.append(f"peu actif (dernier commit {p['dernier_commit']})")
    if p.get("disponible") is False:
        w.append("indisponible : dépôt introuvable ou inaccessible")
    if p.get("hebergement") == "lourd":
        w.append("ressources serveur importantes (GPU/cluster)")
    return w


def find(query, usage="noyau", tech=None, tech_strict=False, licence=None, besoin=None, domaine=None, actif_mois=None,
         min_etoiles=None, profile=None, tout=False, limit=10, con=None, today=None):
    own_con = con is None
    con = con or connect()
    try:
        u = understand(query, tech)
        if besoin:
            u["needs"] = list(dict.fromkeys(u["needs"] + besoin))
        hits = {}  # repo -> [projet, score direct, score expansion]
        for slot, terms in ((1, u["direct"]), (2, u["expanded"])):
            q = fts_query(terms)
            if q:
                for p, s in fts_search(con, q):
                    hits.setdefault(p["repo"], [p, 0.0, 0.0])[slot] = s
        if u["needs"]:
            for p in all_projects(con):
                if set(p["besoins"]) & set(u["needs"]) and p["repo"] not in hits:
                    hits[p["repo"]] = [p, 0.0, 0.0]
    finally:
        if own_con:
            con.close()
    max_d = max((h[1] for h in hits.values()), default=0) or 1.0
    max_e = max((h[2] for h in hits.values()), default=0) or 1.0
    core_needs = set(u["needs"]) - set(u.get("needs_plateforme", []))
    results = []
    for p, sd, se in hits.values():
        if not tout:
            if p.get("archive") or p.get("disponible") is False:
                continue
            if usage != "reference" and p["licence_classe"] in ("non-libre", "aucune"):
                continue
        if licence and p["licence_classe"] not in licence and (p.get("licence") or "") not in licence:
            continue
        if domaine and norm(domaine) not in norm(p["domaine"] + " " + p["sous_domaine"]):
            continue
        if besoin and not set(besoin) & set(p["besoins"]):
            continue
        if min_etoiles and (p.get("etoiles") or 0) < min_etoiles:
            continue
        if actif_mois and p.get("dernier_commit"):
            if (today or dt.date.today()) - dt.date.fromisoformat(p["dernier_commit"]) > dt.timedelta(days=30 * actif_mois):
                continue
        sf = stack_fit(p, u["techs"], profile, u.get("platforms", ()))
        if tech_strict and u["techs"] and sf < 1.0:
            continue
        d, e = sd / max_d, se / max_e
        if u["techs"] and core_needs and not core_needs & set(p["besoins"]) and d < DIRECT_MIN:
            continue  # bonne techno, mais rien du métier demandé (jeu, outil de test… pour une requête « budget »)
        if u["needs"]:
            # le premier besoin cité est le besoin principal : il compte double
            w = {n: (2.0 if i == 0 else 1.0) for i, n in enumerate(u["needs"])}
            need = sum(w[n] for n in set(p["besoins"]) & set(w)) / sum(w.values())
            pert = 0.5 * d + 0.2 * e + 0.3 * need
        else:
            pert = 0.8 * d + 0.2 * e
        if usage != "reference" and (p.get("type") == "liste" or p["sous_domaine"] == "Ressources, guides, listes"):
            pert *= 0.5  # une liste de liens n'est pas une base de code
        parts = {
            "pertinence": pert,
            "licence": licenses.fit(p["licence_classe"], usage),
            "activite": activity(p, today),
            "popularite": popularity(p),
            "pile": sf,
            "consensus": 1.0 if len(set(p["sources"]) & CURATED) > 1 else 0.5,  # deux sélections éditoriales
        }
        score = sum(WEIGHTS[k] * v for k, v in parts.items())
        if u["techs"] and sf < 1.0:
            score *= TECH_MISMATCH
        if usage == "noyau" and p["licence_classe"] == "inconnue":
            score *= UNKNOWN_LICENCE_NOYAU
        results.append({"score": round(100 * score, 1), "detail": {k: round(v, 2) for k, v in parts.items()},
                        "alertes": warnings(p, usage, today), "projet": p})
    results.sort(key=lambda r: (-r["score"], r["projet"]["repo"].lower()))
    return {"requete": query, "usage": usage, "compris": u, "resultats": results[:limit], "candidats": len(results)}


def format_text(res):
    labels = {b["id"]: b["label"] for b in taxonomy.besoins()}
    u = res["compris"]
    out = [f"Requête : {res['requete']}  |  usage : {res['usage']}  |  {res['candidats']} candidats",
           f"Compris : besoins={', '.join(u['needs']) or '—'} ; techno={', '.join(u['techs']) or '—'} ; termes={', '.join(u['direct'][:10])}", ""]
    for i, r in enumerate(res["resultats"], 1):
        p = r["projet"]
        stars = f"★{p['etoiles']:,}".replace(",", " ") if p.get("etoiles") is not None else "★?"
        out.append(f"{i:>2}. {p['repo']}  [{r['score']}]  {p.get('licence') or 'sans licence'} ({p['licence_classe']}) · {p['techno']}"
                   f"{' / ' + ', '.join(p['frameworks']) if p['frameworks'] else ''} · {stars} · commit {p.get('dernier_commit') or '?'}")
        out.append(f"    {p['description'][:150]}")
        bs = [labels.get(b, b) for b in p["besoins"] if b in u["needs"]]
        if bs:
            out.append(f"    besoins : {', '.join(bs)}")
        for w in r["alertes"]:
            out.append(f"    ! {w}")
        out.append(f"    {p['url']}")
    return "\n".join(out)


def brief(res, profile=None):
    """Fiche de départ en Markdown, structurée par les 4 questions de direction (voir docs/QUESTIONS.md)."""
    u, rs = res["compris"], res["resultats"]
    top = rs[:3]
    lines = [f"# Fiche de départ : {res['requete']}", "",
             f"Usage visé : **{res['usage']}** · besoins compris : {', '.join(u['needs']) or 'aucun (préciser la requête)'} · "
             f"techno : {', '.join(u['techs']) or 'libre'} · {res['candidats']} candidats examinés.", "",
             "## 1. Que ferait un expert ?", "",
             "Il ne part pas de zéro : il prend le dépôt le plus proche du besoin, vérifie que la licence permet l'usage visé, "
             "lit son modèle de données et son déploiement, puis décide en moins d'une journée. Le score ordonne, il ne prouve pas "
             "la pertinence : classer chaque candidat (répond, voisin, hors sujet) en lisant son dépôt. Candidats :", "",
             "| # | Dépôt | Score | Licence | Techno | Étoiles | Dernier commit | Alertes |", "|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(rs[:5], 1):
        p = r["projet"]
        lines.append(f"| {i} | [{p['repo']}]({p['url']}) | {r['score']} | {p.get('licence') or '—'} | {p['techno']}"
                     f"{' / ' + ', '.join(p['frameworks']) if p['frameworks'] else ''} | {p.get('etoiles') if p.get('etoiles') is not None else '?'} | "
                     f"{p.get('dernier_commit') or '?'} | {'; '.join(r['alertes']) or '—'} |")
    lines += ["", "## 2. De quelle matière brute partir ?", ""]
    for r in top:
        p = r["projet"]
        files = ", ".join(p["deploiement"]) or "aucun fichier de déploiement repéré"
        lines.append(f"- **{p['repo']}** : {p['description'][:160]} Déploiement : {files}. Hébergement : {p['hebergement']}.")
    lines += ["- Le besoin réel du client (qui paie, combien, sur quel canal : WhatsApp, Mobile Money, hors-ligne ?).",
              "- La licence **du commit que vous forkez** (pas celle d'aujourd'hui) et les dossiers à licence séparée.", "",
              "## 3. Quelles autres méthodes appliquer ?", "",
              f"- Relancer avec d'autres mots : {', '.join(u['terms'][:10]) or '—'} ; et avec `--usage reference` pour voir les sources d'inspiration sous licence fermée.",
              "- Ouvrir les forks actifs et les issues récentes des 3 candidats (signal de maintenance réel).",
              "- Prototype de 2 heures sur le n°1 : installer, créer une donnée, mesurer la RAM consommée.",
              "- Chercher aussi hors de ce catalogue (recherche GitHub par topics et par description, modules des grands écosystèmes) : il ne contient pas tout.", "",
              "## 4. Quelle preuve ni l'outil ni vous ne pouvez fournir aujourd'hui ?", "",
              "Que ce choix fera gagner du temps et sera vendu. Seuls l'usage et le client le prouveront. Enregistrez la décision maintenant "
              "et fermez-la à la livraison :", "",
              "```bash", f'python -m aosp journal add --projet "<nom du produit>" --requete "{res["requete"]}" '
              f'--choisi <owner/repo retenu après vérification> --usage {res["usage"]} --raison "<pourquoi>"',
              'python -m aosp journal close <id> --issue adopte --jours-mvp <N> --note "<ce qui a vraiment servi>"', "```"]
    return "\n".join(lines) + "\n"


def main(argv=None, mode="find"):
    import argparse

    utf8_stdio()
    p = argparse.ArgumentParser(prog=f"aosp {mode}", description="Trouver la meilleure référence open source de départ")
    p.add_argument("requete", nargs="+")
    p.add_argument("--usage", choices=["noyau", "pile", "reference"], default="noyau",
                   help="noyau = forker et vendre ; pile = dépendance ; reference = s'inspirer sans copier")
    p.add_argument("--tech", action="append", help="famille ou framework (PHP, Laravel, Python, Flutter…), répétable")
    p.add_argument("--tech-strict", action="store_true", help="exclure les autres technologies")
    p.add_argument("--licence", help="classes ou SPDX séparés par des virgules (permissive,copyleft-faible,MIT…)")
    p.add_argument("--besoin", action="append", help="identifiant de besoin (voir data/besoins.json)")
    p.add_argument("--domaine")
    p.add_argument("--actif", type=int, metavar="MOIS", help="dernier commit de moins de N mois")
    p.add_argument("--min-etoiles", type=int)
    p.add_argument("--profil", help="profil d'équipe (data/profils/<nom>.json), ex. auceps")
    p.add_argument("--tout", action="store_true", help="inclure archivés, indisponibles et non libres")
    p.add_argument("-n", "--limit", type=int, default=10)
    p.add_argument("--json", action="store_true")
    a = p.parse_args(argv)
    try:
        profile = load_profile(a.profil)
    except FileNotFoundError:
        p.error(f"profil introuvable : {a.profil}")
    res = find(" ".join(a.requete), usage=a.usage, tech=a.tech, tech_strict=a.tech_strict,
               licence=set(a.licence.split(",")) if a.licence else None, besoin=a.besoin, domaine=a.domaine,
               actif_mois=a.actif, min_etoiles=a.min_etoiles, profile=profile, tout=a.tout, limit=a.limit)
    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=1))
    elif mode == "brief":
        print(brief(res))
    else:
        print(format_text(res))
    return 0


if __name__ == "__main__":
    sys.exit(main())
