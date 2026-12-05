"""Client HTTP poli : User-Agent explicite, robots.txt respecté, délai entre requêtes, reprises."""
import time
import urllib.error
import urllib.request
import urllib.robotparser
from urllib.parse import urlsplit

USER_AGENT = "Awesome-Open-source-projet/1.0 (+https://github.com/auceps-dev-team/Awesome-Open-source-projet)"


def longest_rule_first(rp):
    """RFC 9309 : la règle la plus longue l'emporte, Allow en cas d'égalité. Lu le 2026-12-05 dans le source
    de CPython (Lib/urllib/robotparser.py, branches 3.10 à 3.12) et constaté le même jour sur 3.13.4 : ces
    versions appliquent la PREMIÈRE règle du fichier. « Allow: / » placé avant « Disallow: /api/ » (le
    robots.txt réel d'opensourceprojects.dev) y autorisait donc /api/. Trier les règles donne la même réponse
    sur toutes les versions. Limite : avant le correctif de 3.13, les jokers (« /*/raw/ ») ne bloquent rien."""
    for entry in [*rp.entries, rp.default_entry]:
        if entry is not None:
            entry.rulelines.sort(key=lambda line: (-len(line.path), not line.allowance))
    return rp


class PoliteFetcher:
    def __init__(self, delay=1.0, retries=3, timeout=30, user_agent=USER_AGENT):
        self.delay, self.retries, self.timeout, self.ua = delay, retries, timeout, user_agent
        self._last = {}
        self._robots = {}
        self._robots_http = {}

    def _read_robots(self, base):
        """Lit robots.txt avec NOTRE User-Agent. RobotFileParser.read() envoie « Python-urllib » :
        mesuré le 2026-12-05, Cloudflare lui répond 403 sur opensourceprojects.dev, et read() traduit
        tout 401/403 en « tout interdit » alors que le fichier autorise la collecte."""
        rp = urllib.robotparser.RobotFileParser(base + "/robots.txt")
        req = urllib.request.Request(base + "/robots.txt", headers={"User-Agent": self.ua})
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                rp.parse(r.read().decode("utf-8", "replace").splitlines())
                longest_rule_first(rp)
        except urllib.error.HTTPError as e:
            self._robots_http[base] = e.code
            if e.code in (401, 403):
                rp.disallow_all = True  # même règle que RobotFileParser.read() : on n'insiste pas
            elif 400 <= e.code < 500:
                rp.allow_all = True  # pas de robots.txt : rien n'est interdit
            else:
                return False
        except Exception:
            return False  # robots illisible : on reste prudent mais on continue
        return rp

    def allowed(self, url):
        p = urlsplit(url)
        base = f"{p.scheme}://{p.netloc}"
        if base not in self._robots:
            self._robots[base] = self._read_robots(base)
        rp = self._robots[base]
        return True if rp is False else rp.can_fetch(self.ua, url)

    def get(self, url):
        if not self.allowed(url):
            p = urlsplit(url)
            code = self._robots_http.get(f"{p.scheme}://{p.netloc}")
            raise PermissionError(f"robots.txt interdit : {url}" + (f" (robots.txt a répondu HTTP {code})" if code else ""))
        host = urlsplit(url).netloc
        wait = self.delay - (time.time() - self._last.get(host, 0))
        if wait > 0:
            time.sleep(wait)
        err = None
        for attempt in range(self.retries):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": self.ua, "Accept": "text/html,application/xml"})
                with urllib.request.urlopen(req, timeout=self.timeout) as r:
                    self._last[host] = time.time()
                    return r.read().decode("utf-8", "replace")
            except urllib.error.HTTPError as e:
                err = e
                if e.code in (429, 502, 503, 504):
                    time.sleep(int(e.headers.get("Retry-After") or 0) or 5 * (attempt + 1))
                    continue
                raise
            except urllib.error.URLError as e:
                err = e
                time.sleep(3 * (attempt + 1))
        raise err
