"""Collecte des sources (voir aosp/sources/__init__.py).

1. Parcours des pages, incrémental par défaut : on s'arrête dès que les pages ne contiennent plus rien de nouveau.
2. Complément par le sitemap, quand la source en publie un : chaque fiche listée et encore inconnue est lue sur sa
   propre page. Le parcours des pages ne suffit pas (mesuré le 2026-12-05 : 367 articles manqués sur
   opensourceprojects.dev, pagination instable ; 63 dépôts sur bestgithubrepositories.com, liste triée par étoiles).
3. Relevé de couverture dans data/couverture.json : fiches du sitemap / fiches lues. C'est le site lui-même qui
   donne le compte attendu.
"""
import datetime as dt
import html as htmllib
import json
import re
import sys

from .fetch import PoliteFetcher
from .sources import SOURCES
from .store import DATA, append_jsonl, raw_path, read_jsonl, utf8_stdio

COVERAGE = DATA / "couverture.json"


def _key(item, by_repo=False):
    return (item["repo"].lower(),) if by_repo else (item["repo"].lower(), item.get("selected_at", ""))


def norm_url(u):
    return (u or "").strip().rstrip("/").lower()


def sitemap_urls(src, fetcher):
    """URL de toutes les fiches du sitemap, en suivant un index de sitemaps (filtré par SITEMAP_CHILD)."""
    todo, seen, urls = [src.SITEMAP], set(), []
    child = getattr(src, "SITEMAP_CHILD", None)
    while todo:
        u = todo.pop(0)
        if u in seen:
            continue
        seen.add(u)
        xml = fetcher.get(u)
        locs = [htmllib.unescape(x) for x in re.findall(r"<loc>\s*([^<]+?)\s*</loc>", xml)]
        if "<sitemapindex" in xml:
            todo += [x for x in locs if child is None or child.search(x)]
        else:
            urls += [x for x in locs if src.is_item_url(x)]
    if not urls:
        raise RuntimeError(f"{src.NAME} : sitemap vide ou illisible ({src.SITEMAP})")
    return list(dict.fromkeys(urls))


BATCH = 25  # fiches écrites par lot : une collecte interrompue garde ce qu'elle a déjà lu


def complete_from_sitemap(src, fetcher, known_urls, log=print, max_items=None, sink=None):
    """Lit les fiches du sitemap absentes de known_urls. Retourne (urls du sitemap, nouvelles fiches, échecs).
    sink(lot) reçoit les fiches par lots de BATCH au fil de la lecture (mesuré le 2026-12-05 : une collecte
    gênée par des coupures TLS a tourné une heure sans rien écrire, puis tout a été perdu à son arrêt).
    Une page qui n'a plus la structure attendue lève ValueError dans parse_item : au-delà de quelques cas,
    c'est le site qui a changé, et on échoue bruyamment plutôt que de collecter du vide."""
    urls = sitemap_urls(src, fetcher)
    missing = [u for u in urls if norm_url(u) not in known_urls]
    log(f"{src.NAME} sitemap : {len(urls)} fiches, {len(missing)} encore inconnues")
    new, failed, broken = [], [], []
    for i, u in enumerate(missing[:max_items], 1):
        try:
            page = fetcher.get(u)
        except Exception as e:  # réseau : la fiche sera reprise au prochain passage
            failed.append((u, repr(e)[:120]))
            continue
        try:
            item = src.parse_item(page, u)
        except ValueError as e:
            broken.append((u, str(e)[:120]))
            continue
        item["source_url"] = u  # l'URL du sitemap fait foi pour le relevé de couverture
        new.append(item)
        if sink and len(new) % BATCH == 0:
            sink(new[-BATCH:])
        if i % 25 == 0:
            log(f"{src.NAME} sitemap : {i}/{len(missing[:max_items])} lues, {len(failed)} échecs réseau")
    if sink and len(new) % BATCH:
        sink(new[-(len(new) % BATCH):])
    tried = len(missing[:max_items])
    if broken and len(broken) >= max(3, tried // 10):
        raise RuntimeError(f"{src.NAME} : {len(broken)} pages sur {tried} sans la structure attendue, "
                           f"le site a probablement changé (ex. {broken[0]})")
    if tried and len(failed) > tried // 2:
        raise RuntimeError(f"{src.NAME} : {len(failed)} pages sur {tried} illisibles (ex. {failed[0]})")
    for u, why in failed + broken:
        log(f"{src.NAME} sitemap : fiche sautée {u} ({why})")
    return urls, new, failed + broken


def write_coverage(name, urls, known_urls, records):
    data = json.loads(COVERAGE.read_text(encoding="utf-8")) if COVERAGE.exists() else {}
    listed = {norm_url(u) for u in urls}
    read = listed & known_urls
    data[name] = {
        "verifie_le": dt.date.today().isoformat(),
        "fiches_du_sitemap": len(listed),
        "fiches_lues": len(read),
        "manquantes": sorted(listed - read)[:50],
        "sans_depot_github": sum(1 for x in records if not x.get("repo") and norm_url(x.get("source_url")) in listed),
    }
    COVERAGE.write_text(json.dumps(dict(sorted(data.items())), ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    return data[name]


def scrape(source_name, full=False, max_pages=None, stop_after_known_pages=2, fetcher=None, log=print, sitemap=True, max_items=None):
    src = SOURCES[source_name]
    fetcher = fetcher or PoliteFetcher()
    path = raw_path(source_name)
    existing = read_jsonl(path)
    by_repo = getattr(src, "KEY_BY_REPO", False)
    known = {_key(x, by_repo) for x in existing if x.get("repo")}
    known_repos = {x["repo"].lower() for x in existing if x.get("repo")}
    new = []
    if hasattr(src, "collect"):  # source par API
        for x in src.collect(log=log):
            if _key(x, by_repo) not in known:
                known.add(_key(x, by_repo))
                new.append(x)
        append_jsonl(path, new)
        log(f"{source_name} : {len(new)} nouvelles fiches")
        return new
    page, last, quiet = 1, None, 0
    while True:
        html = fetcher.get(src.page_url(page))
        items, last_seen = src.parse_page(html)
        last = max(last or 0, last_seen or 0)
        if not items:
            if page == 1:
                raise RuntimeError(f"{source_name} : aucune fiche lue en page 1, la structure du site a probablement changé")
            break
        fresh = [x for x in items if _key(x, by_repo) not in known]
        for x in fresh:
            known.add(_key(x, by_repo))
        new.extend(fresh)
        quiet = 0 if any(x["repo"].lower() not in known_repos for x in fresh) else quiet + 1
        log(f"{source_name} p{page}/{last or '?'} : {len(items)} fiches, {len(fresh)} nouvelles")
        if not full and quiet >= stop_after_known_pages:
            break
        if (max_pages and page >= max_pages) or (last and page >= last):
            break
        page += 1
    append_jsonl(path, new)  # les pages d'abord : le complément par sitemap écrit ensuite par lots
    if sitemap and hasattr(src, "SITEMAP"):
        known_urls = {norm_url(x.get("source_url")) for x in existing + new}
        urls, extra, _ = complete_from_sitemap(src, fetcher, known_urls, log=log, max_items=max_items,
                                               sink=lambda batch: append_jsonl(path, batch))
        new.extend(extra)
        known_urls |= {norm_url(x["source_url"]) for x in extra}
        cov = write_coverage(source_name, urls, known_urls, existing + new)
        log(f"{source_name} couverture : {cov['fiches_lues']}/{cov['fiches_du_sitemap']} fiches du sitemap lues"
            f" ({cov['sans_depot_github']} sans dépôt GitHub)")
    return new


def main(argv=None):
    import argparse

    utf8_stdio()
    p = argparse.ArgumentParser(prog="aosp scrape", description="Collecte des sources du catalogue")
    p.add_argument("--source", choices=list(SOURCES), action="append", help="une seule source (défaut : toutes)")
    p.add_argument("--full", action="store_true", help="parcourir toutes les pages (sinon : arrêt quand plus rien de neuf)")
    p.add_argument("--max-pages", type=int)
    p.add_argument("--sans-sitemap", action="store_true", help="ne pas compléter par le sitemap")
    p.add_argument("--max-fiches", type=int, help="fiches lues au plus par le sitemap, par source")
    p.add_argument("--delay", type=float, default=1.0, help="secondes entre deux requêtes vers un même site")
    a = p.parse_args(argv)
    f = PoliteFetcher(delay=a.delay)
    total = 0
    for s in a.source or list(SOURCES):
        total += len(scrape(s, full=a.full, max_pages=a.max_pages, fetcher=f, sitemap=not a.sans_sitemap, max_items=a.max_fiches,
                            log=lambda *m: print(*m, flush=True)))  # progression visible même redirigée vers un fichier
    print(f"{total} nouvelles fiches")
    return 0


if __name__ == "__main__":
    sys.exit(main())
