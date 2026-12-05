"""Évaluation sur requêtes de contrôle : la référence attendue sort-elle dans les k premiers ?

Deux jeux : eval/golden.json (écrit à la main) + les références adoptées du journal (preuve d'usage).
Le CI échoue si le taux de réussite descend sous le seuil.
"""
import json
import sys
from pathlib import Path

from .index import connect
from .search import find
from .store import ENRICHMENT, JOURNAL, ROOT, read_jsonl, utf8_stdio

GOLDEN = ROOT / "eval" / "golden.json"


def renames():
    """Ancien nom → nom actuel, d'après l'API GitHub (champ canonical de l'enrichissement). Mesuré le
    2026-12-05 : calcom/cal.com répond calcom/cal.diy, et le catalogue range le projet sous ce nom. Sans
    ce suivi, un renommage comptait comme un raté, y compris pour les références adoptées du journal."""
    return {e["repo"].lower(): e["canonical"].lower() for e in read_jsonl(ENRICHMENT) if e.get("canonical")}


def cases():
    data = json.loads(GOLDEN.read_text(encoding="utf-8"))
    out = list(data["requetes"])
    for r in read_jsonl(JOURNAL):
        if r.get("issue") == "adopte":
            out.append({"requete": r["requete"], "usage": r["usage"], "attendus": [r["choisi"]], "k": 10, "origine": f"journal #{r['id']}"})
    return out, data.get("seuil", 0.8)


def run(verbose=True):
    con = connect()
    try:
        cs, seuil = cases()
        alias = renames()
        ok, rr = 0, 0.0
        lines = []
        for c in cs:
            k = c.get("k", 5)
            res = find(c["requete"], usage=c.get("usage", "noyau"), tech=c.get("tech"), limit=max(k, 20), con=con)
            ranked = [r["projet"]["repo"].lower() for r in res["resultats"]]
            want = [alias.get(w.lower(), w.lower()) for w in c["attendus"]]
            pos = next((i for i, r in enumerate(ranked, 1) if r in want), None)
            hit = pos is not None and pos <= k
            ok += hit
            rr += 1 / pos if pos else 0
            lines.append(f"{'OK ' if hit else 'RATÉ'} {c['requete'][:48]:<48} attendu {c['attendus'][0]:<34} rang {pos or '>20'} (k={k})")
    finally:
        con.close()
    rate = ok / len(cs) if cs else 0
    summary = {"requetes": len(cs), "reussite_a_k": round(rate, 3), "mrr": round(rr / len(cs), 3) if cs else 0, "seuil": seuil}
    if verbose:
        print("\n".join(lines))
        print(json.dumps(summary, ensure_ascii=False))
    return summary


def main(argv=None):
    import argparse

    utf8_stdio()
    p = argparse.ArgumentParser(prog="aosp eval", description="Mesurer la qualité du classement sur les requêtes de contrôle")
    p.parse_args(argv)
    s = run()
    return 0 if s["reussite_a_k"] >= s["seuil"] else 1


if __name__ == "__main__":
    sys.exit(main())
