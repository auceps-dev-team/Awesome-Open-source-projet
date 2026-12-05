"""Lecture / écriture des fichiers de données (JSON Lines, triés, diff-friendly)."""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
RAW = DATA / "raw"
PROJECTS = DATA / "projects.jsonl"
ENRICHMENT = DATA / "enrichment.jsonl"
INDEX = DATA / "index.sqlite"
# Journal privé : il nomme les projets du client, il ne doit jamais partir avec ce dépôt public.
# Par défaut hors du dépôt ; AOSP_JOURNAL peut pointer vers un dépôt d'équipe privé.
JOURNAL = Path(os.environ.get("AOSP_JOURNAL") or Path.home() / ".aosp" / "references.jsonl").expanduser()


def journal_in_repo(path=None):
    """Vrai si le journal est rangé dans ce dépôt (et risque donc d'être publié au prochain commit)."""
    path = Path(path or JOURNAL).resolve()
    return ROOT == path or ROOT in path.parents


def utf8_stdio():
    """Force l'UTF-8 sur stdout/stderr (évite UnicodeEncodeError sous Windows cp1252)."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure") and (stream.encoding or "").lower().replace("-", "") != "utf8":
            stream.reconfigure(encoding="utf-8", errors="replace")


def read_jsonl(path):
    path = Path(path)
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def write_jsonl(path, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n")
    tmp.replace(path)


def append_jsonl(path, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n")


def raw_path(source_name):
    return RAW / (source_name.split(".")[0] + ".jsonl")
