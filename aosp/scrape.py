"""Collecte des deux sites. Mode incrémental par défaut : on s'arrête dès que les pages ne contiennent plus rien de nouveau."""
import sys

from .fetch import PoliteFetcher
from .sources import SOURCES
from .store import append_jsonl, raw_path, read_jsonl, utf8_stdio


def _key(item):
    return item["repo"].lower(), item.get("selected_at", "")


def scrape(source_name, full=False, max_pages=None, stop_after_known_pages=2, fetcher=None, log=print):
    src = SOURCES[source_name]
    fetcher = fetcher or PoliteFetcher()
    path = raw_path(source_name)
    known = {_key(x) for x in read_jsonl(path)}
    known_repos = {k[0] for k in known}
    new, page, last, quiet = [], 1, None, 0
    while True:
        html = fetcher.get(src.page_url(page))
        items, last_seen = src.parse_page(html)
        last = max(last or 0, last_seen or 0)
        if not items:
            if page == 1:
                raise RuntimeError(f"{source_name} : aucune fiche lue en page 1, la structure du site a probablement changé")
            break
        fresh = [x for x in items if _key(x) not in known]
        for x in fresh:
            known.add(_key(x))
        new.extend(fresh)
        quiet = 0 if any(x["repo"].lower() not in known_repos for x in fresh) else quiet + 1
        log(f"{source_name} p{page}/{last or '?'} : {len(items)} fiches, {len(fresh)} nouvelles")
        if not full and quiet >= stop_after_known_pages:
            break
        if (max_pages and page >= max_pages) or (last and page >= last):
            break
        page += 1
    append_jsonl(path, new)
    return new


def main(argv=None):
    import argparse

    utf8_stdio()
    p = argparse.ArgumentParser(prog="aosp scrape", description="Collecte opensourceprojects.dev et bestgithubrepositories.com")
    p.add_argument("--source", choices=list(SOURCES), action="append", help="une seule source (défaut : les deux)")
    p.add_argument("--full", action="store_true", help="parcourir toutes les pages (sinon : arrêt quand plus rien de neuf)")
    p.add_argument("--max-pages", type=int)
    p.add_argument("--delay", type=float, default=1.0, help="secondes entre deux requêtes vers un même site")
    a = p.parse_args(argv)
    f = PoliteFetcher(delay=a.delay)
    total = 0
    for s in a.source or list(SOURCES):
        total += len(scrape(s, full=a.full, max_pages=a.max_pages, fetcher=f))
    print(f"{total} nouvelles fiches")
    return 0


if __name__ == "__main__":
    sys.exit(main())
