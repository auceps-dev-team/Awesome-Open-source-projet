"""Index SQLite FTS5 (bibliothèque standard). Reconstruit automatiquement si projects.jsonl est plus récent."""
import json
import re
import sqlite3

from . import taxonomy
from .store import INDEX, PROJECTS, read_jsonl

COLS = ["nom", "description", "titre", "topics", "categories", "besoins", "techno", "domaine"]
WEIGHTS = [4.0, 2.0, 1.5, 2.0, 1.0, 1.5, 0.5, 0.5]


def _doc(p):
    labels = {b["id"]: b["label"] for b in taxonomy.besoins()}
    return {
        "nom": re.sub(r"[/_.-]+", " ", p["repo"]),
        "description": p["description"],
        "titre": p.get("titre_source") or "",
        "topics": " ".join(t.replace("-", " ") for t in p.get("topics") or []),
        "categories": " ".join(p.get("categories_source") or []),
        "besoins": " ".join(f"{b} {labels.get(b, '')}" for b in p.get("besoins") or []),
        "techno": " ".join([p.get("techno") or "", p.get("langage") or "", *p.get("frameworks", [])]),
        "domaine": f"{p['domaine']} {p['sous_domaine']}",
    }


def build_index(projects=None, path=INDEX):
    projects = projects if projects is not None else read_jsonl(PROJECTS)
    if path.exists():
        path.unlink()
    con = sqlite3.connect(path)
    try:
        con.execute(f"CREATE VIRTUAL TABLE fts USING fts5({', '.join(COLS)}, tokenize='porter unicode61 remove_diacritics 2')")
        con.execute("CREATE TABLE projects (rowid INTEGER PRIMARY KEY, repo TEXT UNIQUE, data TEXT)")
        for i, p in enumerate(projects, 1):
            d = _doc(p)
            con.execute(f"INSERT INTO fts(rowid, {', '.join(COLS)}) VALUES (?, {', '.join('?' * len(COLS))})", (i, *[d[c] for c in COLS]))
            con.execute("INSERT INTO projects VALUES (?, ?, ?)", (i, p["repo"], json.dumps(p, ensure_ascii=False)))
        con.commit()
    finally:
        con.close()
    return path


def connect():
    if not INDEX.exists() or (PROJECTS.exists() and PROJECTS.stat().st_mtime > INDEX.stat().st_mtime):
        build_index()
    return sqlite3.connect(INDEX)


def search(con, fts_query, limit=300):
    sql = (f"SELECT p.data, bm25(fts, {', '.join(map(str, WEIGHTS))}) AS s FROM fts JOIN projects p ON p.rowid = fts.rowid "
           f"WHERE fts MATCH ? ORDER BY s LIMIT ?")
    return [(json.loads(d), -s) for d, s in con.execute(sql, (fts_query, limit))]


def all_projects(con):
    return [json.loads(d) for (d,) in con.execute("SELECT data FROM projects")]
