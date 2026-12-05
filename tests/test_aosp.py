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

from aosp import evaluate, fetch, index, journal, licenses, readme, scrape, search, store, taxonomy
from aosp.dom import parse
from aosp.sources import bgr, github_slug, osp, stars_to_int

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
                first = scrape.scrape("opensourceprojects.dev", fetcher=FakeFetcher(), log=lambda *_: None, max_pages=1)
                self.assertEqual(len(first), 12)
                FakeFetcher.calls = 0
                again = scrape.scrape("opensourceprojects.dev", fetcher=FakeFetcher(), log=lambda *_: None)
                self.assertEqual(again, [])
                self.assertEqual(FakeFetcher.calls, 2, "arrêt après 2 pages sans nouveauté")
            finally:
                scrape.raw_path = old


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
