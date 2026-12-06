"""Classement : domaine > sous-domaine (un seul, pour la navigation), besoins (plusieurs), pile technique."""
import json
import re
from functools import lru_cache

from .store import DATA

# Domaine principal : premier motif trouvé gagne (l'ordre est la priorité). Sert au README et à l'arbre.
TREE = [
    # En tête : une appli de budget écrit souvent « expense », qui l'enverrait sinon en facturation.
    ("Commerce & finance", "Finances personnelles, budget", r"personal.financ|\bbudget(s|ing)? ?(app|tracker|manager|planner)|manage (a|your)( \w+)? budget|\bbudget your\b|money.?manag|financ\w* (manager|tracker)|expenses?.?track|net.?worth|wealth.?(manag|track)|savings? goals?|subscriptions? track|(share|split)\w* (the )?(expenses|bills|costs)|splitwise"),
    # « expense tracker », « split expenses » : dépenses personnelles ou partagées, pas de la comptabilité.
    ("Commerce & finance", "Facturation, comptabilité, ERP", r"invoic|accounting|bookkeep|\berp\b|ledger|expense(?!s?[ -]?(track|shar|split))|\btax(es)?\b|payroll"),
    ("Commerce & finance", "Paiement & fintech", r"payment|\bpos\b|point of sale|\bwallets?\b(?! card)|stripe|mobile money|checkout|billing|\bcrypto(currenc\w+)?\b|bitcoin|blockchain|\bdefi\b|ethereum"),
    # Avant l'e-commerce : une liste de courses ou un carnet de recettes n'est pas une boutique (« shopping list »).
    ("Productivité & collaboration", "Maison, cuisine, courses", r"recipe (manager|book|keeper|organi[sz]er|app)|managing recipes|meal.?plan|grocer(y|ies)|shopping.?lists?"),
    ("Commerce & finance", "E-commerce & boutique", r"e-?commerce|\bshops?\b|online shopping|shopping[ -](cart|mall|site|platform|experience)|storefront|online store|marketplace|\bcart\b|shopify|woocommerce|inventory management|product catalog"),
    ("Commerce & finance", "Trading & marchés", r"trading|\bstock (market|analysis|trading)|\bquant(itative)?\b|backtest|market data|forex"),
    ("Éducation & savoirs", "Apprentissage, LMS, école", r"\blms\b|e-?learning|online course|\bcourses?\b|education|\bteach|student|school|classroom|\bquiz|flashcard|\bexams?\b|curriculum|university"),
    ("Relation client & ventes", "CRM, support, prise de RDV", r"\bcrm\b|customer support|helpdesk|help desk|ticket|booking|appointment|scheduling|reservation|live chat|chatwoot"),
    ("Relation client & ventes", "Messagerie (WhatsApp, SMS, e-mail)", r"whatsapp|telegram|\bsms\b|e-?mail|newsletter|smtp|imap|inbox|mailing|notification|push notif|messag"),
    ("Relation client & ventes", "Marketing, SEO, réseaux sociaux", r"\bseo\b|marketing|social media|instagram|tiktok|twitter|linkedin|\bads\b|advertis|growth|affiliate"),
    ("Contenu & médias", "Sites, CMS, no-code", r"\bcms\b|website builder|static site|\bblog|landing page|page builder|no-?code|low-?code|wordpress|headless|form builder|\bforms?\b|survey"),
    ("Contenu & médias", "Vidéo, audio, image", r"video|audio|music|podcast|image edit|photo|camera|ffmpeg|live ?stream|subtitle|transcri|\btts\b|text-to-speech|speech|voice|\bocr\b|\bpdf\b|\bgif\b|media server|jellyfin|plex"),
    ("Santé, agriculture & secteurs", "Santé, agriculture, géo, énergie", r"health|medical|clinic|hospital|patient|fitness|agri|\bfarm|\bcrop|weather|climate|\bmaps?\b|\bgis\b|geospatial|\bgps\b|energy|solar|\biot\b|sensor|home ?assistant|smart home"),
    ("Éducation & savoirs", "Ressources, guides, listes", r"awesome|cheat ?sheet|roadmap|interview|tutorial|\bguide|handbook|free books|learning resources|collection of|curated list|list of"),
    ("IA & agents", "Agents, assistants, LLM", r"\bagents?\b|\bllm|\bgpt|claude|gemini|openai|copilot|chatbot|assistant|prompt|\brag\b|retrieval|\bmcp\b|\bskills?\b|model context|ollama|local model|inference|fine-?tun|embedding|vector|transformer|diffusion|deepfake|face swap|\bai\b|machine learning|neural|deep learning|\bnlp\b"),
    ("Productivité & collaboration", "Notes, docs, gestion de projet", r"\bnotes?\b|notion|wiki|knowledge base|document|\bdocs\b|todo|\btasks?\b|kanban|project management|whiteboard|productivity|time track|password manager|bookmark|read later|\brss\b|calendar"),
    ("Données & infrastructure", "Bases de données, analytics", r"database|\bsql\b|postgres|mysql|sqlite|redis|mongo|clickhouse|data ?warehouse|\betl\b|analytics|dashboard|\bbi\b|visuali[sz]|spreadsheet|\bcsv\b|\bjson\b|\bquery"),
    ("Données & infrastructure", "Auto-hébergement, DevOps, réseau", r"self-?host|docker|kubernetes|\bk8s\b|deploy|server|cloud|devops|ci/cd|monitor|observab|\blog(s|ging)\b|proxy|\bvpn\b|network|\bdns\b|backup|storage|\bs3\b|homelab|\bnas\b"),
    ("Sécurité", "Cybersécurité, vie privée", r"secur|pentest|osint|vulnerab|exploit|malware|privacy|encrypt|\bauth|password|\b2fa\b|firewall|forensic|red team|\bctf\b"),
    ("Développement logiciel", "Outils dev, CLI, frameworks", r"\bcli\b|terminal|shell|editor|\bide\b|vscode|neovim|\bvim\b|\bgit\b|github|framework|library|\bsdk\b|\bapi\b|compiler|runtime|testing|debug|lint|typescript|react|\bvue\b|svelte|\bui\b|component|\bcss\b|tailwind|design system|figma|\bfont|\bicons?\b|android|\bios\b|mobile|flutter|swift|kotlin|electron|tauri|\bgames?\b|emulator|engine"),
]
TREE = [(d, s, re.compile(p, re.I)) for d, s, p in TREE]
DEFAULT_NODE = ("Divers & expérimental", "Divers")

# Langage principal -> famille technique
LANG_FAMILY = {
    "Python": "Python", "Jupyter Notebook": "Python", "TypeScript": "JavaScript/TypeScript", "JavaScript": "JavaScript/TypeScript",
    "Vue": "JavaScript/TypeScript", "Svelte": "JavaScript/TypeScript", "HTML": "JavaScript/TypeScript", "CSS": "JavaScript/TypeScript",
    "Astro": "JavaScript/TypeScript", "Rust": "Rust", "Go": "Go", "PHP": "PHP", "Blade": "PHP", "Swift": "Swift/iOS", "Objective-C": "Swift/iOS",
    "Kotlin": "Kotlin/Android", "Dart": "Dart/Flutter", "C++": "C/C++", "C": "C/C++", "Java": "Java", "C#": "C#/.NET", "Ruby": "Ruby",
    "Elixir": "Elixir", "Zig": "Zig", "Lua": "Lua", "Shell": "Shell", "PowerShell": "Shell",
}

# Fichiers à la racine du dépôt -> (famille, framework). Plus fiable que la description.
FILE_SIGNS = [
    ("artisan", ("PHP", "Laravel")), ("wp-config-sample.php", ("PHP", "WordPress")), ("wp-content", ("PHP", "WordPress")),
    ("symfony.lock", ("PHP", "Symfony")), ("composer.json", ("PHP", None)),
    ("manage.py", ("Python", "Django")), ("pyproject.toml", ("Python", None)), ("requirements.txt", ("Python", None)), ("setup.py", ("Python", None)),
    ("next.config.js", ("JavaScript/TypeScript", "Next.js")), ("next.config.mjs", ("JavaScript/TypeScript", "Next.js")), ("next.config.ts", ("JavaScript/TypeScript", "Next.js")),
    ("nuxt.config.ts", ("JavaScript/TypeScript", "Nuxt")), ("svelte.config.js", ("JavaScript/TypeScript", "SvelteKit")), ("astro.config.mjs", ("JavaScript/TypeScript", "Astro")),
    ("nest-cli.json", ("JavaScript/TypeScript", "NestJS")), ("deno.json", ("JavaScript/TypeScript", "Deno")), ("bun.lockb", ("JavaScript/TypeScript", "Bun")),
    ("package.json", ("JavaScript/TypeScript", None)),
    ("pubspec.yaml", ("Dart/Flutter", "Flutter")), ("go.mod", ("Go", None)), ("Cargo.toml", ("Rust", None)),
    ("Gemfile", ("Ruby", None)), ("config.ru", ("Ruby", "Rails")), ("mix.exs", ("Elixir", "Phoenix")),
    ("pom.xml", ("Java", "Maven")), ("build.gradle", ("Java", "Gradle")), ("build.gradle.kts", ("Kotlin/Android", "Gradle")),
    ("Package.swift", ("Swift/iOS", None)), ("CMakeLists.txt", ("C/C++", None)), ("build.zig", ("Zig", None)),
]
DEPLOY_SIGNS = {"docker-compose.yml": "docker-compose", "docker-compose.yaml": "docker-compose", "compose.yml": "docker-compose",
                "compose.yaml": "docker-compose", "Dockerfile": "Dockerfile", "helm": "Helm", "fly.toml": "Fly.io", "render.yaml": "Render",
                "vercel.json": "Vercel", "netlify.toml": "Netlify", "app.json": "Heroku", "railway.json": "Railway"}

TEXT_TECH = [("Python", r"python|django|flask|fastapi"), ("JavaScript/TypeScript", r"typescript|javascript|node\.?js|react|next\.?js|\bvue\b|svelte|\bdeno\b|\bbun\b"),
             ("Rust", r"\brust\b"), ("Go", r"\bgolang\b|\bgo\b(?! to)"), ("PHP", r"\bphp\b|laravel|wordpress|symfony"), ("Swift/iOS", r"\bswift\b|\bios\b|macos"),
             ("Kotlin/Android", r"kotlin|android"), ("Dart/Flutter", r"flutter|\bdart\b"), ("C/C++", r"c\+\+|\bcpp\b"), ("Java", r"\bjava\b|spring boot"), ("C#/.NET", r"c#|\.net\b")]
TEXT_TECH = [(t, re.compile(p, re.I)) for t, p in TEXT_TECH]
HEAVY = re.compile(r"\bgpu\b|cuda|kubernetes|\bk8s\b|\b\d{2,}\s?gb\b|a100|h100|cluster", re.I)


@lru_cache(maxsize=1)
def besoins():
    data = json.loads((DATA / "besoins.json").read_text(encoding="utf-8"))["besoins"]
    for b in data:
        b["_rx"] = re.compile("|".join(b["en"]), re.I)
        b["_topics_exclus"] = {t.lower() for t in b.get("topics_exclus", [])}
    return data


@lru_cache(maxsize=1)
def lexique():
    """Mots français (sans accents) -> termes anglais des dépôts."""
    return json.loads((DATA / "besoins.json").read_text(encoding="utf-8")).get("lexique", {})


@lru_cache(maxsize=1)
def ambigus():
    """Mots qui, seuls, ne désignent aucun besoin : « agents » (d'IA ou de terrain ?), « tickets » (de support ou
    de caisse ?). Seules leurs formes précises, rangées dans les listes « fr », déclenchent un besoin."""
    return json.loads((DATA / "besoins.json").read_text(encoding="utf-8")).get("ambigus", [])


def tree_node(text, topics=()):
    """Domaine tiré de la prose ; les topics GitHub ne servent qu'à classer ce que la prose laisse en « Divers »."""
    for d, s, rx in TREE:
        if rx.search(text):
            return d, s
    for d, s, rx in TREE:
        if any(rx.match(t) for t in topics):
            return d, s
    return DEFAULT_NODE


def needs_for(text, topics=()):
    """Besoins tirés de la prose (description, titre, nom), puis des topics GitHub lus comme des étiquettes.

    Mesuré le 2026-12-05, premier enrichissement GraphQL : versés dans le texte, les topics changeaient le
    domaine de 675 dépôts sur 4 264 et apportaient jusqu'à 64 % des étiquettes d'un besoin, souvent par un
    fragment (« machine-learning » → éducation via « e.?learning », « data-warehouse » → caisse-stock). Un
    topic ne compte donc que si le motif le prend dès son début, et hors des étiquettes trop générales
    listées dans « topics_exclus » (data/besoins.json)."""
    return [b["id"] for b in besoins()
            if b["_rx"].search(text) or any(b["_rx"].match(t) and t.lower() not in b["_topics_exclus"] for t in topics)]


def tech_for(language, files, text):
    """Retourne (famille, frameworks[], déploiement[])."""
    files = set(files or [])
    family, frameworks = None, []
    for f, (fam, fw) in FILE_SIGNS:
        if f in files:
            family = family or fam
            if fw and fw not in frameworks:
                frameworks.append(fw)
    lang_family = LANG_FAMILY.get(language or "")
    if lang_family:
        family = lang_family  # le langage principal (GitHub) prime sur l'outillage JS présent partout
    if not family:
        for t, rx in TEXT_TECH:
            if rx.search(text):
                family = t
                break
    deploy = sorted({v for k, v in DEPLOY_SIGNS.items() if k in files})
    return family or "Non précisé", frameworks, deploy


def hosting_hint(family, frameworks, deploy, text):
    """Indication grossière du coût d'hébergement (Afrique : budget serveur serré)."""
    if HEAVY.search(text):
        return "lourd"
    if family in ("PHP",) or "WordPress" in frameworks:
        return "mutualisé possible"
    if family in ("Go", "Rust", "Zig"):
        return "binaire léger"
    if family in ("Swift/iOS", "Kotlin/Android", "Dart/Flutter"):
        return "application mobile"
    if deploy:
        return "VPS (Docker)"
    return "à évaluer"
