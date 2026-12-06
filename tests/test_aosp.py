"""Tests sans réseau. Lancer : python -m unittest discover -s tests   (ou pytest)."""
import datetime as dt
import io
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
import urllib.error
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

from aosp import build, enrich, evaluate, fetch, index, journal, licenses, readme, scrape, search, store, taxonomy
from aosp.dom import parse
from aosp.sources import CURATED, adet, bgr, ghtopics, github_slug, osp, stars_to_int

FIX = Path(__file__).parent / "fixtures"


def fixture(name):
    return (FIX / name).read_text(encoding="utf-8")


class TestDom(unittest.TestCase):
    def test_nested_and_void(self):
        root = parse('<div class="a b"><img src=x><p>Bonjour <b>le</b> monde</p><br></div>')
        self.assertEqual(root.find("p").clean_text(), "Bonjour le monde")
        self.assertIn("b", root.find("div").classes)
        self.assertIsNone(root.find("p", cls="zzz"))


class TestSources(unittest.TestCase):
    def test_helpers(self):
        self.assertEqual(github_slug("https://github.com/Owner/Repo.git/"), "Owner/Repo")
        self.assertIsNone(github_slug("https://gitlab.com/a/b"))
        self.assertEqual(stars_to_int("Stars: 11.5k"), 11500)
        self.assertEqual(stars_to_int("1.2m"), 1200000)
        self.assertIsNone(stars_to_int(""))

    def test_osp_first_page(self):
        items, last = osp.parse_page(fixture("osp_page1.html"))
        self.assertEqual(last, 267)
        self.assertEqual(len(items), 12, "12 projets par page, carte sponsor exclue")
        first = items[0]
        self.assertEqual(first["repo"], "apinanaivot/ikea-3d-model-download-button")
        self.assertEqual(first["selected_at"], "2026-12-04")
        self.assertTrue(first["source_url"].startswith("https://www.opensourceprojects.dev/post/"))
        self.assertTrue(all("/" in x["repo"] for x in items))

    def test_osp_last_page(self):
        items, _ = osp.parse_page(fixture("osp_page267.html"))
        self.assertGreater(len(items), 0)
        self.assertTrue(all(x["selected_at"] <= "2025-12-31" for x in items))

    def test_bgr_search_page(self):
        items, last = bgr.parse_page(fixture("bgr_search_p1.html"))
        self.assertEqual(last, 64)
        self.assertEqual(len(items), 30)
        self.assertEqual(items[1]["repo"], "openclaw/openclaw")
        self.assertEqual(items[1]["language"], "TypeScript")
        self.assertGreater(items[1]["stars"], 1000)
        self.assertTrue(items[0]["category"])

    def test_bgr_category_page_same_format(self):
        items, _ = bgr.parse_page(fixture("bgr_categories_self-hosted.html"))
        self.assertEqual(len(items), 30)
        self.assertTrue(all(x["category"] == "Self-hosted" for x in items))


class TestLicenses(unittest.TestCase):
    GPL3 = "GNU GENERAL PUBLIC LICENSE\n Version 3, 29 June 2007 ... 13. Use with the GNU Affero General Public License."
    GPL2 = "GNU GENERAL PUBLIC LICENSE\n Version 2, June 1991 ... you may use the GNU Library General Public License instead"

    def test_title_wins_over_citations(self):
        self.assertEqual(licenses.detect_spdx(self.GPL3), "GPL-3.0")
        self.assertEqual(licenses.detect_spdx(self.GPL2), "GPL-2.0")
        self.assertEqual(licenses.detect_spdx("GNU AFFERO GENERAL PUBLIC LICENSE\nVersion 3"), "AGPL-3.0")

    def test_common(self):
        self.assertEqual(licenses.detect_spdx("MIT License\n\nCopyright (c) 2026 X\n\nPermission is hereby granted, free of charge"), "MIT")
        self.assertEqual(licenses.detect_spdx("Apache License\n Version 2.0, January 2004"), "Apache-2.0")
        self.assertEqual(licenses.detect_spdx("Elastic License 2.0 (ELv2)"), "Elastic-2.0")
        self.assertEqual(licenses.detect_spdx("MIT License ... \"Commons Clause\" License Condition v1.0"), "Commons-Clause")
        self.assertEqual(licenses.detect_spdx("SPDX-License-Identifier: AGPL-3.0-or-later"), "AGPL-3.0")
        self.assertEqual(licenses.detect_spdx("Licence maison, tous droits réservés"), "NOASSERTION")
        self.assertIsNone(licenses.detect_spdx(""))

    def test_classes_and_fit(self):
        self.assertEqual(licenses.classify("MIT"), "permissive")
        self.assertEqual(licenses.classify("AGPL-3.0"), "copyleft-reseau")
        self.assertEqual(licenses.classify("BUSL-1.1"), "non-libre")
        self.assertEqual(licenses.classify(None), "aucune")
        self.assertEqual(licenses.fit("non-libre", "noyau"), 0.0)
        self.assertGreater(licenses.fit("aucune", "reference"), 0)
        self.assertEqual(licenses.open_core_flags(["ee", "src", "README.md"]), ["ee"])


class TestTaxonomy(unittest.TestCase):
    def test_needs(self):
        self.assertIn("facturation", taxonomy.needs_for("Open source invoicing for small businesses"))
        self.assertNotIn("immobilier", taxonomy.needs_for("current parent torrent client"))

    def test_personal_finance_need_and_tree(self):
        # Fiches réelles du catalogue (correctif du 2026-12-05).
        cashew = "An app created to help users manage a budget and purchases"
        self.assertIn("finances-personnelles", taxonomy.needs_for(cashew))
        self.assertEqual(taxonomy.tree_node(cashew + " flutter android"), ("Commerce & finance", "Finances personnelles, budget"))
        self.assertEqual(taxonomy.tree_node("ghostfolio A privacy-first, open-source wealth management tool")[1], "Finances personnelles, budget")
        # « budget » seul ne suffit pas : un planificateur de voyages n'est pas une appli de budget.
        trek = "Plan group trips with real-time maps and budgets in one place"
        self.assertNotIn("finances-personnelles", taxonomy.needs_for(trek))
        self.assertNotEqual(taxonomy.tree_node(trek)[1], "Finances personnelles, budget")
        # Une facture reste de la facturation ; « no subscription » n'est pas un paiement.
        self.assertEqual(taxonomy.tree_node("Open source invoicing for small businesses")[1], "Facturation, comptabilité, ERP")
        self.assertNotIn("paiement", taxonomy.needs_for("Edit professional videos without subscriptions"))
        self.assertNotIn("paiement", taxonomy.needs_for("token savings (5x fewer tokens)"))

    def test_topics_are_labels_not_text(self):
        # Topics GitHub réels relevés le 2026-12-05 sur le catalogue enrichi.
        tags = lambda *topics: taxonomy.needs_for("", topics)
        self.assertNotIn("education", tags("machine-learning"), "« e.?learning » pris au milieu du topic")
        self.assertIn("education", tags("education"))
        self.assertNotIn("caisse-stock", tags("data-warehouse"))
        self.assertIn("caisse-stock", tags("inventory-management"))
        self.assertNotIn("messagerie", tags("trading-bot", "anti-bot", "chatbot"))
        self.assertIn("messagerie", tags("whatsapp-api"))
        self.assertNotIn("formulaires", tags("offline-first"), "étiquette d'architecture, pas un outil de formulaire")
        self.assertIn("mobile-hors-ligne", tags("offline-first"))
        # Domaine : la prose décide ; les topics ne classent que ce qu'elle laisse en « Divers ».
        invoicing = "Open source invoicing for small businesses"
        self.assertEqual(taxonomy.tree_node(invoicing, ["machine-learning", "crm"]), taxonomy.tree_node(invoicing))
        self.assertEqual(taxonomy.tree_node("zzz", []), taxonomy.DEFAULT_NODE)
        self.assertNotEqual(taxonomy.tree_node("zzz", ["crm"]), taxonomy.DEFAULT_NODE)

    def test_forms_need_field_collection_not_negations(self):
        # Descriptions réelles du catalogue (2026-12-05) : les règles « offline-first » et « data collection »
        # attrapaient 8 projets, dont aucun outil de formulaire, et deux négations.
        for desc in ("An offline-first photo manager for large local libraries",
                     "The open-source, offline-first Notion, Obsidian & Confluence alternative",
                     "No ads, no tracking, no data collection, no crapware",
                     "All-in-one IoT platform for data collection, processing, visualization"):
            self.assertNotIn("formulaires", taxonomy.needs_for(desc), desc)
        # « form » et « survey » ont d'autres sens : contenu long, revue de littérature, banc d'essai.
        for desc in ("A desktop application for turning long-form video or audio recordings into shorts",
                     "A workspace for creating long-form, SEO-optimized blog content",
                     "Returns results in the form of graphs", "94.66% on SurveyBench", "A survey of LLM-based agents"):
            self.assertNotIn("formulaires", taxonomy.needs_for(desc), desc)
        # L'intention d'origine (collecte de terrain, recensement) reste couverte.
        for desc in ("Offline data collection app for health workers", "ODK Collect for Android", "KoBoToolbox server",
                     "Beautiful Open-Source Form Builder", "LimeSurvey – A powerful, open-source survey platform",
                     "Beautiful and user-friendly forms for your command-line PHP applications"):
            self.assertIn("formulaires", taxonomy.needs_for(desc), desc)
        # Les mots génériques ne servent plus à élargir une requête de formulaires.
        u = search.understand("créateur de formulaires et enquêtes")
        self.assertEqual(u["needs"], ["formulaires"])
        self.assertFalse({"first", "offline", "data", "collection", "builder"} & set(u["expanded"]), u["expanded"])

    def test_tech_from_files(self):
        fam, fw, dep = taxonomy.tech_for("", ["artisan", "composer.json", "package.json", "docker-compose.yml"], "")
        self.assertEqual(fam, "PHP")
        self.assertEqual(fw, ["Laravel"])
        self.assertEqual(dep, ["docker-compose"])
        self.assertEqual(taxonomy.tech_for("Go", [], "")[0], "Go")
        self.assertEqual(taxonomy.hosting_hint("PHP", ["Laravel"], [], ""), "mutualisé possible")
        self.assertEqual(taxonomy.hosting_hint("Python", [], [], "needs a GPU with CUDA"), "lourd")


def _project(repo, desc, **kw):
    p = {"repo": repo, "url": f"https://github.com/{repo}", "description": desc, "titre_source": "", "sources": ["opensourceprojects.dev"],
         "source_urls": [], "categories_source": [], "etoiles": 500, "langage": "", "topics": [], "dernier_commit": "2026-11-01",
         "archive": False, "disponible": True, "licence": "MIT", "licence_classe": "permissive", "open_core": [], "domaine": "X",
         "sous_domaine": "Y", "besoins": taxonomy.needs_for(desc), "techno": "PHP", "frameworks": [], "deploiement": [],
         "hebergement": "à évaluer", "type": "code"}
    p.update(kw)
    return p


class TestSearch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        path = Path(cls.tmp.name) / "i.sqlite"
        cls.projects = [
            _project("acme/invoicer", "Self-hosted invoicing and quotes for small businesses", frameworks=["Laravel"]),
            _project("acme/invoice-ee", "Invoicing platform", licence="Elastic-2.0", licence_classe="non-libre"),
            _project("acme/old-invoice", "Invoice generator", dernier_commit="2019-01-01", techno="JavaScript/TypeScript"),
            _project("acme/awesome-invoicing", "A curated list of invoicing tools", type="liste", techno="Non précisé"),
            _project("acme/chatbox", "WhatsApp shared inbox for customer support"),
            _project("acme/gone", "Invoicing", disponible=False),
        ]
        index.build_index(cls.projects, path)
        cls.con = sqlite3.connect(path)

    @classmethod
    def tearDownClass(cls):
        cls.con.close()
        cls.tmp.cleanup()

    def find(self, q, **kw):
        return search.find(q, con=self.con, today=__import__("datetime").date(2026, 12, 5), **kw)

    def test_understands_french(self):
        u = search.understand("logiciel de facturation et devis, en Laravel")
        self.assertIn("facturation", u["needs"])
        self.assertIn("invoicing", u["direct"])
        self.assertIn("Laravel", u["techs"])

    def test_understands_personal_finance_and_platforms(self):
        u = search.understand("gestion de budget et suivi des dépenses sur mobile android")
        self.assertEqual(u["needs"][0], "finances-personnelles", "le premier besoin cité compte double")
        self.assertNotIn("facturation", u["needs"], "« dépenses » ne mène plus à la facturation B2B")
        epargne = search.understand("objectifs d'épargne")["needs"]
        self.assertIn("finances-personnelles", epargne)
        self.assertNotIn("paiement", epargne, "« épargne » ne mène plus au paiement")
        self.assertIn("Dart/Flutter", u["techs"], "android = plateforme : Kotlin ou Flutter")
        self.assertIn("Kotlin/Android", u["techs"])
        self.assertIn("Dart/Flutter", search.understand("x", tech=["android"])["techs"])
        self.assertIn("personal finance", u["terms"], "les 'termes' du besoin servent à l'expansion")
        self.assertNotIn("your", u["terms"], "pas de mot parasite tiré d'un motif regex")
        self.assertIn("facturation", search.understand("notes de frais des employés")["needs"])
        self.assertNotIn("finances-personnelles", search.understand("site vitrine pour petit budget")["needs"])
        self.assertIn("wealth", search.understand("suivi de patrimoine")["direct"])

    def test_ranking_and_exclusions(self):
        res = self.find("facturation")
        repos = [r["projet"]["repo"] for r in res["resultats"]]
        self.assertEqual(repos[0], "acme/invoicer")
        self.assertNotIn("acme/invoice-ee", repos, "licence non libre exclue en usage noyau")
        self.assertNotIn("acme/gone", repos, "dépôt disparu exclu")
        self.assertLess(repos.index("acme/old-invoice"), len(repos))
        self.assertGreater(repos.index("acme/awesome-invoicing"), repos.index("acme/invoicer"))

    def test_reference_usage_keeps_closed_licences(self):
        repos = [r["projet"]["repo"] for r in self.find("facturation", usage="reference")["resultats"]]
        self.assertIn("acme/invoice-ee", repos)

    def test_filters(self):
        res = self.find("facturation", tech=["JavaScript/TypeScript"], tech_strict=True)
        self.assertEqual([r["projet"]["repo"] for r in res["resultats"]], ["acme/old-invoice"])
        self.assertEqual(self.find("facturation", actif_mois=12, tech=["JavaScript/TypeScript"], tech_strict=True)["resultats"], [])
        self.assertEqual(self.find("whatsapp support client")["resultats"][0]["projet"]["repo"], "acme/chatbox")

    def test_brief_has_four_questions(self):
        md = search.brief(self.find("facturation"))
        for title in ("Que ferait un expert", "matière brute", "autres méthodes", "preuve"):
            self.assertIn(title, md)
        self.assertIn("journal add", md)

    def test_warnings_respects_today_and_missing_profile_exits_cleanly(self):
        p = _project("acme/old", "Invoicing", dernier_commit="2025-01-01")
        self.assertEqual(search.warnings(p, "noyau", today=dt.date(2025, 2, 1)), [])
        alerts = search.warnings(p, "noyau", today=dt.date(2026, 12, 5))
        self.assertTrue(any("peu actif" in a for a in alerts))
        # visible seulement avec --tout : l'alerte doit dire « archivé », pas seulement « peu actif »
        archived = search.warnings(dict(p, archive=True), "noyau", today=dt.date(2026, 12, 5))
        self.assertTrue(any(a.startswith("archivé") for a in archived), archived)
        self.assertFalse(any("peu actif" in a for a in archived), archived)
        gone = search.warnings(dict(p, disponible=False), "noyau", today=dt.date(2025, 2, 1))
        self.assertTrue(any(a.startswith("indisponible") for a in gone), gone)
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as cm:
            search.main(["facturation", "--profil", "profil-inexistant-xyz"])
        self.assertEqual(cm.exception.code, 2)


class TestPlatformAndPackaging(unittest.TestCase):
    def test_cp1252_cli_and_help_flags(self):
        # journal vide et jetable : le test ne doit jamais lire le journal privé de la machine
        env = {**os.environ, "PYTHONUTF8": "0", "PYTHONIOENCODING": "cp1252",
               "AOSP_JOURNAL": str(Path(tempfile.gettempdir()) / "aosp-test-journal-absent.jsonl")}
        cwd = str(store.ROOT)
        for cmd in (["find", "facturation", "-n", "2"], ["journal", "stats"],
                    ["build", "--help"], ["readme", "--help"], ["eval", "--help"]):
            r = subprocess.run([sys.executable, "-m", "aosp", *cmd], cwd=cwd, capture_output=True, env=env)
            self.assertEqual(r.returncode, 0, f"{cmd} a échoué : {r.stderr.decode('utf-8', 'replace')}")
            self.assertTrue(r.stdout.decode("utf-8").strip())

    def test_find_closes_sqlite_connection_before_rebuild(self):
        with tempfile.TemporaryDirectory() as d:
            tmp_idx = Path(d) / "index.sqlite"
            tmp_proj = Path(d) / "projects.jsonl"
            projects = [_project("acme/invoicer", "Self-hosted invoicing tool")]
            store.write_jsonl(tmp_proj, projects)
            old_idx, old_proj = index.INDEX, index.PROJECTS
            index.INDEX, index.PROJECTS = tmp_idx, tmp_proj
            try:
                index.build_index(projects, tmp_idx)
                res = search.find("invoicing", today=dt.date(2026, 12, 5))
                self.assertEqual(len(res["resultats"]), 1)
                index.build_index(projects, tmp_idx)
                self.assertTrue(tmp_idx.exists())
            finally:
                index.INDEX, index.PROJECTS = old_idx, old_proj

    def test_readme_writes_strict_lf(self):
        projects = [_project("acme/invoicer", "Self-hosted invoicing tool", domaine="Commerce & finance",
                             sous_domaine="Facturation, comptabilité, ERP", besoins=["facturation"])]
        with tempfile.TemporaryDirectory() as d:
            tmp_root = Path(d)
            (tmp_root / "data").mkdir()
            (tmp_root / "data" / "stats.json").write_text('{"genere_le":"2026-12-05","verifies":1}\n', encoding="utf-8", newline="\n")
            old_root, old_data, old_rj = readme.ROOT, readme.DATA, readme.read_jsonl
            readme.ROOT, readme.DATA, readme.read_jsonl = tmp_root, tmp_root / "data", lambda _: projects
            try:
                out = readme.generate()
            finally:
                readme.ROOT, readme.DATA, readme.read_jsonl = old_root, old_data, old_rj
            self.assertNotIn(b"\r\n", out.read_bytes())
            for md in (tmp_root / "liste").glob("*.md"):
                self.assertNotIn(b"\r\n", md.read_bytes(), f"CRLF détecté dans {md.name}")


class TestJournalAndScrape(unittest.TestCase):
    def test_journal_cycle(self):
        with tempfile.TemporaryDirectory() as d:
            old = journal.JOURNAL
            journal.JOURNAL = Path(d) / "j.jsonl"
            try:
                e = journal.add("Projet exemple", "facturation", "acme/invoicer", raison="Laravel + MIT")
                journal.close(e["id"], "adopte", 21, "base solide")
                s = journal.stats()
                self.assertEqual((s["decisions"], s["adoptees"], s["jours_mvp_median"]), (1, 1, 21))
            finally:
                journal.JOURNAL = old

    def test_journal_is_private(self):
        # Par défaut le journal vit hors du dépôt : un projet consigné ne part jamais sur GitHub.
        env = {k: v for k, v in os.environ.items() if k != "AOSP_JOURNAL"}
        run = lambda args, e: subprocess.run([sys.executable, *args], cwd=str(store.ROOT), capture_output=True,
                                             encoding="utf-8", errors="replace", env=e)
        r = run(["-c", "from aosp import store; print(store.journal_in_repo())"], env)
        self.assertEqual(r.stdout.strip(), "False", r.stderr)
        # Pointé dans le dépôt par erreur : add refuse d'écrire et ne crée rien.
        inside = store.ROOT / "docs" / "journal" / "test-fuite.jsonl"
        r = run(["-m", "aosp", "journal", "add", "--projet", "Secret", "--requete", "x", "--choisi", "a/b"],
                {**env, "AOSP_JOURNAL": str(inside)})
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("AOSP_JOURNAL", r.stderr)
        self.assertFalse(inside.exists())

    def test_robots_read_with_own_user_agent(self):
        # Mesuré le 2026-12-05 : Cloudflare répond 403 à « Python-urllib » sur robots.txt et
        # RobotFileParser.read() en concluait « tout interdit » : la collecte hebdomadaire s'arrêtait.
        seen = []

        def cloudflare(req, timeout=None):
            seen.append(req.get_header("User-agent"))
            if seen[-1] != fetch.USER_AGENT:
                raise urllib.error.HTTPError(req.full_url, 403, "Forbidden", {}, None)
            return io.BytesIO(b"User-Agent: *\nAllow: /\nDisallow: /api/\n")

        with mock.patch("aosp.fetch.urllib.request.urlopen", cloudflare):
            f = fetch.PoliteFetcher()
            self.assertTrue(f.allowed("https://example.org/?page=1"))
            self.assertFalse(f.allowed("https://example.org/api/x"), "les vraies interdictions restent respectées")
        self.assertEqual(seen, [fetch.USER_AGENT], "robots.txt lu une fois, avec notre User-Agent")

        def deny(req, timeout=None):
            raise urllib.error.HTTPError(req.full_url, 403, "Forbidden", {}, None)

        with mock.patch("aosp.fetch.urllib.request.urlopen", deny):
            f = fetch.PoliteFetcher()
            with self.assertRaises(PermissionError) as cm:
                f.get("https://example.org/")
            self.assertIn("HTTP 403", str(cm.exception), "le message dit pourquoi : pas une vraie interdiction")

    def test_robots_rules_same_on_every_python(self):
        # robots.txt réels des deux sites, enregistrés le 2026-12-05. Celui d'opensourceprojects.dev place
        # « Allow: / » AVANT ses Disallow : CPython 3.10 à 3.12 appliquaient la première règle et autorisaient
        # /api/. La réponse doit être la même quelle que soit la version (CI : 3.10 et 3.13 ; robot : 3.12).
        def fetcher(fixture_name):
            body = (FIX / fixture_name).read_bytes()
            f = fetch.PoliteFetcher()
            with mock.patch("aosp.fetch.urllib.request.urlopen", lambda req, timeout=None: io.BytesIO(body)):
                f.allowed("https://x/")  # lit robots.txt une fois, la suite reste en cache
            return f

        f = fetcher("robots_osp.txt")
        for path in ("/api/x", "/bookmarks", "/tracking/a", "/analytics/b"):
            self.assertFalse(f.allowed("https://x" + path), path)
        self.assertTrue(f.allowed("https://x/projects/abc"), "le reste du site reste autorisé")
        self.assertTrue(f.allowed("https://x" + osp.page_url(3).split(".dev", 1)[1]), "les pages que la collecte lit")

        f = fetcher("robots_bgr.txt")
        self.assertFalse(f.allowed("https://x/search/suggest?q=crm"))
        self.assertTrue(f.allowed("https://x" + bgr.page_url(3).split(".com", 1)[1]), "les pages que la collecte lit")

    def test_eval_follows_github_renames(self):
        # Mesuré le 2026-12-05 : l'API GitHub répond calcom/cal.diy pour calcom/cal.com et le catalogue range
        # le projet sous ce nom. Le contrôle comptait ce renommage comme un raté et bloquait le robot.
        with tempfile.TemporaryDirectory() as d:
            enr = Path(d) / "enrichment.jsonl"
            enr.write_text(json.dumps({"repo": "Old/Name", "canonical": "New/Name"}) + "\n", encoding="utf-8")
            found = {"resultats": [{"projet": {"repo": "Other/Repo"}}, {"projet": {"repo": "New/Name"}}]}
            con = mock.Mock()
            with mock.patch.object(evaluate, "ENRICHMENT", enr), \
                    mock.patch.object(evaluate, "cases", lambda: ([{"requete": "q", "attendus": ["old/name"]}], 0.8)), \
                    mock.patch.object(evaluate, "connect", lambda: con), \
                    mock.patch.object(evaluate, "find", lambda *a, **k: found):
                s = evaluate.run(verbose=False)
        self.assertEqual((s["reussite_a_k"], s["mrr"]), (1.0, 0.5), "l'ancien nom retrouve le projet renommé, au rang 2")
        con.close.assert_called_once()

    def test_incremental_scrape_stops_on_known_pages(self):
        class FakeFetcher:
            calls = 0

            def get(self, url):
                FakeFetcher.calls += 1
                return fixture("osp_page1.html")

        with tempfile.TemporaryDirectory() as d:
            old = scrape.raw_path
            scrape.raw_path = lambda name: Path(d) / "osp.jsonl"
            try:
                first = scrape.scrape("opensourceprojects.dev", fetcher=FakeFetcher(), log=lambda *_: None, max_pages=1, sitemap=False)
                self.assertEqual(len(first), 12)
                FakeFetcher.calls = 0
                again = scrape.scrape("opensourceprojects.dev", fetcher=FakeFetcher(), log=lambda *_: None, sitemap=False)
                self.assertEqual(again, [])
                self.assertEqual(FakeFetcher.calls, 2, "arrêt après 2 pages sans nouveauté")
            finally:
                scrape.raw_path = old


class FixtureFetcher:
    """Faux réseau : URL → fichier de tests/fixtures (KeyError si l'URL n'était pas prévue)."""

    def __init__(self, routes):
        self.routes, self.calls = routes, []

    def get(self, url):
        self.calls.append(url)
        return fixture(self.routes[url])


class TestCoverage(unittest.TestCase):
    """Sitemaps, pages de fiches et sources ajoutées le 2026-12-05 (pages réelles relevées ce jour-là)."""

    OSP = "https://www.opensourceprojects.dev"
    BGR = "https://bestgithubrepositories.com"

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        d = Path(self.tmp.name)
        self.patches = [mock.patch.object(scrape, "raw_path", lambda name: d / (name.split(".")[0] + ".jsonl")),
                        mock.patch.object(scrape, "COVERAGE", d / "couverture.json")]
        for p in self.patches:
            p.start()
        self.dir = d

    def tearDown(self):
        for p in self.patches:
            p.stop()
        self.tmp.cleanup()

    def test_osp_post_pages(self):
        a = osp.parse_item(fixture("osp_post.html"), self.OSP + "/post/x")
        self.assertEqual((a["repo"], a["selected_at"], a["views"]), ("apinanaivot/ikea-3d-model-download-button", "2026-12-04", 9))
        self.assertTrue(a["title"].startswith("A Tampermonkey script"))
        b = osp.parse_item(fixture("osp_post_numerique.html"), self.OSP + "/post/1942841177189048630")
        self.assertEqual((b["repo"], b["selected_at"], b["title"]), ("HichemTab-tech/pomposer", "2025-07-09", "pnpm for PHP?"))
        with self.assertRaises(ValueError):
            osp.parse_item("<html><body>maintenance</body></html>", self.OSP + "/post/y")

    def test_bgr_repo_page(self):
        r = bgr.parse_item(fixture("bgr_repo_head.html"), self.BGR + "/gsantner/markor")
        self.assertEqual((r["repo"], r["category"], r["language"], r["stars"], r["selected_at"]),
                         ("gsantner/markor", "Mobile", "Java", 6522, "2026-12-05"))
        self.assertTrue(bgr.is_item_url(self.BGR + "/gsantner/markor"))
        self.assertFalse(bgr.is_item_url(self.BGR + "/developers/gsantner/x"))
        with self.assertRaises(ValueError):
            bgr.parse_item("<html></html>", self.BGR + "/a/b")

    def test_sitemap_completes_what_the_pages_missed(self):
        # La page 1 a été relevée avant que deux articles du sitemap y figurent ; deux autres sont déjà connus.
        known = [{"source": osp.NAME, "repo": "misskey-dev/misskey", "selected_at": "2026-11-10", "source_url": self.OSP + "/post/misskey"},
                 {"source": osp.NAME, "repo": "mrinfinidy/qrcode-pretty", "selected_at": "2026-02-03", "source_url": self.OSP + "/post/JET2ou"}]
        store.append_jsonl(scrape.raw_path(osp.NAME), known)
        f = FixtureFetcher({osp.page_url(1): "osp_page1.html", osp.SITEMAP: "osp_sitemap.xml",
                            self.OSP + "/post/ikea-3d-model-download-button": "osp_post.html",
                            self.OSP + "/post/1942841177189048630": "osp_post_numerique.html"})
        page1 = {x["source_url"].lower() for x in osp.parse_page(fixture("osp_page1.html"))[0]}
        new = scrape.scrape(osp.NAME, fetcher=f, log=lambda *_: None, max_pages=1)
        read_from_sitemap = [u for u in f.calls if "/post/" in u]
        self.assertNotIn(self.OSP + "/post/misskey", read_from_sitemap, "une fiche connue n'est pas relue")
        self.assertIn(self.OSP + "/post/1942841177189048630", read_from_sitemap)
        self.assertTrue(all(u.lower() not in page1 for u in read_from_sitemap), "une fiche vue dans les pages n'est pas relue")
        self.assertIn("HichemTab-tech/pomposer", {x["repo"] for x in new})
        cov = json.loads(scrape.COVERAGE.read_text(encoding="utf-8"))[osp.NAME]
        self.assertEqual((cov["fiches_du_sitemap"], cov["fiches_lues"], cov["manquantes"]), (4, 4, []))

    def test_interrupted_sitemap_pass_keeps_what_it_read(self):
        class Interrupting(FixtureFetcher):
            def get(self, url):
                if url.endswith("/post/1942841177189048630"):
                    raise KeyboardInterrupt  # arrêt brutal au milieu du complément
                return super().get(url)

        f = Interrupting({osp.SITEMAP: "osp_sitemap.xml", self.OSP + "/post/ikea-3d-model-download-button": "osp_post.html"})
        known = {scrape.norm_url(self.OSP + p) for p in ("/post/misskey", "/post/JET2ou")}
        with mock.patch.object(scrape, "BATCH", 1), self.assertRaises(KeyboardInterrupt):
            scrape.complete_from_sitemap(osp, f, known, log=lambda *_: None,
                                         sink=lambda batch: store.append_jsonl(scrape.raw_path(osp.NAME), batch))
        kept = store.read_jsonl(scrape.raw_path(osp.NAME))
        self.assertEqual([x["repo"] for x in kept], ["apinanaivot/ikea-3d-model-download-button"])

    def test_sitemap_index_follows_only_repo_sitemaps(self):
        f = FixtureFetcher({bgr.SITEMAP: "bgr_sitemap_index.xml", self.BGR + "/sitemap-repos-1.xml": "bgr_sitemap_repos.xml"})
        urls = scrape.sitemap_urls(bgr, f)
        self.assertEqual(len(urls), 3)
        self.assertIn(self.BGR + "/gsantner/markor", urls)
        self.assertNotIn(self.BGR + "/sitemap-developers.xml", f.calls, "ni les développeurs ni les pages du site")

    def test_changed_site_fails_loudly(self):
        f = FixtureFetcher({osp.SITEMAP: "osp_sitemap.xml", **{self.OSP + p: "robots_osp.txt" for p in
                            ("/post/ikea-3d-model-download-button", "/post/1942841177189048630", "/post/misskey", "/post/JET2ou")}})
        with self.assertRaises(RuntimeError):
            scrape.complete_from_sitemap(osp, f, set(), log=lambda *_: None)

    def test_awesome_list(self):
        items, last = adet.parse_page(fixture("adet_readme.md"))
        repos = [x["repo"] for x in items]
        self.assertEqual(last, 1)
        self.assertEqual(len(repos), len(set(r.lower() for r in repos)), "les « Editor picks » ne doublent pas les rubriques")
        self.assertNotIn("librewolf", " ".join(repos).lower(), "source sur Codeberg : hors catalogue")
        blocky = next(x for x in items if x["repo"] == "0xERR0R/blocky")
        self.assertEqual((blocky["category"], blocky["stars"], blocky["selected_at"]), ("VPN services", 7300, "2026-12-04"))
        self.assertNotIn("`", blocky["description"])
        self.assertIn("getlago/lago", repos)

    def test_awesome_list_new_date_adds_nothing(self):
        f = FixtureFetcher({adet.RAW_README: "adet_readme.md"})
        first = scrape.scrape(adet.NAME, fetcher=f, log=lambda *_: None)
        self.assertEqual(len(first), 15)
        newer = fixture("adet_readme.md").replace("**2026-12-04**", "**2026-12-11**")

        class Newer:
            def get(self, url):
                return newer

        self.assertEqual(scrape.scrape(adet.NAME, fetcher=Newer(), log=lambda *_: None), [], "clé = dépôt : pas de doublon daté")

    def test_github_topics_source(self):
        payload = fixture("github_search_expense_tracker.json").encode("utf-8")
        seen = []

        class Resp(io.BytesIO):
            def __exit__(self, *a):
                return False

        def opener(req, timeout):
            seen.append(req.full_url)
            self.assertEqual(req.get_header("Authorization"), "Bearer jeton")
            return Resp(payload)

        with mock.patch.object(ghtopics, "topics_by_need", lambda: [("finances-personnelles", "expense-tracker")]), \
                mock.patch.object(ghtopics, "DELAY", 0):
            items = ghtopics.collect(log=lambda *_: None, token="jeton", today=dt.date(2026, 12, 5), opener=opener)
        self.assertIn("topic%3Aexpense-tracker+stars%3A%3E%3D500+pushed%3A%3E%3D2025-06", seen[0])
        self.assertEqual([x["besoins"] for x in items], [["finances-personnelles"]] * 3)
        self.assertEqual(items[0]["source_url"], "https://github.com/topics/expense-tracker")
        with mock.patch.dict(os.environ, {"GITHUB_TOKEN": ""}):
            self.assertEqual(ghtopics.collect(log=lambda *_: None), [], "sans jeton : source sautée")
        self.assertNotIn(ghtopics.NAME, CURATED, "sélection mécanique : pas de consensus")
        self.assertIn(adet.NAME, CURATED)

    def test_github_topics_survives_a_timeout(self):
        # Mesuré le 2026-12-05 : un seul délai dépassé (topic help-desk) a fait perdre les 18 topics déjà lus.
        payload = fixture("github_search_expense_tracker.json").encode("utf-8")
        calls, logs = [], []

        class Resp(io.BytesIO):
            def __exit__(self, *a):
                return False

        def opener(req, timeout):
            calls.append(req.full_url)
            if "lent" in req.full_url:
                raise TimeoutError("The read operation timed out")
            return Resp(payload)

        topics = [("support-client", "lent"), ("finances-personnelles", "expense-tracker")]
        with mock.patch.object(ghtopics, "topics_by_need", lambda: topics), mock.patch.object(ghtopics, "DELAY", 0):
            items = ghtopics.collect(log=logs.append, token="jeton", today=dt.date(2026, 12, 5), opener=opener)
        self.assertEqual(len(items), 3, "les topics lus sont gardés")
        self.assertEqual(sum("lent" in u for u in calls), 2, "une seule nouvelle tentative")
        self.assertTrue(any("topic:lent" in m and "sauté" in m for m in logs), logs)
        with mock.patch.object(ghtopics, "topics_by_need", lambda: [topics[0]] * 3 + [topics[1]]), \
                mock.patch.object(ghtopics, "DELAY", 0):
            with self.assertRaises(RuntimeError, msg="plus de la moitié des topics illisibles : échec bruyant"):
                ghtopics.collect(log=logs.append, token="jeton", today=dt.date(2026, 12, 5), opener=opener)

    def test_readme_reports_coverage(self):
        data = self.dir / "data"
        data.mkdir()
        with mock.patch.object(readme, "DATA", data):
            self.assertEqual(readme.coverage_line(), "couverture des sitemaps non mesurée")
            (data / "couverture.json").write_text(json.dumps({osp.NAME: {"fiches_du_sitemap": 3205, "fiches_lues": 3205}}), encoding="utf-8")
            self.assertEqual(readme.coverage_line(), f"fiches des sitemaps lues : 3 205/3 205 sur {osp.NAME}")

    def test_build_skips_posts_without_repo_and_keeps_source_need(self):
        raw = self.dir / "raw"
        raw.mkdir()
        store.write_jsonl(raw / "opensourceprojects.jsonl", [{"source": osp.NAME, "repo": "", "source_url": self.OSP + "/post/z"}])
        store.write_jsonl(raw / "github-topics.jsonl", [{"source": ghtopics.NAME, "repo": "acme/till", "description": "Retail app",
                                                         "besoins": ["caisse-stock"], "selected_at": "2026-12-05"}])
        with mock.patch.object(build, "RAW", raw), mock.patch.object(build, "raw_path", lambda n: raw / (n.split(".")[0] + ".jsonl")):
            repos = build.merge_sources()
        self.assertEqual(list(repos), ["acme/till"])
        self.assertIn("caisse-stock", build.build_project(repos["acme/till"], None)["besoins"])


class TestLicenceClauses(unittest.TestCase):
    def test_no_sale_and_proprietary(self):
        pursenal_like = ("This program is free software: you can redistribute it and/or modify it under the terms of the GNU General "
                         "Public License as published by the Free Software Foundation, version 3 of the License.\n\n"
                         "## Monetization Restriction\n\nYou **may not** sell copies of this software without **explicit written permission**.")
        self.assertEqual(licenses.detect_spdx(pursenal_like), licenses.NO_SALE_ID)
        self.assertEqual(licenses.classify(licenses.NO_SALE_ID), "non-libre")
        self.assertEqual(licenses.detect_spdx("Foo is free for PERSONAL USE ONLY. Contact us for commercial use."), licenses.NO_SALE_ID)
        self.assertEqual(licenses.detect_spdx("# Foo Noncommercial Source License Version 1.1"), licenses.NO_SALE_ID)
        self.assertEqual(licenses.detect_spdx("Foo Proprietary License\nCopyright 2025. All rights reserved."), licenses.PROPRIETARY_ID)
        self.assertEqual(licenses.detect_spdx("# Foo End User License Agreement\nEffective date"), licenses.PROPRIETARY_ID)

    def test_licence_change_notice_is_not_the_first_licence(self):
        # Mesuré le 2026-12-06 : un LICENSE.md qui annonce un changement de licence sortait « MIT », la première
        # licence citée, alors que le code actuel n'est plus libre (l'API GitHub, elle, rendait NOASSERTION).
        notice = ("<sub>« All commits up to and including commit 479d0ad, dated December 9, 2025, remain licensed under the "
                  "MIT License.</br>\nAll commits beginning with commit a95d44d, dated February 11, 2026, are distributed "
                  "under the Sustainable Use License (SUL). »</sub>\n\n<h3>V2 SUSTAINABLE USE LICENCE</h3>\n\n## 1. Definitions\n")
        self.assertEqual(licenses.detect_spdx(notice), licenses.MIXED_ID)
        self.assertEqual(licenses.classify(licenses.MIXED_ID), "inconnue")
        self.assertEqual(licenses.fit("inconnue", "noyau"), 0.0)
        alerts = search.warnings({"licence": licenses.MIXED_ID, "licence_classe": "inconnue"}, "noyau")
        self.assertTrue(any("non libre" in a for a in alerts), alerts)
        busl = "Business Source License 1.1\n\nChange Date: 2030-01-01\nChange License: Apache License, Version 2.0"
        self.assertEqual(licenses.detect_spdx(busl), "BUSL-1.1", "licence non libre citée d'abord : elle reste")
        dual = "MIT License\n\nPermission is hereby granted, free of charge ... Also available under the Apache License, Version 2.0"
        self.assertEqual(licenses.detect_spdx(dual), "MIT", "deux licences libres : la première citée")
        no_sale = notice + "\nYou may not sell the Software or use it for commercial purposes.\n"
        self.assertEqual(licenses.detect_spdx(no_sale), licenses.NO_SALE_ID, "une interdiction explicite tranche : non libre")
        open_core = ("Copyright (c) Foo Inc. Every file is variously licensed under the Apache License Version 2.0, or the "
                     "AGPLv3 License, and a proprietary license for certain enterprise features.")
        self.assertEqual(licenses.detect_spdx(open_core), licenses.MIXED_ID, "open core : pas un logiciel fermé")
        plugins = ("GNU GENERAL PUBLIC LICENSE\nVersion 3, 29 June 2007\n...\nPlugin exception. Plugins that are developed, "
                   "distributed, or used solely for non-commercial purposes are NOT required to be licensed under the GNU GPLv3.")
        self.assertEqual(licenses.detect_spdx(plugins), "GPL-3.0", "une dispense n'est pas une interdiction de vendre")

    def test_licences_read_by_another_detector_are_read_again(self):
        # Mesuré le 2026-12-06 : des licences lues avant une nouvelle règle de détection n'étaient jamais relues
        # (revérification tous les 30 jours seulement), et le catalogue gardait l'ancien verdict.
        now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        fresh = {"repo": "a/b", "git_checked_at": now, "license_file": "LICENSE", "license_detector": licenses.DETECTOR}
        self.assertFalse(enrich.needs_git(fresh, 30))
        self.assertTrue(enrich.needs_git(dict(fresh, license_detector="0123456789ab"), 30))
        self.assertTrue(enrich.needs_git({k: v for k, v in fresh.items() if k != "license_detector"}, 30))
        self.assertFalse(enrich.needs_git(dict(fresh, license_file=None, license_detector=None), 30), "pas de licence à relire")
        self.assertTrue(enrich.needs_git(None, 30))
        self.assertTrue(enrich.needs_git(dict(fresh, git_checked_at="2026-01-01T00:00:00Z"), 30))
        self.assertEqual(licenses._fingerprint(b"a\r\nb\r\n"), licenses._fingerprint(b"a\nb\n"), "CRLF de Windows ignoré")

    def test_standard_sentences_are_not_restrictions(self):
        """Tournures des licences standard voisines d'une interdiction (contrôle fait le 2026-12-05 sur les 33 textes
        de « gh api licenses » : aucun ne déclenche le détecteur ; ces phrases en sont les plus proches)."""
        for sentence in (
            "Neither the name of the copyright holder nor the names of its contributors may be used to endorse or promote "
            "products derived from this software without specific prior written permission.",  # BSD-3
            "You may not impose a license fee, royalty, or other charge for exercise of rights granted under this License, and "
            "you may not initiate litigation alleging that any patent claim is infringed by making, using, selling, offering for "
            "sale, or importing the Program or any portion of it.",  # GPL-3
            "you may not use this file except in compliance with the License.",  # Apache-2.0
            "Permission is hereby granted, free of charge, to any person obtaining a copy of this software, to deal in the "
            "Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, "
            "distribute, sublicense, and/or sell copies of the Software",  # MIT
            "You may use the Work for commercial and non-commercial purposes.",
        ):
            self.assertFalse(licenses.restricts_sale(sentence), sentence[:60])

    def test_notice_forms_and_versioned_ids(self):
        notice = ("This program is free software: you can redistribute it and/or modify it under the terms of the GNU General\n"
                  "Public License as published by the Free Software Foundation, either version 3 of the License, or (at your option)")
        self.assertEqual(licenses.detect_spdx(notice), "GPL-3.0", "notice coupée par un retour à la ligne")
        self.assertEqual(licenses.detect_spdx("Microsoft Public License (Ms-PL)\nThis license governs use"), "MS-PL")
        self.assertEqual(licenses.detect_spdx("MIT\n"), "MIT", "identifiant seul sur sa ligne (repli SPDX)")
        for spdx, cls in (("CC-BY-SA-4.0", "copyleft"), ("CC-BY-4.0", "permissive"), ("CC-BY-NC-ND-4.0", "non-libre"),
                          ("MIT-0", "permissive"), ("PostgreSQL", "permissive"), ("GPL-3.0-or-later", "copyleft"), ("OFL-1.1", "copyleft-faible")):
            self.assertEqual(licenses.classify(spdx), cls, spdx)
        self.assertEqual(licenses.fit("inconnue", "noyau"), 0.0, "non lue = inutilisable pour un fork commercial")

    def test_markdown_licence_files(self):
        # Mesuré le 2026-12-05 : le LICENSE.md d'un outil de collecte de terrain (Apache 2.0 mis en Markdown)
        # sortait « NOASSERTION », le soulignement et l'italique séparant le titre de la version.
        apache = ("Apache License\n==============\n\n_Version 2.0, January 2004_  \n_&lt;<http://www.apache.org/licenses/>&gt;_\n\n"
                  "### Terms and Conditions for use, reproduction, and distribution\n\n#### 1. Definitions\n")
        self.assertEqual(licenses.detect_spdx(apache), "Apache-2.0")
        gpl = "GNU GENERAL PUBLIC LICENSE\n--------------------------\n\n**Version 3, 29 June 2007**\n\n> Copyright (C) 2007\n"
        self.assertEqual(licenses.detect_spdx(gpl), "GPL-3.0")
        self.assertEqual(licenses.detect_spdx("# License\n\nSPDX-License-Identifier: Apache-2.0\n"), "Apache-2.0")
        self.assertEqual(licenses.detect_spdx("BSD-3-Clause\n"), "BSD-3-Clause", "les tirets d'un identifiant restent")


class TestHouseholdTaxonomy(unittest.TestCase):
    def test_grocery_and_recipes_are_not_shops_nor_billing(self):
        desc = "KitchenOwl is a self-hosted grocery list and recipe manager. Add items to your shopping list before you go shopping."
        self.assertEqual(taxonomy.tree_node(desc), ("Productivité & collaboration", "Maison, cuisine, courses"))
        needs = taxonomy.needs_for(desc, ["expense-tracker", "grocery-list"])
        self.assertNotIn("boutique", needs)
        self.assertNotIn("facturation", needs, "un suivi de dépenses n'est pas de la facturation")
        self.assertIn("finances-personnelles", needs, "le suivi de dépenses du foyer reste une vraie fonction")
        self.assertIn("boutique", taxonomy.needs_for("Open source online shopping platform"))
        self.assertIn("boutique", taxonomy.needs_for("Headless shop for small brands", ["shopping-cart"]))
        self.assertIn("facturation", taxonomy.needs_for("Expense management and expense reports for teams"))
        self.assertEqual(taxonomy.tree_node("Online shopping cart for small shops")[1], "E-commerce & boutique")


class TestAmbiguousWords(unittest.TestCase):
    """« agents » et « tickets » seuls ne disent pas le besoin (relevé le 2026-12-06)."""

    def needs(self, q):
        return search.understand(q)["needs"]

    def test_human_agents_are_not_ai(self):
        for q in ("collecte des taxes par des agents collecteurs", "agents de terrain qui encaissent les paiements",
                  "gestion des agents de sécurité et de leurs présences"):
            self.assertNotIn("ia-agents", self.needs(q), q)
        guards = self.needs("planning des agents de sécurité")
        self.assertNotIn("securite", guards, "sécurité des personnes, pas informatique")
        self.assertNotIn("ia-agents", guards)
        self.assertIn("rh", self.needs("gestion des agents de sécurité et de leurs présences"))
        for q in ("agents IA pour répondre aux clients", "framework for AI agents", "plateforme multi-agents",
                  "assistant LLM local", "ia-agents"):
            self.assertIn("ia-agents", self.needs(q), q)
        self.assertIn("securite", self.needs("audit de sécurité et authentification"))

    def test_ticket_senses(self):
        caisse = self.needs("impression des tickets de caisse")
        self.assertIn("caisse-stock", caisse)
        self.assertNotIn("support-client", caisse)
        self.assertNotIn("support-client", self.needs("tickets ou reçus remis par les collecteurs"))
        self.assertIn("support-client", self.needs("système de tickets pour le service informatique"))
        self.assertIn("evenements", self.needs("vente de billets pour un concert"))

    def test_faults_and_complaints_are_support(self):
        u = search.understand("suivi des pannes et réclamations des abonnés d'un fournisseur d'accès internet")
        self.assertEqual(u["needs"], ["support-client"])
        for t in ("subscribers", "isp", "complaints"):
            self.assertIn(t, u["direct"])

    def test_lexicon_expressions_trigger_their_need(self):
        # Mesuré le 2026-12-06 : masquées par le lexique, « gestion de stock » ou « gestion de projet » employées
        # seules ne déclenchaient aucun besoin. Une expression nouvelle doit en déclencher un, ou figurer ici.
        sans_besoin = {"petit budget", "faible budget", "budget serre", "budget limite",  # contraintes, pas des besoins
                       "agent de securite", "agents de securite", "fournisseur d'acces", "fournisseur d'acces internet"}
        for k in taxonomy.lexique():
            if " " in k and k not in sans_besoin:
                self.assertTrue(search.understand(k)["needs"], k)

    def test_ambiguous_words_never_trigger_alone(self):
        for b in taxonomy.besoins():
            for w in b["fr"]:
                self.assertNotIn(w, taxonomy.ambigus(), f"« {w} » est ambigu : le placer dans une expression précise")


class TestPlatformRelevance(unittest.TestCase):
    """Requête « budget » + plateforme android : défauts 2 à 4 relevés le 2026-12-05."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        path = Path(cls.tmp.name) / "i.sqlite"
        mobile = dict(techno="Dart/Flutter", topics=["android"])
        projects = [
            _project("acme/budget-app", "Personal finance budget tracker", **mobile),
            _project("acme/budget-web", "Self-hosted personal finance budget manager", techno="Go"),
            _project("acme/puzzle", "Offline puzzle game for Android", techno="Kotlin/Android"),
            _project("acme/ui-tests", "Mobile UI testing framework for Android", techno="Kotlin/Android"),
            _project("acme/budget-custom", "Personal finance budget tracker for families", licence="NOASSERTION", licence_classe="inconnue", **mobile),
        ]
        for p in projects:
            p["besoins"] = taxonomy.needs_for(p["description"], p["topics"])
        index.build_index(projects, path)
        cls.con = sqlite3.connect(path)

    @classmethod
    def tearDownClass(cls):
        cls.con.close()
        cls.tmp.cleanup()

    def find(self, q, **kw):
        return search.find(q, con=self.con, today=dt.date(2026, 12, 5), **kw)

    def test_platform_word_is_not_a_business_need(self):
        u = search.understand("gestionnaire de budget android")
        self.assertIn("mobile-hors-ligne", u["needs"])
        self.assertEqual(u["needs_plateforme"], ["mobile-hors-ligne"])
        self.assertEqual(search.understand("application mobile hors ligne")["needs_plateforme"], [], "« hors ligne » est un vrai besoin")

    def test_budget_android(self):
        res = self.find("gestionnaire de budget android")
        repos = [r["projet"]["repo"] for r in res["resultats"]]
        self.assertEqual(repos[0], "acme/budget-app")
        self.assertNotIn("acme/puzzle", repos, "bonne techno mais rien du métier demandé")
        self.assertNotIn("acme/ui-tests", repos)
        web = next(r for r in res["resultats"] if r["projet"]["repo"] == "acme/budget-web")
        raw = sum(search.WEIGHTS[k] * v for k, v in web["detail"].items())
        self.assertAlmostEqual(web["score"], round(100 * raw * search.TECH_MISMATCH, 1), delta=0.2, msg="techno demandée absente")
        strict = [r["projet"]["repo"] for r in self.find("gestionnaire de budget android", tech_strict=True)["resultats"]]
        self.assertEqual(strict, ["acme/budget-app", "acme/budget-custom"])

    def test_unknown_licence_sinks_in_core_usage(self):
        res = {r["projet"]["repo"]: r["score"] for r in self.find("gestionnaire de budget android")["resultats"]}
        self.assertLess(res["acme/budget-custom"], res["acme/budget-app"] * 0.85)
        ref = [r["projet"]["repo"] for r in self.find("gestionnaire de budget android", usage="reference")["resultats"]]
        self.assertIn("acme/budget-custom", ref[:2], "en lecture seule, la licence ne pénalise pas")

    def test_requested_framework_matches_family(self):
        # Appli Flutter dont le pubspec.yaml n'est pas à la racine : framework non détecté, famille connue.
        cashew_like = _project("acme/cashew-like", "Budget", techno="Dart/Flutter", frameworks=[], langage="Dart")
        self.assertEqual(search.stack_fit(cashew_like, ["Flutter"], None), 1.0)
        self.assertEqual(search.stack_fit(_project("acme/go", "Budget", techno="Go"), ["Flutter"], None), 0.15)

    def test_platform_is_recognised_by_what_the_repo_says(self):
        u = search.understand("éditeur de notes android")
        self.assertEqual(u["platforms"], ["android"])
        java_app = _project("acme/notes", "Markdown notes editor for Android", techno="Java")
        self.assertEqual(search.stack_fit(java_app, u["techs"], None, u["platforms"]), 1.0, "appli Android écrite en Java")
        tagged = _project("acme/money", "Money manager", techno="Java", topics=["android-app"])
        self.assertEqual(search.stack_fit(tagged, u["techs"], None, u["platforms"]), 1.0)
        web = _project("acme/web", "Self-hosted finance app with a mobile-friendly UI", techno="Go", topics=["mobile"])
        self.assertEqual(search.stack_fit(web, u["techs"], None, u["platforms"]), 0.15)
        self.assertEqual(search.understand("x", tech=["Android"])["platforms"], ["android"])

    def test_platform_only_query_keeps_platform_apps(self):
        repos = [r["projet"]["repo"] for r in self.find("application android")["resultats"]]
        self.assertIn("acme/puzzle", repos, "sans besoin métier, la plateforme suffit")


class TestRealCatalog(unittest.TestCase):
    """Garde-fous sur le catalogue livré (ignorés s'il n'existe pas encore)."""

    def test_catalog_shape(self):
        path = Path(__file__).resolve().parent.parent / "data" / "projects.jsonl"
        if not path.exists():
            self.skipTest("catalogue absent")
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        self.assertGreater(len(rows), 1000)
        self.assertEqual(len({r["repo"].lower() for r in rows}), len(rows), "pas de doublon")
        self.assertTrue(all(r["licence_classe"] in licenses.CLASS_LABEL for r in rows))


if __name__ == "__main__":
    unittest.main()
