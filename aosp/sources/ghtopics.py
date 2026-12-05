"""github-topics : dépôts trouvés par l'API de recherche GitHub, à partir des topics choisis besoin par besoin.

Les deux sites suivis penchent vers l'IA et les outils de développeurs ; les logiciels métier y sont rares
(14 projets pour « caisse et stock » le 2026-12-05). Cette source comble ce manque de façon contrôlée :
  - les topics sont écrits à la main dans data/besoins.json (champ « topics_github »), en évitant les topics
    ambigus (« pos » désigne aussi l'étiquetage grammatical, « survey » les revues de littérature) et ceux que
    dominent les bibliothèques pour développeurs quand le besoin est un logiciel fini (« form-builder » :
    react-hook-form, formily, simple_form… 15 dépôts sur 20, relevé le 2026-12-05) ;
  - seuls entrent les dépôts d'au moins MIN_STARS étoiles, avec un commit de moins de ACTIVE_MONTHS mois,
    ni archivés ni forks, et au plus PER_TOPIC par topic (les plus étoilés). MIN_STARS remplace le tri éditorial
    que cette source n'a pas : c'est le 5e centile des étoiles des dépôts retenus par les sélections
    (514, mesuré le 2026-12-05 sur 4 699 dépôts). Au seuil de 100, la source ajoutait surtout des projets
    d'étude et des démos (médiane 320 étoiles, contre 6 045 pour les sélections) qui passaient devant les
    références établies ; le prix du seuil : un besoin rare (mobile money) peut n'y gagner aucun dépôt ;
  - chaque fiche garde le besoin qui l'a fait entrer (« besoins »), puisqu'un topic comme « point-of-sale »
    n'est pas écrit comme les motifs de la description (« point of sale »).
Ce n'est pas une sélection éditoriale : ces dépôts ne comptent pas pour le « consensus » entre sources.
Jeton requis (GITHUB_TOKEN) ; sans jeton, la source est sautée.
"""
import datetime as dt
import json
import os
import time
import urllib.parse
import urllib.request

NAME = "github-topics"
KEY_BY_REPO = True
CURATED = False
MIN_STARS = 500
ACTIVE_MONTHS = 18
PER_TOPIC = 50
API = "https://api.github.com/search/repositories"
DELAY = 2.5  # l'API de recherche autorise 30 requêtes par minute avec un jeton


def topics_by_need():
    from .. import taxonomy

    return [(b["id"], t) for b in taxonomy.besoins() for t in b.get("topics_github", [])]


def query(topic, today=None):
    since = (today or dt.date.today()) - dt.timedelta(days=30 * ACTIVE_MONTHS)
    return f"topic:{topic} stars:>={MIN_STARS} pushed:>={since.isoformat()} archived:false fork:false"


def parse_search(payload, topic, need, today=None):
    items = []
    for r in payload.get("items", []):
        items.append({
            "source": NAME,
            "repo": r["full_name"],
            "title": "",
            "description": (r.get("description") or "").strip(),
            "tags": [],
            "category": "",
            "language": r.get("language") or "",
            "stars": r.get("stargazers_count"),
            "selected_at": (today or dt.date.today()).isoformat(),
            "source_url": f"https://github.com/topics/{topic}",
            "views": None,
            "besoins": [need],
        })
    return items


def collect(log=print, token=None, today=None, opener=urllib.request.urlopen):
    token = token or os.environ.get("GITHUB_TOKEN")
    if not token:
        log(f"{NAME} : GITHUB_TOKEN absent, source sautée")
        return []
    from ..fetch import USER_AGENT

    items, last, failed = [], 0.0, []
    pairs = topics_by_need()
    for need, topic in pairs:
        url = API + "?" + urllib.parse.urlencode({"q": query(topic, today), "sort": "stars", "order": "desc", "per_page": PER_TOPIC})
        req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
                                                   "User-Agent": USER_AGENT})
        payload, error = None, None
        for attempt in (1, 2):  # une nouvelle tentative : mesuré le 2026-12-05, un délai dépassé isolé
            wait = DELAY * attempt - (time.time() - last)
            if wait > 0:
                time.sleep(wait)
            try:
                with opener(req, timeout=30) as r:
                    payload = json.loads(r.read().decode("utf-8"))
                break
            except (OSError, ValueError) as e:  # réseau, HTTP (URLError), délai, réponse tronquée
                error = e
            finally:
                last = time.time()
        if payload is None:
            failed.append(topic)
            log(f"{NAME} topic:{topic} ({need}) : sauté après deux essais ({repr(error)[:120]})")
            continue
        found = parse_search(payload, topic, need, today)
        log(f"{NAME} topic:{topic} ({need}) : {len(found)} dépôts sur {payload.get('total_count')}")
        items += found
    if pairs and len(failed) > len(pairs) // 2:
        raise RuntimeError(f"{NAME} : {len(failed)} topics sur {len(pairs)} illisibles ({', '.join(failed[:5])})")
    return items
