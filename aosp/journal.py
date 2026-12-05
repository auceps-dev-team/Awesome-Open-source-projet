"""Journal des références : la seule preuve que l'outil sert vraiment vient de l'usage.

Chaque fois que Claude Code (ou un humain) choisit une référence de départ, on l'enregistre ;
à la livraison (ou à l'abandon), on clôt l'entrée avec le temps réel jusqu'au MVP.
Les références adoptées deviennent automatiquement des requêtes de contrôle (voir aosp/evaluate.py).
"""
import datetime as dt
import statistics
import sys

from .store import JOURNAL, append_jsonl, journal_in_repo, read_jsonl, utf8_stdio, write_jsonl


class JournalPublic(ValueError):
    """Le journal nomme des projets clients : on refuse de l'écrire dans le dépôt public."""


def _private():
    if journal_in_repo(JOURNAL):
        raise JournalPublic(f"journal {JOURNAL} rangé dans le dépôt public : il partirait au prochain commit. "
                            "Définissez AOSP_JOURNAL hors du dépôt (défaut : ~/.aosp/references.jsonl).")


def add(projet, requete, choisi, usage="noyau", raison="", alternatives=None, auteur="claude-code"):
    _private()
    rows = read_jsonl(JOURNAL)
    entry = {"id": max((r["id"] for r in rows), default=0) + 1, "date": dt.date.today().isoformat(), "projet": projet,
             "requete": requete, "choisi": choisi, "usage": usage, "raison": raison, "alternatives": alternatives or [],
             "auteur": auteur, "issue": None, "jours_mvp": None, "note": None, "clos_le": None}
    append_jsonl(JOURNAL, [entry])
    return entry


def close(entry_id, issue, jours_mvp=None, note=""):
    _private()
    rows = read_jsonl(JOURNAL)
    for r in rows:
        if r["id"] == entry_id:
            r.update(issue=issue, jours_mvp=jours_mvp, note=note, clos_le=dt.date.today().isoformat())
            write_jsonl(JOURNAL, rows)
            return r
    raise KeyError(entry_id)


def stats():
    rows = read_jsonl(JOURNAL)
    closed = [r for r in rows if r["issue"]]
    adopted = [r for r in closed if r["issue"] == "adopte"]
    days = [r["jours_mvp"] for r in adopted if r.get("jours_mvp") is not None]
    return {"decisions": len(rows), "closes": len(closed), "adoptees": len(adopted),
            "taux_adoption": round(len(adopted) / len(closed), 2) if closed else None,
            "jours_mvp_median": statistics.median(days) if days else None,
            "ouvertes": [f"#{r['id']} {r['projet']} → {r['choisi']}" for r in rows if not r["issue"]]}


def main(argv=None):
    import argparse
    import json

    utf8_stdio()
    p = argparse.ArgumentParser(prog="aosp journal")
    sub = p.add_subparsers(dest="cmd", required=True)
    a_ = sub.add_parser("add")
    a_.add_argument("--projet", required=True)
    a_.add_argument("--requete", required=True)
    a_.add_argument("--choisi", required=True, help="owner/repo retenu")
    a_.add_argument("--usage", default="noyau", choices=["noyau", "pile", "reference"])
    a_.add_argument("--raison", default="")
    a_.add_argument("--alternative", action="append", default=[])
    a_.add_argument("--auteur", default="claude-code")
    c_ = sub.add_parser("close")
    c_.add_argument("id", type=int)
    c_.add_argument("--issue", required=True, choices=["adopte", "abandonne", "remplace"])
    c_.add_argument("--jours-mvp", type=int)
    c_.add_argument("--note", default="")
    sub.add_parser("stats")
    a = p.parse_args(argv)
    try:
        if a.cmd == "add":
            r = add(a.projet, a.requete, a.choisi, a.usage, a.raison, a.alternative, a.auteur)
        elif a.cmd == "close":
            r = close(a.id, a.issue, a.jours_mvp, a.note)
        else:
            r = stats()
    except JournalPublic as e:
        p.error(str(e))
    print(json.dumps(r, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
