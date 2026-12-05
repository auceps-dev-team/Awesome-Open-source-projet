"""Licences : identification SPDX à partir du texte, puis verdict d'usage.

Trois usages possibles d'un dépôt (vocabulaire du projet) :
  - noyau     : on forke et on vend un produit construit dessus (SaaS ou installé chez le client) ;
  - pile      : on l'utilise comme dépendance / brique technique ;
  - reference : on le lit pour s'inspirer (architecture, modèle de données) sans copier de code.

Ce module n'est pas un avis juridique : il trie et signale. Un humain vérifie la licence
du commit exact avant tout fork commercial (voir CLAUDE.md, étape « preuve »).
"""
import re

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
    ("GPL-3.0", r"gnu general public license,?\s+version 3"),
    ("GPL-2.0", r"gnu general public license,?\s+version 2"),
    ("MPL-2.0", r"mozilla public license,? (version )?2\.0"),
    ("EPL-2.0", r"eclipse public license"),
    ("EUPL-1.2", r"european union public licen[cs]e"),
    ("OSL-3.0", r"open software license"),
    ("Apache-2.0", r"apache license,?\s+version 2\.0|apache license\s+version 2\.0|apache-2\.0"),
    ("MIT", r"\bmit license\b|permission is hereby granted, free of charge"),
    ("BSD-3-Clause", r"redistribution and use in source and binary forms[\s\S]{0,900}neither the name"),
    ("BSD-2-Clause", r"redistribution and use in source and binary forms"),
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


def _normalize_id(s):
    s = s.upper().replace("-ONLY", "").replace("-OR-LATER", "").replace("+", "")
    return {"MIT": "MIT", "ISC": "ISC", "APACHE-2.0": "Apache-2.0", "MPL-2.0": "MPL-2.0", "BSD-2-CLAUSE": "BSD-2-Clause",
            "BSD-3-CLAUSE": "BSD-3-Clause"}.get(s, s)

PERMISSIVE = {"MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "ISC", "0BSD", "Unlicense", "CC0-1.0", "Zlib", "BSL-1.0", "WTFPL"}
WEAK_COPYLEFT = {"LGPL-2.1", "LGPL-3.0", "MPL-2.0", "EPL-2.0"}
COPYLEFT = {"GPL-2.0", "GPL-3.0", "CC-BY-SA"}
NETWORK_COPYLEFT = {"AGPL-3.0", "OSL-3.0", "EUPL-1.2"}
NOT_OPEN = {"Elastic-2.0", "BUSL-1.1", "SSPL-1.0", "SUL-1.0", "FSL-1.1", "PolyForm", "Commons-Clause", "CC-BY-NC"}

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
    head = text[:8000]
    # Le titre d'une licence vient en premier ; les autres licences ne sont souvent que citées plus bas
    # (la GPL-3 cite l'AGPL, la GPL-2 cite la « Library GPL »). On retient donc la correspondance la plus précoce,
    # l'ordre de _RULES départageant les égalités (BSD-3 avant BSD-2…).
    found, best = None, None
    for order, (spdx, rx) in enumerate(_RULES):
        m = rx.search(head)
        if m and (best is None or m.start() < best):
            found, best = spdx, m.start()
    if not found:
        m = _SPDX_ID.search(head)
        if m:
            found = _normalize_id(m.group(1))
    if found and found != "Commons-Clause" and re.search(r"commons clause", head, re.I):
        return "Commons-Clause"
    return found or "NOASSERTION"


def classify(spdx):
    if spdx is None or spdx == "":
        return "aucune"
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
    return "inconnue"


# Adéquation 0..1 d'une classe de licence pour un usage donné.
FIT = {
    "noyau":     {"permissive": 1.0, "copyleft-faible": 0.85, "copyleft": 0.6, "copyleft-reseau": 0.45, "inconnue": 0.2, "non-libre": 0.0, "aucune": 0.0},
    "pile":      {"permissive": 1.0, "copyleft-faible": 0.9, "copyleft": 0.55, "copyleft-reseau": 0.4, "inconnue": 0.2, "non-libre": 0.05, "aucune": 0.0},
    "reference": {"permissive": 1.0, "copyleft-faible": 1.0, "copyleft": 1.0, "copyleft-reseau": 1.0, "inconnue": 0.9, "non-libre": 0.8, "aucune": 0.6},
}


def fit(license_class, usage="noyau"):
    return FIT.get(usage, FIT["noyau"]).get(license_class or "inconnue", 0.2)


def open_core_flags(files):
    """Signale les dossiers « enterprise » typiques de l'open core (licence différente à l'intérieur)."""
    names = {f.lower().rstrip("/") for f in files or []}
    return sorted(n for n in names if n in {"ee", "enterprise", "commercial", "premium", "pro"})
