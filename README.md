# Awesome Open Source Projet [![Awesome](https://awesome.re/badge.svg)](https://awesome.re)

> Ne jamais commencer un projet de zéro. 5163 dépôts open source repérés par [opensourceprojects.dev](https://www.opensourceprojects.dev), [bestgithubrepositories.com](https://bestgithubrepositories.com) et [awesome-digital-escape-tools](https://github.com/abdomk1998/awesome-digital-escape-tools), complétés par des topics GitHub choisis besoin par besoin, classés par **besoin**, **technologie** et **licence**, avec un moteur de recherche en ligne de commande pour trouver la meilleure référence de départ.

Catalogue mis à jour le 2026-12-14 · 5163 dépôts vérifiés (licence, dernier commit) · fiches des sitemaps lues : 2 194/2 194 sur bestgithubrepositories.com et 3 269/3 269 sur opensourceprojects.dev · tri par défaut : licence utilisable, activité, popularité.

## Trouver une référence en 10 secondes

```bash
git clone https://github.com/auceps-dev-team/Awesome-Open-source-projet && cd Awesome-Open-source-projet
python -m aosp find "facturation pour PME avec mobile money" --profil auceps
python -m aosp brief "prise de rendez-vous pour salons de coiffure" > fiche.md   # fiche de départ en 4 questions
```

Python 3.10+ et rien d'autre : pas de dépendance à installer. Options utiles : `--usage noyau|pile|reference`, `--tech Laravel`, `--licence permissive`, `--actif 12`, `--json`.

| Critère | D'où vient l'information | Poids |
|---|---|---|
| Besoin | Mots du client (FR) traduits vers les motifs cherchés dans la description des projets ; les topics GitHub comptent comme étiquettes. Voir [data/besoins.json](data/besoins.json) | 45 % (pertinence) |
| Licence | Fichier LICENSE du dépôt ou API GitHub, classé selon l'usage visé | 15 % |
| Activité | Date du dernier commit, archivage | 15 % |
| Popularité | Étoiles GitHub | 10 % |
| Technologie | Langage principal et fichiers racine (composer.json, artisan, go.mod…) comparés au profil d'équipe | 10 % |
| Consensus | Retenu par au moins deux sélections (les deux sites, la liste awesome) | 5 % |

Les **usages** : `noyau` (forker et vendre : licences non libres et dépôts sans licence exclus), `pile` (dépendance), `reference` (s'inspirer sans copier : tout est permis à la lecture).

## Avec Claude Code

Ce dépôt contient un [CLAUDE.md](CLAUDE.md), un skill [`find-reference`](.claude/skills/find-reference/SKILL.md) et une commande `/reference`. Avant tout nouveau projet, Claude Code cherche la meilleure base ici, répond aux 4 questions de direction ([docs/QUESTIONS.md](docs/QUESTIONS.md)) et consigne son choix dans le [journal](docs/journal/README.md).

## Sommaire

- [Par besoin](liste/par-besoin.md)
- [Commerce & finance](#commerce--finance) (191)
- [Relation client & ventes](#relation-client--ventes) (329)
- [Santé, agriculture & secteurs](#santé-agriculture--secteurs) (110)
- [Éducation & savoirs](#éducation--savoirs) (340)
- [Contenu & médias](#contenu--médias) (643)
- [Productivité & collaboration](#productivité--collaboration) (245)
- [Données & infrastructure](#données--infrastructure) (609)
- [Sécurité](#sécurité) (120)
- [IA & agents](#ia--agents) (1408)
- [Développement logiciel](#développement-logiciel) (778)
- [Divers & expérimental](#divers--expérimental) (282)
- [Méthode et limites](docs/METHODE.md)
- [Contribuer](CONTRIBUTING.md)


## Commerce & finance

191 projets · [liste complète](liste/commerce-finance.md)

### Facturation, comptabilité, ERP

- [YunaiV/ruoyi-vue-pro](https://github.com/YunaiV/ruoyi-vue-pro) - 🔥 官方推荐 🔥 RuoYi-Vue 全新 Pro 版本，优化重构所有功能。基于 Spring Boot + MyBatis Plus + Vue & Element 实现的后台管理系统 + 微信小程序，支持 RBAC 动态权限、数据权限、SaaS 多租户、Flowable 工作流、三方登录、支付、短信、商城、C… `MIT` · Java/Maven · ★40.8k · 2026-12
- [aureuserp/aureuserp](https://github.com/aureuserp/aureuserp) - Free and Open Source ERP software. `MIT` · PHP/Laravel · ★12.3k · 2026-12
- [odoo/odoo](https://github.com/odoo/odoo) - Odoo. Open Source Apps To Grow Your Business. `LGPL-2.1` · Python · ★56.3k · 2026-12
- [vas3k/TaxHacker](https://github.com/vas3k/TaxHacker) - Self-hosted AI accounting app. LLM analyzer for receipts, invoices, transactions with custom prompts and categories. `MIT` · JavaScript/TypeScript/Next.js · ★6.9k · 2026-11
- [n8n-io/nod](https://github.com/n8n-io/nod) - It chases invoices, preps your calls and cancels trials, on real websites. `Apache-2.0` · JavaScript/TypeScript · ★6.8k · 2026-12
- [ledger/ledger](https://github.com/ledger/ledger) - Double-entry accounting system with a command-line reporting interface. `BSD-3-Clause` · C/C++ · ★6.1k · 2026-12
- [InvoicePlane/InvoicePlane](https://github.com/InvoicePlane/InvoicePlane) - A self-hosted open source application for managing your invoices, clients and payments. `MIT` · PHP · ★3.3k · 2026-12
- [Django-CRM/Django-CRM](https://github.com/Django-CRM/Django-CRM) - BottleCRM: free, open-source (MIT) Django CRM with sales, support tickets and invoicing in one app. Unlimited users; self-host or use the hosted app. `MIT` · Python · ★2.5k · 2026-12

### Paiement & fintech

- [bitcoin/bitcoin](https://github.com/bitcoin/bitcoin) - Bitcoin Core connects to the Bitcoin peer-to-peer network to download and fully validate blocks and transactions. It also includes a wallet and graphical use… `MIT` · C/C++ · ★91.1k · 2026-12
- [juspay/hyperswitch](https://github.com/juspay/hyperswitch) - Open source, composable payments platform  PCI compliant  SaaS and Self-host options  Enables connectivity to multiple payment, payout, fraud, vault and toke… `Apache-2.0` · Rust · ★46k · 2026-12
- [wasp-lang/open-saas](https://github.com/wasp-lang/open-saas) - A 100% free modern JS SaaS boilerplate (React, NodeJS, Prisma). Full-featured: Auth (email, google, github, slack, MS), Email sending, Background jobs, Landi… `MIT` · JavaScript/TypeScript · ★16.5k · 2026-12
- [polarsource/polar](https://github.com/polarsource/polar) - Polar — A billing platform for the intelligence era. `Apache-2.0` · Python · ★10.5k · 2026-12
- [markdoc/markdoc](https://github.com/markdoc/markdoc) - A powerful, flexible, Markdown-based authoring framework. `MIT` · JavaScript/TypeScript · ★8.5k · 2026-12
- [btcpayserver/btcpayserver](https://github.com/btcpayserver/btcpayserver) - Accept Bitcoin payments. Free, open-source & self-hosted, Bitcoin payment processor. `MIT` · C#/.NET · ★7.9k · 2026-12
- [BlockRunAI/ClawRouter](https://github.com/BlockRunAI/ClawRouter) - The agent-native LLM router for autonomous agents. Every frontier model behind one wallet, 1ms local routing, USDC payments on Base & Solana via x402. `MIT` · JavaScript/TypeScript · ★6.7k · 2026-12
- [unicity-sphere/sphere-sdk](https://github.com/unicity-sphere/sphere-sdk) - The SDK for autonomous economic agents. Give an agent an identity, a wallet, and the ability to find, negotiate with, and settle with other agents - peer-to-… `MIT` · JavaScript/TypeScript · ★5.4k · 2026-11

### Trading & marchés

- [microsoft/qlib](https://github.com/microsoft/qlib) - Qlib is an AI-oriented Quant investment platform that aims to use AI tech to empower Quant Research, from exploring ideas to implementing productions. Qlib s… `MIT` · Python · ★50.9k · 2026-12
- [HKUDS/Vibe-Trading](https://github.com/HKUDS/Vibe-Trading) - Vibe-Trading: Your Personal Trading Agent. `MIT` · Python · ★39.6k · 2026-12
- [TNT-Likely/PanWatch](https://github.com/TNT-Likely/PanWatch) - PanWatch , AI stock monitoring for A-shares, HK & US markets, powered by TradingAgents. Portfolio insights, real-time alerts & automated reports.｜盯盘侠：覆盖 A股/港… `MIT` · Python · ★2.6k · 2026-12
- [UFund-Me/Qbot](https://github.com/UFund-Me/Qbot) - Qbot is an AI-oriented automated quantitative investment platform, which aims to realize the potential, empower AI technologies in quantitative investment. `MIT` · Python · ★18.9k · 2026-03
- [Fincept-Corporation/FinceptTerminal](https://github.com/Fincept-Corporation/FinceptTerminal) - FinceptTerminal is a modern finance application offering advanced market analytics, investment research, and economic data tools, designed for interactive ex… `AGPL-3.0` · C/C++ · ★34.5k · 2026-11
- [TauricResearch/TradingAgents](https://github.com/TauricResearch/TradingAgents) - TradingAgents is a multi-agent trading framework that mirrors the dynamics of real-world trading firms. By deploying specialized LLM-powered agents: from fun… `Apache-2.0` · JavaScript/TypeScript · ★125.2k · 2026-12
- [openbq-org/OpenBB](https://github.com/openbq-org/OpenBB) - Open Data Platform for analysts, quants and AI agents. `Apache-2.0` · Python · ★76.1k · 2026-11
- [ZhuLinsen/daily_stock_analysis](https://github.com/ZhuLinsen/daily_stock_analysis) - LLM-powered multi-market stock analysis system with multi-source market data, real-time news, decision dashboard, automated notifications, and cost-free sche… `MIT` · Python · ★76k · 2026-12

### Finances personnelles, budget

- [actualbudget/actual](https://github.com/actualbudget/actual) - A local-first personal finance app. `MIT` · JavaScript/TypeScript · ★30.7k · 2026-12
- [mayswind/ezbookkeeping](https://github.com/mayswind/ezbookkeeping) - EzBookkeeping is an open source, powerful, self-hosted personal finance app that is easy to use. `MIT` · Go · ★6.2k · 2026-12
- [Volmarg/personal-management-system](https://github.com/Volmarg/personal-management-system) - Your web application for managing personal data. `MIT` · PHP/Symfony · ★4.2k · 2026-12
- [spliit-app/spliit](https://github.com/spliit-app/spliit) - Free and Open Source Alternative to Splitwise. Share expenses with your friends and family. `MIT` · JavaScript/TypeScript/Next.js · ★3.1k · 2026-12
- [kevinschaich/mintable](https://github.com/kevinschaich/mintable) - 🍃 Automate your personal finances – for free, with no ads, and no data collection. `MIT` · JavaScript/TypeScript · ★1.6k · 2026-10
- [oss-apps/split-pro](https://github.com/oss-apps/split-pro) - Open source alternative to Splitwise. `MIT` · JavaScript/TypeScript/Next.js · ★1.5k · 2026-12
- [RIP-Comm/sossoldi](https://github.com/RIP-Comm/sossoldi) - "Sossoldi" is a wealth management / personal finance / Net Worth tracking app, made with Flutter. `MIT` · Dart/Flutter/Flutter · ★1.4k · 2026-11
- [surajverma/homehub](https://github.com/surajverma/homehub) - Self-hosted family dashboard with shared notes, shopping lists, chore tracker, expense tracker, media downloader, and more — all on your local network. `MIT` · Python · ★1.3k · 2026-11

### E-commerce & boutique

- [medusajs/medusa](https://github.com/medusajs/medusa) - The world's most flexible commerce platform for agents and developers. `MIT` · JavaScript/TypeScript · ★37.6k · 2026-12
- [phuryn/pm-skills](https://github.com/phuryn/pm-skills) - PM Skills Marketplace: 100+ agentic skills, commands, and plugins — from discovery to strategy, execution, launch, and growth. `MIT` · Non précisé · ★28.5k · 2026-11
- [bagisto/bagisto](https://github.com/bagisto/bagisto) - Open Source eCommerce & Multi-Vendor Marketplace Platform Built with Laravel for Enterprise-Scale Commerce, Supporting 10M+ SKUs. `MIT` · PHP/Laravel · ★28.5k · 2026-12
- [OthmanAdi/planning-with-files](https://github.com/OthmanAdi/planning-with-files) - Persistent file-based planning for AI coding agents and long-running tasks. Crash-proof markdown plans, session recovery after /clear and compaction, per-tur… `MIT` · Shell · ★28.4k · 2026-12
- [GoogleCloudPlatform/microservices-demo](https://github.com/GoogleCloudPlatform/microservices-demo) - Sample cloud-first application with 10 microservices showcasing Kubernetes, Istio, and gRPC. `Apache-2.0` · Go · ★21.2k · 2026-11
- [experientiallabs/experiential](https://github.com/experientiallabs/experiential) - Experiential is the open source, zero markup gateway for BYOK, self-hosted and 1000+ marketplace models. It learns from your traffic to cut costs, recommend… `Apache-2.0` · Python · ★21.2k · 2026-12
- [apify/apify-mcp-server](https://github.com/apify/apify-mcp-server) - The Apify Model Context Protocol (MCP) server at mcp.apify.com enables your AI agents to extract data from social media, search engines, maps, e-commerce sit… `MIT` · JavaScript/TypeScript · ★19.3k · 2026-12
- [spree/spree](https://github.com/spree/spree) - Open Source Platform for DTC, B2B Commerce, Marketplaces & Omnichannel. REST APIs, TypeScript SDKs, and production-ready Next.js storefront. Self-host it. Ow… `BSD-3-Clause` · Ruby · ★15.9k · 2026-12

## Relation client & ventes

329 projets · [liste complète](liste/relation-client-ventes.md)

### Messagerie (WhatsApp, SMS, e-mail)

- [openclaw/openclaw](https://github.com/openclaw/openclaw) - Open-source personal AI assistant that runs locally across messaging platforms, voice interfaces, live canvas workspaces, and self-hosted automation tools. `MIT` · JavaScript/TypeScript · ★395.7k · 2026-12
- [bytedance/deer-flow](https://github.com/bytedance/deer-flow) - An open-source long-horizon SuperAgent harness that researches, codes, and creates. With the help of sandboxes, memories, tools, skill, subagents and message… `MIT` · Python · ★86.1k · 2026-12
- [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) - 65+ marketing skills for AI coding agents, from cold email to CRO. `MIT` · JavaScript/TypeScript · ★64.4k · 2026-12
- [appwrite/appwrite](https://github.com/appwrite/appwrite) - The open-source cloud for agents & devs. Including Auth, Databases, Storage, Functions, Messaging, Hosting, Realtime, WAF and more. `BSD-3-Clause` · JavaScript/TypeScript · ★58.9k · 2026-12
- [TryGhost/Ghost](https://github.com/TryGhost/Ghost) - Open-source publishing platform and headless CMS for blogs, newsletters, memberships, and professional content publishing. `MIT` · JavaScript/TypeScript · ★56k · 2026-12
- [mattermost/mattermost](https://github.com/mattermost/mattermost) - Mattermost is an open source platform for secure collaboration across the entire software development lifecycle.. `MIT` · JavaScript/TypeScript · ★39.8k · 2026-12
- [permissionlesstech/bitchat](https://github.com/permissionlesstech/bitchat) - Bluetooth mesh chat, IRC vibes. `Unlicense` · Swift/iOS · ★37.3k · 2026-12
- [nanocoai/nanoclaw](https://github.com/nanocoai/nanoclaw) - Your own always-on AI assistant: self-hosted, open source, lightweight. Each agent runs in its own container on your machine, on the harness you choose (Clau… `MIT` · JavaScript/TypeScript · ★31.2k · 2026-12

### Marketing, SEO, réseaux sociaux

- [sherlock-project/sherlock](https://github.com/sherlock-project/sherlock) - Hunt down social media accounts by username across social networks. `MIT` · Python · ★121.1k · 2026-12
- [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo) - Universal SEO skill for Claude Code. 26 sub-skills + 19 sub-agents covering technical SEO, E-E-A-T, schema, GEO/AEO and more. `MIT` · Python · ★34.7k · 2026-12
- [every-app/open-seo](https://github.com/every-app/open-seo) - OpenSEO is an SEO tool for the people. If tools like Semrush or Ahrefs are too expensive or bloated, OpenSEO is a pay-as-you-go alternative that you actually… `MIT` · JavaScript/TypeScript · ★29.7k · 2026-12
- [zhouxiaoka/autoclip](https://github.com/zhouxiaoka/autoclip) - AutoClip｜The open-source OpusClip alternative — local-first AI clipping & MCP server, zero subscriptions. 一个链接，一键出片。开源 AI 视频剪辑桌面工具，将播客、访谈、课程等长视频自动剪成短视频，生成字幕、… `MIT` · Python · ★22.1k · 2026-12
- [nexu-io/openmotion](https://github.com/nexu-io/openmotion) - The open-source Claude Motion & CapCut alternative. Turn a reference video into editable motion graphics with your brand kit. Export MP4s for YouTube, YouTub… `Apache-2.0` · JavaScript/TypeScript · ★18.8k · 2026-12
- [TheCraigHewitt/seomachine](https://github.com/TheCraigHewitt/seomachine) - A specialized Claude Code workspace for creating long-form, SEO-optimized blog content for any business. This system helps you research, write, analyze, and… `MIT` · Python · ★7.7k · 2026-10
- [omlahore/RemoveMacAI](https://github.com/omlahore/RemoveMacAI) - Debloat macOS: turn off Apple Intelligence, analytics, ads and pop-ups. A native app and CLI, and every change can be undone. `MIT` · Swift/iOS · ★6.5k · 2026-12
- [nowork-studio/notfair-plugin](https://github.com/nowork-studio/notfair-plugin) - Open-source SEO, GEO, and marketing skills for AI agents. `MIT` · Python · ★4.4k · 2026-12

### CRM, support, prise de RDV

- [calcom/cal.diy](https://github.com/calcom/cal.diy) - Scheduling infrastructure for absolutely everyone. `MIT` · JavaScript/TypeScript · ★50.6k · 2026-11
- [chatwoot/chatwoot](https://github.com/chatwoot/chatwoot) - Open-source live-chat, email support, omni-channel desk. An alternative to Intercom, Zendesk, Salesforce Service Cloud etc. 🔥💬. `MIT` · Ruby/Rails · ★41k · 2026-12
- [tokio-rs/tokio](https://github.com/tokio-rs/tokio) - A runtime for writing reliable asynchronous applications with Rust. Provides I/O, networking, scheduling, timers, ... `MIT` · Rust · ★33.9k · 2026-12
- [krayin/laravel-crm](https://github.com/krayin/laravel-crm) - Krayin CRM is Free & Open Source CRM Built with Laravel for Customer, Lead, and Sales Management. `MIT` · PHP/Laravel · ★24.3k · 2026-12
- [trycompai/crm](https://github.com/trycompai/crm) - Comp AI CRM is an open source, CRM designed for AI agents. Agentic-first CRM. `MIT` · JavaScript/TypeScript · ★12.4k · 2026-11
- [clearml/clearml](https://github.com/clearml/clearml) - ClearML - Auto-Magical CI/CD to streamline your AI workload. Experiment Management, Data Management, Pipeline, Orchestration, Scheduling & Serving in one MLO… `Apache-2.0` · Python · ★7k · 2026-12
- [seriousm4x/UpSnap](https://github.com/seriousm4x/UpSnap) - Open-source self-hosted Wake-on-LAN web app with one-click device wake-up, cron automation, network scanning, and multi-user access control. `MIT` · Go · ★6.5k · 2026-11
- [pixlcore/xyops](https://github.com/pixlcore/xyops) - The next generation of Cronicle: open-source job scheduling, visual workflows, server monitoring, alerting, and incident response. `BSD-3-Clause` · JavaScript/TypeScript · ★6.4k · 2026-12

## Santé, agriculture & secteurs

110 projets · [liste complète](liste/sante-agriculture-secteurs.md)

### Santé, agriculture, géo, énergie

- [screenpipe/screenpipe](https://github.com/screenpipe/screenpipe) - YC (S26)  Open Computer History  Continuously record your company computer work, map your workflows, help you find work worth automating, and power your agen… `MIT` · Rust · ★22.7k · 2026-12
- [Robbyant/lingbot-map](https://github.com/Robbyant/lingbot-map) - ECCV 2026 Best Paper Award Candidate LingBot-Map: Geometric Context Transformer for Streaming 3D Reconstruction. `Apache-2.0` · Python · ★19.5k · 2026-12
- [CesiumGS/cesium](https://github.com/CesiumGS/cesium) - An open-source JavaScript library for world-class 3D globes and maps :earthamericas:. `Apache-2.0` · JavaScript/TypeScript · ★16k · 2026-12
- [visgl/deck.gl](https://github.com/visgl/deck.gl) - WebGL2 powered visualization framework. `MIT` · JavaScript/TypeScript · ★14.9k · 2026-12
- [makerspet/oomwoo](https://github.com/makerspet/oomwoo) - OOMWOO is an open-source home robot vacuum you can build yourself, built using Raspberry Pi, 3D-printing, Home Assistant, Arduino and ROS2. It uses an afford… `Apache-2.0` · Python · ★13.3k · 2026-12
- [simplifaisoul/osiris](https://github.com/simplifaisoul/osiris) - Real-time OSINT intelligence platform for monitoring flights, maritime activity, CCTV networks, earthquakes, conflicts, weather, cyber threats, and global news. `MIT` · JavaScript/TypeScript/Next.js · ★12.1k · 2026-12
- [trailhq/Trail-Code](https://github.com/trailhq/Trail-Code) - One shared memory for every coding agent on your team. Claude Code, Cursor and Codex get a map of your code and your team's past decisions, so they pick up w… `MIT` · JavaScript/TypeScript · ★11.7k · 2026-12
- [healthchecks/healthchecks](https://github.com/healthchecks/healthchecks) - Open-source cron job and background task monitoring service, written in Python & Django. `BSD-3-Clause` · Python/Django · ★10.6k · 2026-12

## Éducation & savoirs

340 projets · [liste complète](liste/education-savoirs.md)

### Ressources, guides, listes

- [sickn33/agentic-awesome-skills](https://github.com/sickn33/agentic-awesome-skills) - 3,000+ reusable AI agent skills for Claude Code, Codex, Cursor and Gemini CLI. AAS Core adds local catalog discovery, agent-owned selection and plan preview.… `MIT` · Python · ★50.8k · 2026-12
- [vanshb03/Summer2027-Internships](https://github.com/vanshb03/Summer2027-Internships) - Collection of Summer, Fall, Spring 2027 tech internships! `MIT` · Non précisé · ★9.2k · 2026-12
- [mtdvio/every-programmer-should-know](https://github.com/mtdvio/every-programmer-should-know) - A collection of (mostly) technical things every software developer should know about. `CC-BY-4.0` · Non précisé · ★100.7k · 2025-12
- [Jieyab89/OSINT-Cheat-sheet](https://github.com/Jieyab89/OSINT-Cheat-sheet) - OSINT cheat sheet, list OSINT tools, wiki, dataset, article, book , red team OSINT for hackers and OSINT tips and OSINT branch. This repository will grow eve… `MIT` · JavaScript/TypeScript · ★2.3k · 2026-11
- [ishanvyas22/awesome-open-source-systems](https://github.com/ishanvyas22/awesome-open-source-systems) - :sunglasses: A curated list of awesome Free Open Source Softwares(FOSS). `WTFPL` · Non précisé · ★690 · 2026-06
- [DigitalPlatDev/FreeDomain](https://github.com/DigitalPlatDev/FreeDomain) - Free domain registration and practical DNS learning resources for everyone. `AGPL-3.0` · Non précisé · ★210.1k · 2026-08
- [krahets/hello-algo](https://github.com/krahets/hello-algo) - 《Hello 算法》：动画图解、一键运行的数据结构与算法教程。支持简中、繁中、English、日本語，提供 Python, Java, C++, C, C#, JS, Go, Swift, Rust, Ruby, Kotlin, TS, Dart 等代码实现. `CC-BY-NC` · Python · ★133.1k · 2026-12
- [NirDiamant/agents-towards-production](https://github.com/NirDiamant/agents-towards-production) - End-to-end, code-first tutorials for building production-grade GenAI agents. From prototype to enterprise deployment. `LicenseRef-NoSale` · Python · ★22k · 2026-11

### Apprentissage, LMS, école

- [freeCodeCamp/freeCodeCamp](https://github.com/freeCodeCamp/freeCodeCamp) - FreeCodeCamp.org's open-source codebase and curriculum. Learn math, programming, and computer science for free. `BSD-3-Clause` · JavaScript/TypeScript · ★459.9k · 2026-12
- [microsoft/generative-ai-for-beginners](https://github.com/microsoft/generative-ai-for-beginners) - 21 Lessons, Get Started Building with Generative AI. `MIT` · Python · ★124.9k · 2026-12
- [ossu/computer-science](https://github.com/ossu/computer-science) - 🎓 Path to a free self-taught education in Computer Science! `MIT` · JavaScript/TypeScript · ★212.2k · 2026-11
- [TheAlgorithms/Python](https://github.com/TheAlgorithms/Python) - All Algorithms implemented in Python. `MIT` · Python · ★226.6k · 2026-11
- [microsoft/ML-For-Beginners](https://github.com/microsoft/ML-For-Beginners) - 12 weeks, 26 lessons, 52 quizzes, classic Machine Learning for all. `MIT` · Python · ★92.6k · 2026-12
- [shareAI-lab/learn-claude-code](https://github.com/shareAI-lab/learn-claude-code) - Bash is all you need -  A nano claude code–like 「agent harness」, built from 0 to 1. `MIT` · Python · ★81.3k · 2026-11
- [PKUFlyingPig/cs-self-learning](https://github.com/PKUFlyingPig/cs-self-learning) - 计算机自学指南. `MIT` · JavaScript/TypeScript · ★77k · 2026-09
- [HKUDS/DeepTutor](https://github.com/HKUDS/DeepTutor) - DeepTutor is an agent-native learning workspace that connects tutoring, problem solving, quiz generation, research, visualization, and mastery practice in on… `Apache-2.0` · Python · ★65.6k · 2026-12

## Contenu & médias

643 projets · [liste complète](liste/contenu-medias.md)

### Vidéo, audio, image

- [Genymobile/scrcpy](https://github.com/Genymobile/scrcpy) - This application mirrors Android devices (video and audio) connected via USB or TCP/IP and allows control using the computer's keyboard and mouse. It does no… `Apache-2.0` · C/C++/Gradle · ★156.6k · 2026-12
- [harry0703/MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo) - MoneyPrinterTurbo generates HD short videos from a keyword using AI. `MIT` · Python · ★147.6k · 2026-12
- [nexu-io/open-design](https://github.com/nexu-io/open-design) - The 1st Collaborative AI Design Agent Workspace. Local-first and open source. Create motion, prototypes, websites, apps, dashboards, presentations, images, a… `Apache-2.0` · JavaScript/TypeScript · ★111.1k · 2026-12
- [yt-dlp/yt-dlp](https://github.com/yt-dlp/yt-dlp) - A feature-rich command-line audio/video downloader. `Unlicense` · Python · ★213k · 2026-12
- [OpenCut-app/OpenCut](https://github.com/OpenCut-app/OpenCut) - Free and open-source privacy-focused video editor for web, desktop, and mobile platforms. `MIT` · JavaScript/TypeScript · ★99.9k · 2026-09
- [Stirling-Tools/Stirling-PDF](https://github.com/Stirling-Tools/Stirling-PDF) - #1 PDF Application on GitHub that lets you edit PDFs on any device anywhere. `MIT` · JavaScript/TypeScript/Gradle · ★98.1k · 2026-12
- [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) - HyperFrames: write HTML, render video, no React needed. `Apache-2.0` · JavaScript/TypeScript · ★95.9k · 2026-12
- [PaddlePaddle/PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) - Turn any PDF or image document into structured data for your AI. A powerful, lightweight OCR toolkit that bridges the gap between images/PDFs and LLMs. Suppo… `Apache-2.0` · Python · ★93.8k · 2026-12

### Sites, CMS, no-code

- [strapi/strapi](https://github.com/strapi/strapi) - 🚀 Strapi is the leading open-source headless CMS. It’s 100% JavaScript/TypeScript, fully customizable, and developer-first. `MIT` · JavaScript/TypeScript · ★73.7k · 2026-12
- [hexojs/hexo](https://github.com/hexojs/hexo) - A fast, simple & powerful blog framework, powered by Node.js. `MIT` · JavaScript/TypeScript · ★41.8k · 2026-10
- [h4ckf0r0day/obscura](https://github.com/h4ckf0r0day/obscura) - The headless browser for AI agents and web scraping. `Apache-2.0` · Rust · ★38.9k · 2026-12
- [4ian/GDevelop](https://github.com/4ian/GDevelop) - Open-source, cross-platform 2D/3D/multiplayer game engine designed for everyone. `MIT` · JavaScript/TypeScript · ★29.6k · 2026-12
- [apify/crawlee](https://github.com/apify/crawlee) - Crawlee—A web scraping and browser automation library for Node.js to build reliable crawlers. In JavaScript and TypeScript. Extract data for AI, LLMs, RAG, o… `Apache-2.0` · JavaScript/TypeScript · ★26.7k · 2026-12
- [nocobase/nocobase](https://github.com/nocobase/nocobase) - NocoBase is the open-source platform for building, running, and evolving business systems with AI. Agents write the code and do the work, NocoBase provides t… `Apache-2.0` · JavaScript/TypeScript · ★25.1k · 2026-12
- [lexmount/moli](https://github.com/lexmount/moli) - Best headless browser for AI agents. Lite, Fast, High-Compatibility. Built in Rust. `Apache-2.0` · Rust · ★24.9k · 2026-12
- [emdash-cms/emdash](https://github.com/emdash-cms/emdash) - A full-stack TypeScript CMS built on Astro. EmDash takes the ideas that made WordPress dominant -- extensibility, admin UX, a plugin ecosystem -- and rebuild… `MIT` · JavaScript/TypeScript · ★14.7k · 2026-12

## Productivité & collaboration

245 projets · [liste complète](liste/productivite-collaboration.md)

### Notes, docs, gestion de projet

- [excalidraw/excalidraw](https://github.com/excalidraw/excalidraw) - Open source virtual whiteboard for creating hand-drawn style diagrams and wireframes, collaborative, end-to-end encrypted, and works in the browser. `MIT` · JavaScript/TypeScript · ★136.9k · 2026-12
- [toeverything/AFFiNE](https://github.com/toeverything/AFFiNE) - There can be more than Notion and Miro. AFFiNE(pronounced ə‘fain) is a next-gen knowledge base that brings planning, sorting and creating all together. Priva… `MIT` · JavaScript/TypeScript · ★82.4k · 2026-12
- [usememos/memos](https://github.com/usememos/memos) - Memos is a timeline for your notes, and it belongs to you. Write in Markdown, post in seconds, and choose who sees each memo: just you, the people you invite… `MIT` · JavaScript/TypeScript · ★64.9k · 2026-12
- [go-gitea/gitea](https://github.com/go-gitea/gitea) - The goal of Gitea is to make the easiest, fastest, and most painless way of setting up a self-hosted all-in-one software development service, including Git h… `MIT` · Go · ★59.5k · 2026-12
- [super-productivity/super-productivity](https://github.com/super-productivity/super-productivity) - Advanced, open-source todo list app with timeboxing, time tracking, and issue-tracker integrations for Jira, GitHub, GitLab, and more — no account required. `MIT` · JavaScript/TypeScript · ★24.4k · 2026-12
- [suitenumerique/docs](https://github.com/suitenumerique/docs) - Docs is an open-source text editor: web-native, made for real-time collaboration, cleanly structured documents and sub-documents with full ownership of your… `MIT` · JavaScript/TypeScript · ★17k · 2026-12
- [usekaneo/kaneo](https://github.com/usekaneo/kaneo) - ⚡ Project management that doesn't become the project. Boards, Gantt charts, and GitHub integration. Self-host it or use Kaneo Cloud. `MIT` · JavaScript/TypeScript · ★10k · 2026-12
- [basecamp/fizzy](https://github.com/basecamp/fizzy) - Kanban as it should be. Not as it has been. `MIT` · Ruby/Rails · ★8.3k · 2026-12

### Maison, cuisine, courses

- [karlomikus/bar-assistant](https://github.com/karlomikus/bar-assistant) - Self-hosted API server for managing your home bar, with cocktail-specific features like ingredient substitutes, ABV calculations, and shopping list generation. `MIT` · PHP/Laravel · ★1.1k · 2026-12
- [mealie-recipes/mealie](https://github.com/mealie-recipes/mealie) - Mealie is a self hosted recipe manager, meal planner and shopping list with a RestAPI backend and a reactive frontend built in Vue for a pleasant user experi… `AGPL-3.0` · Python · ★14.1k · 2026-12
- [TomBursch/kitchenowl](https://github.com/TomBursch/kitchenowl) - KitchenOwl is a self-hosted grocery list and recipe manager. The backend is made with Flask and the frontend with Flutter. Easily add items to your shopping… `AGPL-3.0` · Dart/Flutter · ★3.9k · 2026-11
- [TandoorRecipes/recipes](https://github.com/TandoorRecipes/recipes) - Application for managing recipes, planning meals, building shopping lists and much much more! `Commons-Clause` · JavaScript/TypeScript/Django · ★8.8k · 2026-12

## Données & infrastructure

609 projets · [liste complète](liste/donnees-infrastructure.md)

### Auto-hébergement, DevOps, réseau

- [kubernetes/kubernetes](https://github.com/kubernetes/kubernetes) - Kubernetes, also known as K8s, is an open source system for managing containerized applications across multiple hosts. It provides basic mechanisms for the d… `Apache-2.0` · Go · ★128.9k · 2026-12
- [ohmyzsh/ohmyzsh](https://github.com/ohmyzsh/ohmyzsh) - 🙃 A delightful, community-driven framework for managing your zsh configuration. Built by 2,600+ contributors, with hundreds of plugins (git, rails, laravel,… `MIT` · Shell · ★191.1k · 2026-12
- [louislam/uptime-kuma](https://github.com/louislam/uptime-kuma) - A fancy self-hosted monitoring tool. `MIT` · JavaScript/TypeScript · ★95.2k · 2026-12
- [pingdotgg/t3code](https://github.com/pingdotgg/t3code) - T3 Code from the Ping team, the folks behind the T3 stack. `MIT` · JavaScript/TypeScript · ★89.6k · 2026-12
- [prometheus/prometheus](https://github.com/prometheus/prometheus) - Prometheus, a Cloud Native Computing Foundation project, is a systems and service monitoring system. It collects metrics from configured targets at given int… `Apache-2.0` · Go · ★68.2k · 2026-12
- [traefik/traefik](https://github.com/traefik/traefik) - The Cloud Native Application Proxy. `MIT` · Go · ★66k · 2026-12
- [jesseduffield/lazydocker](https://github.com/jesseduffield/lazydocker) - The lazier way to manage everything docker. `MIT` · Go · ★53.6k · 2026-11
- [apache/airflow](https://github.com/apache/airflow) - Apache Airflow - A platform to programmatically author, schedule, and monitor workflows. `Apache-2.0` · Python · ★47.8k · 2026-12

### Bases de données, analytics

- [d3/d3](https://github.com/d3/d3) - Bring data to life with SVG, Canvas and HTML. :barchart::chartwithupwardstrend::tada:. `ISC` · Shell · ★114.1k · 2026-11
- [coollabsio/coolify](https://github.com/coollabsio/coolify) - Coolify is an open-source and self-hostable alternative to Heroku, Netlify, and Vercel. It helps you manage servers, applications, and databases on your own… `Apache-2.0` · PHP/Laravel · ★67.8k · 2026-12
- [dbeaver/dbeaver](https://github.com/dbeaver/dbeaver) - Free universal database tool and SQL client. `Apache-2.0` · Java/Maven · ★52.6k · 2026-12
- [fastapi/full-stack-fastapi-template](https://github.com/fastapi/full-stack-fastapi-template) - Full-stack web application template with FastAPI, React, SQLModel, PostgreSQL, Vite, Tailwind CSS, shadcn/ui, FastAPI Cloud, and Docker Compose. `MIT` · JavaScript/TypeScript · ★46.4k · 2026-12
- [AykutSarac/jsoncrack.com](https://github.com/AykutSarac/jsoncrack.com) - Innovative and open-source visualization application that transforms various data formats, such as JSON, YAML, XML and CSV into interactive graphs. `Apache-2.0` · JavaScript/TypeScript · ★44.7k · 2026-11
- [duckdb/duckdb](https://github.com/duckdb/duckdb) - DuckDB is a high-performance analytical database system. `MIT` · C/C++ · ★43.8k · 2026-12
- [PostHog/posthog](https://github.com/PostHog/posthog) - PostHog, the open-source product analytics platform with 800+ contributors. `MIT` · Python/Django · ★41.4k · 2026-12
- [umami-software/umami](https://github.com/umami-software/umami) - Umami is a privacy-first web and product analytics platform. Traffic, campaigns, behavior, conversions, and revenue in one place. No cookies, no surveillance… `MIT` · JavaScript/TypeScript/Next.js · ★40.6k · 2026-12

## Sécurité

120 projets · [liste complète](liste/securite.md)

### Cybersécurité, vie privée

- [NationalSecurityAgency/ghidra](https://github.com/NationalSecurityAgency/ghidra) - Ghidra is a software reverse engineering (SRE) framework. `Apache-2.0` · Java/Gradle · ★102.2k · 2026-12
- [LadybirdBrowser/ladybird](https://github.com/LadybirdBrowser/ladybird) - Truly independent web browser. `BSD-2-Clause` · Rust · ★70.5k · 2026-12
- [ChrisTitusTech/winutil](https://github.com/ChrisTitusTech/winutil) - WinUtil removes bloatware, disables telemetry, and applies sensible privacy defaults using a transparent open-source PowerShell interface. `MIT` · Shell · ★67.1k · 2026-12
- [schollz/croc](https://github.com/schollz/croc) - Easily and securely send things from one computer to another :crocodile: :package:. `MIT` · Go · ★41.1k · 2026-12
- [istio/istio](https://github.com/istio/istio) - Connect, secure, control, and observe services. `Apache-2.0` · Go · ★38.6k · 2026-12
- [gchq/CyberChef](https://github.com/gchq/CyberChef) - The Cyber Swiss Army Knife - a web app for encryption, encoding, compression and data analysis. `Apache-2.0` · JavaScript/TypeScript · ★36.7k · 2026-12
- [lissy93/web-check](https://github.com/lissy93/web-check) - 🕵️‍♂️ All-in-one OSINT tool for analysing any website. `MIT` · JavaScript/TypeScript/SvelteKit · ★35.7k · 2026-12
- [CloakHQ/CloakBrowser](https://github.com/CloakHQ/CloakBrowser) - Open-source stealth Chromium browser for Playwright and Puppeteer automation with source-level fingerprint protection and anti-bot evasion capabilities. `MIT` · Python · ★35.5k · 2026-12

## IA & agents

1408 projets · [liste complète](liste/ia-agents.md)

### Agents, assistants, LLM

- [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) - Agent Skills: Addy Osmani packaged a senior engineer's workflow so your AI coding agent stops winging it. `MIT` · JavaScript/TypeScript · ★122.7k · 2026-12
- [affaan-m/ECC](https://github.com/affaan-m/ECC) - ECC: the agent performance optimization system that blew up overnight. `MIT` · JavaScript/TypeScript · ★316.7k · 2026-12
- [browser-use/browser-use](https://github.com/browser-use/browser-use) - Browser Use: open source browser agent infrastructure. `MIT` · Python · ★122.8k · 2026-12
- [deepseek-ai/deepseek-harness](https://github.com/deepseek-ai/deepseek-harness) - DeepSeek Harness: Everything is a Plugin. `MIT` · JavaScript/TypeScript · ★291k · 2026-11
- [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) - Ponytail makes your AI agent think like the laziest senior dev in the room. `MIT` · JavaScript/TypeScript · ★205k · 2026-11
- [earendil-works/pi](https://github.com/earendil-works/pi) - Pi is the AI agent toolkit that unifies everything into one CLI. `MIT` · JavaScript/TypeScript · ★125.6k · 2026-12
- [farion1231/cc-switch](https://github.com/farion1231/cc-switch) - The All-in-One Manager for Claude Code, Claude Desktop, Codex, Gemini CLI, Grok Build, OpenCode, OpenClaw, Hermes Agent, Pi & MiniMax Code. `MIT` · Rust · ★159.2k · 2026-12
- [garrytan/gstack](https://github.com/garrytan/gstack) - Garry Tan open-sourced his entire Claude Code setup, 23 tools included. `MIT` · JavaScript/TypeScript · ★142.5k · 2026-12

## Développement logiciel

778 projets · [liste complète](liste/developpement-logiciel.md)

### Outils dev, CLI, frameworks

- [angular/angular](https://github.com/angular/angular) - Deliver web apps with confidence 🚀. `MIT` · JavaScript/TypeScript · ★101.7k · 2026-12
- [mrdoob/three.js](https://github.com/mrdoob/three.js) - JavaScript 3D Library. `MIT` · JavaScript/TypeScript · ★120.3k · 2026-12
- [twbs/bootstrap](https://github.com/twbs/bootstrap) - The most popular HTML, CSS, and JavaScript framework for developing responsive, mobile first projects on the web. `MIT` · JavaScript/TypeScript · ★175.1k · 2026-12
- [Raphire/Win11Debloat](https://github.com/Raphire/Win11Debloat) - A simple, lightweight PowerShell script that allows you to remove pre-installed apps, disable telemetry, as well as perform various other changes to declutte… `MIT` · Shell · ★64.4k · 2026-12
- [skylot/jadx](https://github.com/skylot/jadx) - Jadx - Dex to Java decompiler. `Apache-2.0` · Java/Gradle · ★52.2k · 2026-11
- [usebruno/bruno](https://github.com/usebruno/bruno) - Opensource IDE For Exploring and Testing API's (lightweight alternative to Postman/Insomnia). `MIT` · JavaScript/TypeScript · ★48.7k · 2026-12
- [sxyazi/yazi](https://github.com/sxyazi/yazi) - 💥 Blazing fast terminal file manager written in Rust, based on async I/O. `MIT` · Rust · ★43.9k · 2026-12
- [phaserjs/phaser](https://github.com/phaserjs/phaser) - Phaser is a fun, free and fast 2D game framework for making HTML5 games for desktop and mobile web browsers, supporting Canvas and WebGL rendering. `MIT` · JavaScript/TypeScript · ★41k · 2026-12

## Divers & expérimental

282 projets · [liste complète](liste/divers-experimental.md)

### Divers

- [golang/go](https://github.com/golang/go) - The Go programming language: the boring, fast, single-binary language behind half your infrastructure. `BSD-3-Clause` · Go · ★139.5k · 2026-12
- [astral-sh/uv](https://github.com/astral-sh/uv) - An extremely fast Python package and project manager, written in Rust. `Apache-2.0` · Rust · ★93k · 2026-12
- [protocolbuffers/protobuf](https://github.com/protocolbuffers/protobuf) - Protocol Buffers - Google's data interchange format. `BSD-3-Clause` · C/C++ · ★72.2k · 2026-12
- [rust-lang/rustlings](https://github.com/rust-lang/rustlings) - :crab: Small exercises to get you used to reading and writing Rust code! `MIT` · Rust · ★64.9k · 2026-12
- [FoundationAgents/OpenManus](https://github.com/FoundationAgents/OpenManus) - No fortress, purely open ground.  OpenManus is Coming. `MIT` · Python · ★59.1k · 2026-11
- [nvm-windows/nvm](https://github.com/nvm-windows/nvm) - The Node.js version manager for Windows. `MIT` · JavaScript/TypeScript · ★48.3k · 2026-12
- [omacom/omarchy](https://github.com/omacom/omarchy) - Beautiful, Modern & Opinionated Linux. `MIT` · Shell · ★48.1k · 2026-12
- [nwjs/nw.js](https://github.com/nwjs/nw.js) - Call all Node.js modules directly from DOM/WebWorker and enable a new way of writing applications with all Web technologies. `MIT` · JavaScript/TypeScript · ★41.1k · 2026-11


## Sources et attribution

Les sélections viennent de [opensourceprojects.dev](https://www.opensourceprojects.dev), de [bestgithubrepositories.com](https://bestgithubrepositories.com) et de la liste [awesome-digital-escape-tools](https://github.com/abdomk1998/awesome-digital-escape-tools) (licence MIT, outils présentés sur [digitalescapetools.com](https://digitalescapetools.com)) ; s'y ajoutent les dépôts trouvés par l'API de recherche GitHub sur des topics choisis besoin par besoin (au moins 500 étoiles, le 5e centile des sélections éditoriales ; actifs depuis moins de 18 mois). Chaque fiche de `data/projects.jsonl` garde le lien vers sa page source. Les descriptions sont celles des sources ou des dépôts. La collecte respecte les `robots.txt`, s'identifie par son User-Agent et attend une seconde entre deux pages ; le sitemap de chaque site sert à vérifier qu'aucune fiche n'est oubliée ([data/couverture.json](data/couverture.json)). Les informations de licence sont indicatives : vérifiez la licence du commit que vous forkez.

## Licence

Code sous licence [MIT](LICENSE). Classement, taxonomie et annotations sous [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Les descriptions reprises restent la propriété de leurs auteurs. Détail : [docs/LICENCES.md](docs/LICENCES.md).
