"""Licences : identification SPDX à partir du texte, puis verdict d'usage.

Trois usages possibles d'un dépôt (vocabulaire du projet) :
  - noyau     : on forke et on vend un produit construit dessus (SaaS ou installé chez le client) ;
  - pile      : on l'utilise comme dépendance / brique technique ;
  - reference : on le lit pour s'inspirer (architecture, modèle de données) sans copier de code.

Ce module n'est pas un avis juridique : il trie et signale. Un humain vérifie la licence
du commit exact avant tout fork commercial (voir CLAUDE.md, étape « preuve »).
"""
import hashlib
import re
from pathlib import Path


def _fingerprint(data):
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()[:12]


# Empreinte de ce module, enregistrée avec chaque licence lue (aosp/enrich.py) : une fiche lue par une autre
# version de la détection est relue. Mesuré le 2026-12-06 : 4 139 fiches lues avant l'arrivée des règles
# « vente interdite » et Markdown n'avaient jamais été relues ; l'une d'elles restait « MIT » au catalogue
# alors que son fichier annonçait une licence non libre. Toute modification de ce fichier déclenche donc
# la relecture des fiches qui ont un fichier de licence (≈ 5 min avec 16 processus).
DETECTOR = _fingerprint(Path(__file__).read_bytes())

# (spdx, motif) — ordre important : les plus spécifiques d'abord.
_RULES = [
    ("Elastic-2.0", r"elastic license 2\.0|elastic license version 2"),
    ("BUSL-1.1", r"business source license"),
    ("SSPL-1.0", r"server side public license"),
    ("SUL-1.0", r"sustainable use license"),
    ("FSL-1.1", r"functional source license"),
    ("PolyForm", r"polyform"),
    ("Commons-Clause", r"commons clause"),
    ("AGPL-3.0", r"gnu affero general public license"),
    ("LGPL-3.0", r"gnu lesser general public license\s+version 3"),
    ("LGPL-2.1", r"gnu lesser general public license|gnu library general public license"),
    # Titre (« GNU General Public License, version 3 ») ou notice (« … as published by the Free Software
    # Foundation, either version 3 of the License »), seule forme de nombreux fichiers LICENSE maison.
    ("GPL-3.0", r"gnu general public license,?\s+(version 3|v3)|gnu general public license (\(gpl\) )?as published by the free software foundation[,;]?\s+(either )?version 3"),
    ("GPL-2.0", r"gnu general public license,?\s+(version 2|v2)|gnu general public license (\(gpl\) )?as published by the free software foundation[,;]?\s+(either )?version 2"),
    ("MPL-2.0", r"mozilla public license,? (version )?2\.0"),
    ("EPL-2.0", r"eclipse public license"),
    ("EUPL-1.2", r"european union public licen[cs]e"),
    ("OSL-3.0", r"open software license"),
    ("Apache-2.0", r"apache license,?\s+version 2\.0|apache license\s+version 2\.0|apache-2\.0"),
    ("MIT", r"\bmit license\b|permission is hereby granted, free of charge"),
    ("BSD-3-Clause", r"redistribution and use in source and binary forms[\s\S]{0,900}neither the name"),
    ("BSD-2-Clause", r"redistribution and use in source and binary forms"),
    ("MS-PL", r"microsoft public license"),
    ("PostgreSQL", r"postgresql license|permission to use, copy, modify, and distribute this software and its documentation for any purpose, without fee, and without a written agreement"),
    ("0BSD", r"zero-clause bsd|permission to use, copy, modify, and/or distribute this software for any purpose with or without fee is hereby granted\.\s+the software is provided"),
    ("ISC", r"\bisc license\b|permission to use, copy, modify, and/or distribute this software for any purpose"),
    ("Unlicense", r"this is free and unencumbered software released into the public domain"),
    ("CC0-1.0", r"cc0 1\.0|creative commons zero|cc0-1\.0"),
    ("CC-BY-NC", r"creative commons attribution-noncommercial|cc by-nc|cc-by-nc"),
    ("CC-BY-SA", r"creative commons attribution-sharealike|cc by-sa|cc-by-sa"),
    ("CC-BY", r"creative commons attribution|cc by \d|cc-by-\d"),
    ("Zlib", r"zlib license|this software is provided 'as-is', without any express or implied"),
    ("BSL-1.0", r"boost software license"),
    ("WTFPL", r"do what the fuck you want"),
]
_RULES = [(spdx, re.compile(p, re.I)) for spdx, p in _RULES]
_SPDX_ID = re.compile(r"(?:spdx-license-identifier:\s*|^\s*)((?:A|L)?GPL-[23]\.0(?:-only|-or-later|\+)?|MIT|Apache-2\.0|MPL-2\.0|BSD-[23]-Clause|ISC)\b", re.I | re.M)


# Clause ajoutée à une licence libre qui interdit la vente ou l'usage commercial (licence « maison »).
# Contrôlé le 2026-12-05 sur les 33 textes de licence que GitHub connaît (gh api licenses) : aucun ne
# déclenche ces motifs. Les tournures voisines des licences standard sont volontairement hors d'atteinte :
# « without specific prior written permission » (BSD-3, ne vise que l'usage du nom des auteurs) et
# « you may not impose a license fee » (GPL-3).
NO_SALE = re.compile(
    r"\b(may|must|shall|can) ?not\s+(be\s+)?(sell|sold|resell|re-sell|monetiz|use[^.]{0,40}\bcommercial)"
    r"|\bnot\s+(be\s+)?(permitted|allowed)\s+to\s+(sell|resell|monetiz|use[^.]{0,40}\bcommercial)"
    r"|\b(selling|resale|reselling|monetization|commercial (use|usage|purposes?|distribution))[^.]{0,60}\b(is|are)\s+(strictly\s+)?(prohibited|forbidden|not (permitted|allowed))"
    r"|\b(prohibited|forbidden)\s+to\s+(sell|resell|monetiz)"
    r"|\bnon[- ]?commercial\s+(use|purposes?)\s+only\b"
    # « … used solely for non-commercial purposes are NOT required to be licensed under the GPL » : une dispense,
    # pas une interdiction (exception de greffons d'une GPL-3, relevée le 2026-12-06)
    r"|\b(for|under)\s+(private,\s+)?non[- ]?commercial\s+(use|purposes?)\b(?![^.]{0,30}\b(is|are)\s+not\s+required)"
    r"|\bnon[- ]?commercial\s+(source\s+)?licen[cs]e\b|\bpersonal\s+use\s+only\b",
    re.I)
# Logiciel fermé présenté comme tel dès le titre du fichier (les 300 premiers caractères seulement : la GPL
# parle plus bas de « proprietary programs »).
PROPRIETARY = re.compile(r"\bproprietary\s+(software|licen[cs]e)\b|\bend[- ]user\s+licen[cs]e\s+agreement\b|\(eula\)", re.I)
PROPRIETARY_ID = "LicenseRef-Proprietary"


def _plain(text):
    return re.sub(r"[*_`]+", "", text or "")


def restricts_sale(text):
    """Vrai si le texte ajoute une interdiction de vendre ou d'exploiter commercialement (Markdown retiré)."""
    return bool(NO_SALE.search(_plain(text)))


def _normalize_id(s):
    s = s.upper().replace("-ONLY", "").replace("-OR-LATER", "").replace("+", "")
    return {"MIT": "MIT", "ISC": "ISC", "APACHE-2.0": "Apache-2.0", "MPL-2.0": "MPL-2.0", "BSD-2-CLAUSE": "BSD-2-Clause",
            "BSD-3-CLAUSE": "BSD-3-Clause"}.get(s, s)

NO_SALE_ID = "LicenseRef-NoSale"  # licence maison avec interdiction de vente (voir NO_SALE)
# Licence libre citée d'abord, licence non libre citée ensuite : avis de changement de licence (« les commits
# jusqu'à X restent sous MIT, les suivants sont sous Sustainable Use License »), ou double licence. Mesuré le
# 2026-12-06 : un tel fichier sortait « MIT », la première licence citée, alors que le code actuel n'est plus libre.
# Le sens du changement ne se lit pas automatiquement : la classe reste « inconnue », à lire à la main.
MIXED_ID = "LicenseRef-Mixed"

PERMISSIVE = {"MIT", "MIT-0", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "BSD-3-Clause-Clear", "BSD-4-Clause", "ISC", "0BSD", "Unlicense",
              "CC0-1.0", "CC-BY", "Zlib", "BSL-1.0", "WTFPL", "PostgreSQL", "MS-PL", "UPL-1.0", "NCSA", "AFL-3.0", "ECL-2.0",
              "MulanPSL-2.0", "Python-2.0", "PSF-2.0", "X11", "Vim"}
WEAK_COPYLEFT = {"LGPL-2.1", "LGPL-3.0", "MPL-2.0", "EPL-1.0", "EPL-2.0", "Artistic-2.0", "LPPL-1.3c", "OFL-1.1", "MS-RL", "CDDL-1.0"}
COPYLEFT = {"GPL-2.0", "GPL-3.0", "CC-BY-SA", "CECILL-2.1"}
NETWORK_COPYLEFT = {"AGPL-3.0", "OSL-3.0", "EUPL-1.2"}
NOT_OPEN = {"Elastic-2.0", "BUSL-1.1", "SSPL-1.0", "SUL-1.0", "FSL-1.1", "PolyForm", "Commons-Clause", "CC-BY-NC", "CC-BY-ND", NO_SALE_ID,
            "LicenseRef-Proprietary"}


def _family(spdx):
    """Identifiant ramené à sa famille quand la version ne change pas la classe : CC-BY-SA-4.0 → CC-BY-SA,
    CC-BY-NC-ND-4.0 → CC-BY-NC, GPL-3.0-or-later → GPL-3.0, OFL-1.1-RFN → OFL-1.1."""
    s = spdx.removesuffix("-only").removesuffix("-or-later").rstrip("+")
    if s.upper().startswith("CC-BY"):
        u = s.upper()
        return "CC-BY-NC" if "-NC" in u else "CC-BY-ND" if "-ND" in u else "CC-BY-SA" if "-SA" in u else "CC-BY"
    return {"OFL-1.1-RFN": "OFL-1.1", "OFL-1.1-no-RFN": "OFL-1.1", "MulanPSL-2.0": "MulanPSL-2.0"}.get(s, s)

CLASS_LABEL = {
    "permissive": "Permissive : fork commercial et SaaS possibles (garder la notice).",
    "copyleft-faible": "Copyleft faible : SaaS possible ; modifications des fichiers de la bibliothèque à publier si distribuées.",
    "copyleft": "Copyleft (GPL) : SaaS possible ; toute distribution du logiciel impose les sources.",
    "copyleft-reseau": "Copyleft réseau (AGPL/OSL/EUPL) : en SaaS, publier le code modifié aux utilisateurs.",
    "non-libre": "Source disponible mais pas libre : pas de produit commercial sans accord de l'éditeur.",
    "aucune": "Aucune licence : tous droits réservés, lecture seule (référence).",
    "inconnue": "Licence non reconnue automatiquement : lire le fichier.",
}


def detect_spdx(text):
    """Retourne l'identifiant SPDX le plus probable, 'NOASSERTION' si texte présent mais non reconnu, None si vide."""
    if not text or not text.strip():
        return None
    # Markdown retiré (soulignement === ou --- d'un titre, # et > en début de ligne, *, _, `), lignes gardées :
    # mesuré le 2026-12-05, un Apache 2.0 mis en Markdown (« Apache License / ===== / _Version 2.0_ ») sortait
    # NOASSERTION. Les tirets dans le texte restent (« apache-2.0 », « non-commercial »).
    raw = re.sub(r"^[ \t]*[=-]{3,}[ \t]*$|^[ \t]*[#>]+|[*_`]+", " ", text[:8000], flags=re.M)
    head = re.sub(r"\s+", " ", raw)  # un retour à la ligne au milieu d'un titre ou d'une notice ne doit rien changer
    # Le titre d'une licence vient en premier ; les autres licences ne sont souvent que citées plus bas
    # (la GPL-3 cite l'AGPL, la GPL-2 cite la « Library GPL »). On retient donc la correspondance la plus précoce,
    # l'ordre de _RULES départageant les égalités (BSD-3 avant BSD-2…).
    found, best = None, None
    for order, (spdx, rx) in enumerate(_RULES):
        m = rx.search(head)
        if m and (best is None or m.start() < best):
            found, best = spdx, m.start()
    if not found:
        m = _SPDX_ID.search(raw)  # texte brut : l'identifiant seul sur sa ligne a besoin des débuts de ligne
        if m:
            found = _normalize_id(m.group(1))
    if found and found != "Commons-Clause" and re.search(r"commons clause", head, re.I):
        return "Commons-Clause"
    if classify(found) == "non-libre":
        return found
    if PROPRIETARY.search(_plain(head)[:300]):
        # « sous Apache 2.0 ou AGPL, et sous licence propriétaire pour les fonctions entreprise » : open core,
        # pas un logiciel fermé (relevé le 2026-12-06) ; seul un fichier sans licence libre reconnue est fermé
        return MIXED_ID if found else PROPRIETARY_ID
    if restricts_sale(head):
        return NO_SALE_ID  # GPL + « vous ne pouvez pas vendre » n'est plus une licence libre
    # une interdiction explicite (ci-dessus) l'emporte : elle classe non libre ; ici, rien ne tranche
    if found and any(classify(spdx) == "non-libre" and rx.search(head) for spdx, rx in _RULES):
        return MIXED_ID
    return found or "NOASSERTION"


def classify(spdx):
    if spdx is None or spdx == "":
        return "aucune"
    spdx = _family(spdx)
    if spdx in PERMISSIVE:
        return "permissive"
    if spdx in WEAK_COPYLEFT:
        return "copyleft-faible"
    if spdx in COPYLEFT:
        return "copyleft"
    if spdx in NETWORK_COPYLEFT:
        return "copyleft-reseau"
    if spdx in NOT_OPEN:
        return "non-libre"
    return "inconnue"  # dont MIXED_ID : licence libre et licence non libre dans le même fichier


# Adéquation 0..1 d'une classe de licence pour un usage donné.
FIT = {
    # « inconnue » : la plupart des licences restées non reconnues limitent l'usage commercial (mesuré le
    # 2026-12-05 sur 130 fichiers) ; en noyau, elle ne vaut rien tant qu'un humain ne l'a pas lue.
    "noyau":     {"permissive": 1.0, "copyleft-faible": 0.85, "copyleft": 0.6, "copyleft-reseau": 0.45, "inconnue": 0.0, "non-libre": 0.0, "aucune": 0.0},
    "pile":      {"permissive": 1.0, "copyleft-faible": 0.9, "copyleft": 0.55, "copyleft-reseau": 0.4, "inconnue": 0.1, "non-libre": 0.05, "aucune": 0.0},
    "reference": {"permissive": 1.0, "copyleft-faible": 1.0, "copyleft": 1.0, "copyleft-reseau": 1.0, "inconnue": 0.9, "non-libre": 0.8, "aucune": 0.6},
}


def fit(license_class, usage="noyau"):
    return FIT.get(usage, FIT["noyau"]).get(license_class or "inconnue", 0.2)


def open_core_flags(files):
    """Signale les dossiers « enterprise » typiques de l'open core (licence différente à l'intérieur)."""
    names = {f.lower().rstrip("/") for f in files or []}
    return sorted(n for n in names if n in {"ee", "enterprise", "commercial", "premium", "pro"})
