"""Enrichissement des dépôts : licence, dernier commit, fichiers racine, étoiles, topics, archivage.

Deux moteurs, cumulables :
  --git     sans jeton : clone superficiel sans blobs (≈1 s/dépôt) → dernier commit, fichiers racine, texte de licence.
  --github  avec GITHUB_TOKEN : API GraphQL par lots de 40 → étoiles, topics, archivé, langage, licence SPDX.
Les résultats sont fusionnés par dépôt dans data/enrichment.jsonl.
"""
import concurrent.futures as cf
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request

from .licenses import DETECTOR, detect_spdx
from .store import ENRICHMENT, PROJECTS, read_jsonl, utf8_stdio, write_jsonl

LICENSE_FILE = re.compile(r"^(licen[cs]e|copying|unlicense)([.-][\w.-]+)?$", re.I)
MAX_FILES = 120


def _now():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _git(args, cwd=None, timeout=90):
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
    # UTF-8 imposé : sous Windows, text=True décode en cp1252 et un guillemet typographique (octet 0x9d)
    # faisait échouer la lecture du LICENSE sans erreur visible (constaté le 2026-12-05 sur un dépôt du catalogue).
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, encoding="utf-8", errors="replace", timeout=timeout, env=env)


def enrich_git(repo):
    tmp = tempfile.mkdtemp(prefix="aosp-")
    out = {"repo": repo, "git_checked_at": _now()}
    try:
        d = os.path.join(tmp, "r")
        p = _git(["clone", "-q", "--depth", "1", "--filter=blob:none", "--no-checkout", f"https://github.com/{repo}", d])
        if p.returncode:
            msg = (p.stderr.strip().splitlines() or ["?"])[-1]
            out["git_error"] = "introuvable" if "not found" in msg.lower() else msg[:160]
            return out
        out["last_commit"] = _git(["log", "-1", "--format=%cI"], d).stdout.strip()
        files = [f for f in _git(["ls-tree", "--name-only", "HEAD"], d).stdout.splitlines() if f]
        out["files"] = files[:MAX_FILES]
        lic = sorted((f for f in files if LICENSE_FILE.match(f)), key=len)
        out["license_detector"] = DETECTOR
        if lic:
            text = _git(["show", "HEAD:" + lic[0]], d, 60).stdout
            out["license_file"] = lic[0]
            out["license_text_spdx"] = detect_spdx(text)
        else:
            out["license_file"] = None
            out["license_text_spdx"] = None
    except Exception as e:  # réseau, délai…
        out["git_error"] = repr(e)[:160]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return out


GQL_FIELDS = """
  nameWithOwner stargazerCount forkCount isArchived isFork pushedAt description homepageUrl
  primaryLanguage { name } licenseInfo { spdxId }
  repositoryTopics(first: 20) { nodes { topic { name } } }
"""


def enrich_github_batch(repos, token):
    parts = []
    for i, r in enumerate(repos):
        owner, name = r.split("/", 1)
        parts.append(f'r{i}: repository(owner: {json.dumps(owner)}, name: {json.dumps(name)}) {{ {GQL_FIELDS} }}')
    q = "query {" + "\n".join(parts) + "}"
    req = urllib.request.Request("https://api.github.com/graphql", data=json.dumps({"query": q}).encode(),
                                 headers={"Authorization": f"bearer {token}", "User-Agent": "Awesome-Open-source-projet"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        payload = json.loads(resp.read())
    out = []
    for i, r in enumerate(repos):
        node = (payload.get("data") or {}).get(f"r{i}")
        if not node:
            out.append({"repo": r, "github_checked_at": _now(), "github_error": "introuvable ou inaccessible"})
            continue
        out.append({
            "repo": r, "github_checked_at": _now(), "canonical": node["nameWithOwner"],
            "stars": node["stargazerCount"], "forks": node["forkCount"], "archived": node["isArchived"], "is_fork": node["isFork"],
            "pushed_at": node["pushedAt"], "gh_description": node["description"], "homepage": node["homepageUrl"],
            "language": (node.get("primaryLanguage") or {}).get("name"),
            "license_api_spdx": (node.get("licenseInfo") or {}).get("spdxId"),
            "topics": [n["topic"]["name"] for n in node["repositoryTopics"]["nodes"]],
        })
    return out


def _merge(existing, updates):
    by = {e["repo"].lower(): e for e in existing}
    for u in updates:
        cur = by.setdefault(u["repo"].lower(), {"repo": u["repo"]})
        if "git_checked_at" in u:
            cur.pop("git_error", None)
        if "github_checked_at" in u:
            cur.pop("github_error", None)
        cur.update(u)
    return sorted(by.values(), key=lambda e: e["repo"].lower())


def _stale(entry, key, days):
    ts = (entry or {}).get(key)
    if not ts:
        return True
    when = dt.datetime.fromisoformat(ts.replace("Z", "+00:00"))
    return (dt.datetime.now(dt.timezone.utc) - when).days >= days


def needs_git(entry, days):
    """À relire par git : lu il y a plus de `days` jours, ou licence lue par une autre version de la détection."""
    if _stale(entry, "git_checked_at", days):
        return True
    return bool(entry.get("license_file")) and entry.get("license_detector") != DETECTOR


def main(argv=None):
    import argparse

    utf8_stdio()
    p = argparse.ArgumentParser(prog="aosp enrich")
    p.add_argument("--git", action="store_true", help="moteur git (sans jeton)")
    p.add_argument("--github", action="store_true", help="moteur GraphQL (GITHUB_TOKEN requis)")
    p.add_argument("--stale-days", type=int, default=30, help="ne revérifier que les dépôts plus vieux que N jours")
    p.add_argument("--limit", type=int)
    p.add_argument("--workers", type=int, default=16)
    p.add_argument("--repo", action="append", help="dépôt(s) précis owner/name")
    a = p.parse_args(argv)
    if not (a.git or a.github):
        a.github = bool(os.environ.get("GITHUB_TOKEN"))
        a.git = not a.github
    existing = read_jsonl(ENRICHMENT)
    by = {e["repo"].lower(): e for e in existing}
    repos = a.repo or [r["repo"] for r in read_jsonl(PROJECTS)]
    updates = []
    if a.github:
        token = os.environ.get("GITHUB_TOKEN")
        if not token:
            print("GITHUB_TOKEN absent : moteur --github impossible", file=sys.stderr)
            return 2
        todo = [r for r in repos if a.repo or _stale(by.get(r.lower()), "github_checked_at", a.stale_days)][: a.limit]
        for i in range(0, len(todo), 40):
            updates += enrich_github_batch(todo[i:i + 40], token)
            print(f"github {min(i + 40, len(todo))}/{len(todo)}")
    if a.git:
        todo = [r for r in repos if a.repo or needs_git(by.get(r.lower()), a.stale_days)][: a.limit]
        with cf.ThreadPoolExecutor(a.workers) as ex:
            for n, res in enumerate(ex.map(enrich_git, todo), 1):
                updates.append(res)
                if n % 100 == 0:
                    print(f"git {n}/{len(todo)}")
    write_jsonl(ENRICHMENT, _merge(existing, updates))
    print(f"{len(updates)} enrichissements écrits dans {ENRICHMENT.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
