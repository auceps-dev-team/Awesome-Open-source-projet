"""Client HTTP poli : User-Agent explicite, robots.txt respecté, délai entre requêtes, reprises."""
import time
import urllib.error
import urllib.request
import urllib.robotparser
from urllib.parse import urlsplit

USER_AGENT = "Awesome-Open-source-projet/1.0 (+https://github.com/Auceps-Digital/Awesome-Open-source-projet)"


class PoliteFetcher:
    def __init__(self, delay=1.0, retries=3, timeout=30, user_agent=USER_AGENT):
        self.delay, self.retries, self.timeout, self.ua = delay, retries, timeout, user_agent
        self._last = {}
        self._robots = {}

    def allowed(self, url):
        p = urlsplit(url)
        base = f"{p.scheme}://{p.netloc}"
        rp = self._robots.get(base)
        if rp is None:
            rp = urllib.robotparser.RobotFileParser(base + "/robots.txt")
            try:
                rp.read()
            except Exception:
                rp = False  # robots illisible : on reste prudent mais on continue
            self._robots[base] = rp
        return True if rp is False else rp.can_fetch(self.ua, url)

    def get(self, url):
        if not self.allowed(url):
            raise PermissionError(f"robots.txt interdit : {url}")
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
