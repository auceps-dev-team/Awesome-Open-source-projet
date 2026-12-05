# Awesome Open Source Projet [![Awesome](https://awesome.re/badge.svg)](https://awesome.re)

> Ne jamais commencer un projet de zéro. 4260 dépôts open source repérés par [opensourceprojects.dev](https://www.opensourceprojects.dev) et [bestgithubrepositories.com](https://bestgithubrepositories.com), classés par **besoin**, **technologie** et **licence**, avec un moteur de recherche en ligne de commande pour trouver la meilleure référence de départ.

Catalogue mis à jour le 2026-12-05 · 4260 dépôts vérifiés (licence, dernier commit) · tri par défaut : licence utilisable, activité, popularité.

## Trouver une référence en 10 secondes

```bash
git clone https://github.com/auceps-dev-team/Awesome-Open-source-projet && cd Awesome-Open-source-projet
python -m aosp find "facturation pour PME avec mobile money" --profil auceps
python -m aosp brief "prise de rendez-vous pour salons de coiffure" > fiche.md   # fiche de départ en 4 questions
```

Python 3.10+ et rien d'autre : pas de dépendance à installer. Options utiles : `--usage noyau|pile|reference`, `--tech Laravel`, `--licence permissive`, `--actif 12`, `--json`.

| Critère | D'où vient l'information | Poids |
|---|---|---|
| Besoin | Mots du client (FR) traduits vers les motifs des projets, voir [data/besoins.json](data/besoins.json) | 45 % (pertinence) |
| Licence | Fichier LICENSE du dépôt ou API GitHub, classé selon l'usage visé | 15 % |
| Activité | Date du dernier commit, archivage | 15 % |
| Popularité | Étoiles GitHub | 10 % |
| Technologie | Langage principal et fichiers racine (composer.json, artisan, go.mod…) comparés au profil d'équipe | 10 % |
| Consensus | Présent sur les deux sites | 5 % |

Les **usages** : `noyau` (forker et vendre : licences non libres et dépôts sans licence exclus), `pile` (dépendance), `reference` (s'inspirer sans copier : tout est permis à la lecture).

## Avec Claude Code

Ce dépôt contient un [CLAUDE.md](CLAUDE.md), un skill [`find-reference`](.claude/skills/find-reference/SKILL.md) et une commande `/reference`. Avant tout nouveau projet, Claude Code cherche la meilleure base ici, répond aux 4 questions de direction ([docs/QUESTIONS.md](docs/QUESTIONS.md)) et consigne son choix dans le [journal](docs/journal/README.md).

## Sommaire

- [Par besoin](liste/par-besoin.md)
- [Commerce & finance](#commerce--finance) (91)
- [Relation client & ventes](#relation-client--ventes) (177)
- [Santé, agriculture & secteurs](#santé-agriculture--secteurs) (59)
- [Éducation & savoirs](#éducation--savoirs) (243)
- [Contenu & médias](#contenu--médias) (455)
- [Productivité & collaboration](#productivité--collaboration) (169)
- [Données & infrastructure](#données--infrastructure) (475)
- [Sécurité](#sécurité) (88)
- [IA & agents](#ia--agents) (1223)
- [Développement logiciel](#développement-logiciel) (676)
- [Divers & expérimental](#divers--expérimental) (570)
- [Méthode et limites](docs/METHODE.md)
- [Contribuer](CONTRIBUTING.md)


## Commerce & finance

91 projets · [liste complète](liste/commerce-finance.md)

### Trading & marchés

- [TauricResearch/TradingAgents](https://github.com/TauricResearch/TradingAgents) - TradingAgents is a multi-agent trading framework that mirrors the dynamics of real-world trading firms. By deploying specialized LLM-powered agents: from fun… `Apache-2.0` · Python · ★124.7k · 2026-12
- [ZhuLinsen/daily_stock_analysis](https://github.com/ZhuLinsen/daily_stock_analysis) - LLM-powered multi-market stock analysis system with multi-source market data, real-time news, decision dashboard, automated notifications, and cost-free sche… `MIT` · Python · ★75.9k · 2026-12
- [HKUDS/Vibe-Trading](https://github.com/HKUDS/Vibe-Trading) - Vibe-Trading: Your Personal Trading Agent. `MIT` · Python · ★39.6k · 2026-12
- [QuantConnect/Lean](https://github.com/QuantConnect/Lean) - LEAN is an event-driven, professional-caliber algorithmic trading platform built with a passion for elegant engineering and deep quant concept modeling. Out-… `Apache-2.0` · C#/.NET · ★22.9k · 2026-12
- [stefan-jansen/machine-learning-for-trading](https://github.com/stefan-jansen/machine-learning-for-trading) - Build, test, and deploy ML-driven trading strategies, from data sourcing to live execution. `MIT` · Python · ★22.2k · 2026-12
- [hummingbot/hummingbot](https://github.com/hummingbot/hummingbot) - Hummingbot is an open-source framework that helps you design and deploy automated trading strategies, or bots, that can run on many centralized or decentrali… `Apache-2.0` · Python · ★21.5k · 2026-11
- [nautechsystems/nautilus_trader](https://github.com/nautechsystems/nautilus_trader) - NautilusTrader is an open-source, production-grade, Rust-native engine for multi-asset, multi-venue trading systems. `LGPL-3.0` · Rust · ★32k · 2026-12
- [TNT-Likely/PanWatch](https://github.com/TNT-Likely/PanWatch) - PanWatch , AI stock monitoring for A-shares, HK & US markets, powered by TradingAgents. Portfolio insights, real-time alerts & automated reports.｜盯盘侠：覆盖 A股/港… `MIT` · Python · ★2.6k · 2026-12

### Paiement & fintech

- [bitcoin/bitcoin](https://github.com/bitcoin/bitcoin) - Bitcoin Core connects to the Bitcoin peer-to-peer network to download and fully validate blocks and transactions. It also includes a wallet and graphical use… `MIT` · C/C++ · ★90.9k · 2026-12
- [juspay/hyperswitch](https://github.com/juspay/hyperswitch) - Hyperswitch: open-source payments infrastructure that routes across Stripe, Adyen and 120+ processors. `Apache-2.0` · Rust · ★46k · 2026-12
- [btcpayserver/btcpayserver](https://github.com/btcpayserver/btcpayserver) - Accept Bitcoin payments. Free, open-source self-hosted, Bitcoin payment processor. `MIT` · C#/.NET · ★7.9k · 2026-12
- [opensourcepos/opensourcepos](https://github.com/opensourcepos/opensourcepos) - Open Source Point of Sale is a web-based point of sale system. The application is written in PHP, uses MySQL (or MariaDB) as the data storage back-end, and h… `MIT` · PHP · ★4.5k · 2026-12
- [paymenter/paymenter](https://github.com/paymenter/paymenter) - Free and open-source webshop solution for hostings. `MIT` · PHP/Laravel · ★2.9k · 2026-12
- [coinbase/x402](https://github.com/coinbase/x402) - A payments protocol for the internet. Built on HTTP. `Apache-2.0` · JavaScript/TypeScript · ★? · 2026-10
- [markdoc/markdoc](https://github.com/markdoc/markdoc) - Markdoc: the Markdown-based authoring framework powering Stripe's docs. `MIT` · JavaScript/TypeScript · ★? · 2026-12
- [openmeterio/openmeter](https://github.com/openmeterio/openmeter) - Metering and Billing for AI, API and DevOps. `Apache-2.0` · Go · ★? · 2026-12

### Facturation, comptabilité, ERP

- [aureuserp/aureuserp](https://github.com/aureuserp/aureuserp) - Free and Open Source ERP software. `MIT` · PHP/Laravel · ★12.3k · 2026-12
- [n8n-io/nod](https://github.com/n8n-io/nod) - It chases invoices, preps your calls and cancels trials, on real websites. `Apache-2.0` · JavaScript/TypeScript · ★6.7k · 2026-12
- [InvoicePlane/InvoicePlane](https://github.com/InvoicePlane/InvoicePlane) - A self-hosted open source application for managing your invoices, clients and payments. `MIT` · PHP · ★3.3k · 2026-11
- [Dolibarr/dolibarr](https://github.com/Dolibarr/dolibarr) - Dolibarr ERP CRM is a modern software package to manage your company or foundation's activity (contacts, suppliers, invoices, orders, stocks, agenda, account… `GPL-3.0` · PHP · ★7.9k · 2026-12
- [piratuks/invoice-builder](https://github.com/piratuks/invoice-builder) - The self-hosted desktop engine for creating professional invoices offline. `MIT` · JavaScript/TypeScript · ★? · 2026-12
- [yunaiv/ruoyi-vue-pro](https://github.com/yunaiv/ruoyi-vue-pro) - Fully open-source Spring Boot platform with workflow, CRM, ERP, and AI modules. `MIT` · Java/Maven · ★? · 2026-12
- [ever-co/ever-gauzy](https://github.com/ever-co/ever-gauzy) - Ever® Gauzy™ - Open Business Management Platform (ERP/CRM/HRM/ATS/PM) - https://gauzy.co. `AGPL-3.0` · JavaScript/TypeScript/NestJS · ★8.9k · 2026-12
- [kimai/kimai](https://github.com/kimai/kimai) - Kimai is the #1 open-source time-tracking application. From freelancers to companies and organisations - everyone can manage timesheets, generate reports, cr… `AGPL-3.0` · PHP/Symfony · ★5.2k · 2026-11

### E-commerce & boutique

- [bagisto/bagisto](https://github.com/bagisto/bagisto) - Open Source eCommerce & Multi-Vendor Marketplace Platform Built with Laravel for Enterprise-Scale Commerce, Supporting 10M+ SKUs. `MIT` · PHP/Laravel · ★28.5k · 2026-12
- [OthmanAdi/planning-with-files](https://github.com/OthmanAdi/planning-with-files) - Persistent file-based planning for AI coding agents and long-running tasks. Crash-proof markdown plans, session recovery after /clear and compaction, per-tur… `MIT` · Shell · ★28.4k · 2026-12
- [apify/apify-mcp-server](https://github.com/apify/apify-mcp-server) - The Apify Model Context Protocol (MCP) server at mcp.apify.com enables your AI agents to extract data from social media, search engines, maps, e-commerce sit… `MIT` · JavaScript/TypeScript · ★19.2k · 2026-12
- [spree/spree](https://github.com/spree/spree) - Open Source Platform for DTC, B2B Commerce, Marketplaces & Omnichannel. REST APIs, TypeScript SDKs, and production-ready Next.js storefront. Self-host it. Ow… `BSD-3-Clause` · Ruby · ★15.9k · 2026-12
- [Droid-Deck/DroidDeck](https://github.com/Droid-Deck/DroidDeck) - DroidDeck brings the SteamOS experience to Android: Steam Gaming Mode, full Linux desktop, integration with GOG, Epic Games, Xbox, and other storefronts, Ste… `GPL-3.0` · Kotlin/Android/Gradle · ★23.4k · 2026-12
- [GoogleCloudPlatform/microservices-demo](https://github.com/GoogleCloudPlatform/microservices-demo) - A cloud-native e-commerce demo with 11 polyglot microservices on GKE. `Apache-2.0` · Non précisé · ★? · 2026-10
- [lunarphp/lunar](https://github.com/lunarphp/lunar) - Lunar brings Shopify-style e-commerce backend to Laravel, with full storefront f... `MIT` · PHP · ★? · 2026-11
- [medusajs/medusa](https://github.com/medusajs/medusa) - The open-source engine to build your own Shopify alternative. `MIT` · JavaScript/TypeScript · ★? · 2026-12

### Finances personnelles, budget

- [mayswind/ezbookkeeping](https://github.com/mayswind/ezbookkeeping) - EzBookkeeping is an open source, powerful, self-hosted personal finance app that is easy to use. `MIT` · Go · ★6.2k · 2026-12
- [ellite/Wallos](https://github.com/ellite/Wallos) - Wallos: Open-source, self-hostable personal subscription tracker. Visualize your recurring expenses, manage your budget, and save money. `GPL-3.0` · PHP · ★8.9k · 2026-12
- [actualbudget/actual](https://github.com/actualbudget/actual) - Manage your entire budget with a tool that never sends data to the cloud. `MIT` · JavaScript/TypeScript · ★? · 2026-12
- [spliit-app/spliit](https://github.com/spliit-app/spliit) - Share expenses with your friends and family. `MIT` · JavaScript/TypeScript/Next.js · ★? · 2026-11
- [firefly-iii/firefly-iii](https://github.com/firefly-iii/firefly-iii) - Firefly III: a personal finances manager. `AGPL-3.0` · PHP/Laravel · ★25.4k · 2026-12
- [we-promise/sure](https://github.com/we-promise/sure) - The personal finance app for everyone (by everyone). `AGPL-3.0` · Ruby/Rails · ★19.1k · 2026-12
- [wealthfolio/wealthfolio](https://github.com/wealthfolio/wealthfolio) - A beautiful, private, local-first personal finance tracker. Investments, net worth, spending, and simulations. `AGPL-3.0` · Rust · ★9.9k · 2026-12
- [jameskokoska/cashew](https://github.com/jameskokoska/cashew) - An app created to help users manage a budget and purchases. `GPL-3.0` · Dart/Flutter · ★4.9k · 2026-03

## Relation client & ventes

177 projets · [liste complète](liste/relation-client-ventes.md)

### Messagerie (WhatsApp, SMS, e-mail)

- [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) - 65+ marketing skills for AI coding agents, from cold email to CRO. `MIT` · JavaScript/TypeScript · ★64.3k · 2026-12
- [LibreChat-AI/LibreChat](https://github.com/LibreChat-AI/LibreChat) - Enhanced ChatGPT Clone: Features Agents, MCP, Skills, DeepSeek, Anthropic, AWS, OpenAI, Responses API, Azure, Groq, o1, GPT-5, Mistral, OpenRouter, Vertex AI… `MIT` · JavaScript/TypeScript · ★47.8k · 2026-12
- [docker-mailserver/docker-mailserver](https://github.com/docker-mailserver/docker-mailserver) - A production-ready fullstack but simple containerized mail server (SMTP, IMAP, LDAP, Anti-spam, Anti-virus, etc.). `MIT` · Shell · ★19.8k · 2026-12
- [caronc/apprise](https://github.com/caronc/apprise) - Apprise - Push Notifications that work with just about every platform! `BSD-2-Clause` · Python · ★17.9k · 2026-12
- [Finb/Bark](https://github.com/Finb/Bark) - Bark is a push notification tool app. It's free, simple, and secure, leveraging APNs without draining device battery. `MIT` · Swift/iOS · ★9.7k · 2026-12
- [gosom/google-maps-scraper](https://github.com/gosom/google-maps-scraper) - Scrape data  from Google Maps. Extracts data such as the name, address, phone number, website URL, rating,  reviews number, latitude and longitude, reviews,e… `MIT` · Go · ★8.6k · 2026-12
- [HuLaSpark/HuLa](https://github.com/HuLaSpark/HuLa) - A cross-platform instant messaging desktop application with exceptional performance built on Rust + Vue3, compatible with Windows, macOS, Linux, Android, and… `Apache-2.0` · JavaScript/TypeScript · ★7.9k · 2026-11
- [FxEmbed/FxEmbed](https://github.com/FxEmbed/FxEmbed) - FxEmbed fixes broken Twitter/X and Bluesky embeds on Discord and Telegram. `MIT` · JavaScript/TypeScript · ★6.1k · 2026-12

### Marketing, SEO, réseaux sociaux

- [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo) - Universal SEO skill for Claude Code. 26 sub-skills + 19 sub-agents covering technical SEO, E-E-A-T, schema, GEO/AEO and more. `MIT` · Python · ★34.6k · 2026-12
- [every-app/open-seo](https://github.com/every-app/open-seo) - OpenSEO is an SEO tool for the people. If tools like Semrush or Ahrefs are too expensive or bloated, OpenSEO is a pay-as-you-go alternative that you actually… `MIT` · JavaScript/TypeScript · ★29.6k · 2026-12
- [mautic/mautic](https://github.com/mautic/mautic) - Mautic: Open Source Marketing Automation Software. `Apache-2.0` · PHP · ★11.2k · 2026-12
- [omlahore/RemoveMacAI](https://github.com/omlahore/RemoveMacAI) - Debloat macOS: turn off Apple Intelligence, analytics, ads and pop-ups. A native app and CLI, and every change can be undone. `MIT` · Swift/iOS · ★6.5k · 2026-12
- [aaron-he-zhu/aaron-marketing-skills](https://github.com/aaron-he-zhu/aaron-marketing-skills) - 120 agent skills as one plugin, as portable skills on 70+ hosts, or as an 8-bot AI Staff on Grok Bot and Hermes Bot Mode. Skills and commands are plain Markd… `Apache-2.0` · Python · ★3.2k · 2026-12
- [higgsfield-ai/skills](https://github.com/higgsfield-ai/skills) - AI agent skills for image/video generation and complete visual brand systems via Higgsfield AI, including Marketing Studio and Virality Predictor video scori… `MIT` · Python · ★2.1k · 2026-11
- [Pluviobyte/saas-growth-agents](https://github.com/Pluviobyte/saas-growth-agents) - Hand your SaaS growth chores to an agent: new-term radar, keyword-to-site discovery, competitor backlinks, directory submissions, plus a social analysis pack… `MIT` · Python · ★576 · 2026-11
- [inovector/mixpost](https://github.com/inovector/mixpost) - 📅 Schedule, 📢 publish, and ⚡ manage your social media content on your server. No subscriptions, no limits. (Buffer alternative). `MIT` · PHP · ★4k · 2026-03

### CRM, support, prise de RDV

- [calcom/cal.diy](https://github.com/calcom/cal.diy) - Scheduling infrastructure for absolutely everyone. `MIT` · JavaScript/TypeScript · ★50.6k · 2026-11
- [chatwoot/chatwoot](https://github.com/chatwoot/chatwoot) - Open-source live-chat, email support, omni-channel desk. An alternative to Intercom, Zendesk, Salesforce Service Cloud etc. `MIT` · Ruby/Rails · ★41k · 2026-12
- [krayin/laravel-crm](https://github.com/krayin/laravel-crm) - Krayin CRM is Free & Open Source CRM Built with Laravel for Customer, Lead, and Sales Management. `MIT` · PHP/Laravel · ★24.3k · 2026-11
- [trycompai/crm](https://github.com/trycompai/crm) - Comp AI CRM is an open source, CRM designed for AI agents. Agentic-first CRM. `MIT` · JavaScript/TypeScript · ★12.4k · 2026-10
- [Project-HAMi/HAMi](https://github.com/Project-HAMi/HAMi) - Kubernetes GPU virtualization and heterogeneous accelerator scheduling for AI infrastructure. `Apache-2.0` · Go · ★5.3k · 2026-12
- [Nanako0129/sepia](https://github.com/Nanako0129/sepia) - De-AI writing at the layer that actually gives AI away. Fiction gets its narrative architecture repaired before anyone touches word choice; professional docu… `MIT` · Python · ★4k · 2026-12
- [ChurchCRM/CRM](https://github.com/ChurchCRM/CRM) - Free, open-source church management software for people, families, groups, events, attendance, giving, volunteers, and more. No subscription. Your data is yo… `MIT` · PHP · ★1k · 2026-12
- [twentyhq/twenty](https://github.com/twentyhq/twenty) - Twenty gives technical teams the building blocks for a custom CRM that meets complex business needs and quickly adapts as the business evolves. Twenty is the… `AGPL-3.0` · JavaScript/TypeScript · ★61.9k · 2026-12

## Santé, agriculture & secteurs

59 projets · [liste complète](liste/sante-agriculture-secteurs.md)

### Santé, agriculture, géo, énergie

- [screenpipe/screenpipe](https://github.com/screenpipe/screenpipe) - YC (S26)  Open Computer History  Continuously record your company computer work, map your workflows, help you find work worth automating, and power your agen… `MIT` · Rust · ★22.7k · 2026-12
- [Robbyant/lingbot-map](https://github.com/Robbyant/lingbot-map) - ECCV 2026 Best Paper Award Candidate LingBot-Map: Geometric Context Transformer for Streaming 3D Reconstruction. `Apache-2.0` · Python · ★19.5k · 2026-12
- [makerspet/oomwoo](https://github.com/makerspet/oomwoo) - OOMWOO is an open-source home robot vacuum you can build yourself, built using Raspberry Pi, 3D-printing, Home Assistant, Arduino and ROS2. It uses an afford… `Apache-2.0` · Python · ★13.3k · 2026-12
- [opengeos/geolibre](https://github.com/opengeos/geolibre) - A lightweight, cloud-native GIS platform for visualizing, exploring, and analyzing geospatial data. It runs in the web browser, on the desktop, on mobile, an… `MIT` · JavaScript/TypeScript · ★9.2k · 2026-12
- [traccar/traccar](https://github.com/traccar/traccar) - Open source GPS tracking platform - self-hosted or managed, 200+ device protocols. `Apache-2.0` · Java/Gradle · ★8.3k · 2026-12
- [haydenschmitty/floorplan](https://github.com/haydenschmitty/floorplan) - Claude or Codex reads your codebase and draws an interactive map of it. Every part, file and web request gets a plain-English name, and every connection betw… `MIT` · JavaScript/TypeScript · ★7.6k · 2026-11
- [Azgaar/Fantasy-Map-Generator](https://github.com/Azgaar/Fantasy-Map-Generator) - Web application generating interactive and highly customizable maps. `MIT` · JavaScript/TypeScript · ★6.3k · 2026-12
- [farm-fe/farm](https://github.com/farm-fe/farm) - Extremely fast Vite-compatible web build tool written in Rust. `MIT` · JavaScript/TypeScript · ★5.6k · 2026-12

## Éducation & savoirs

243 projets · [liste complète](liste/education-savoirs.md)

### Ressources, guides, listes

- [sickn33/antigravity-awesome-skills](https://github.com/sickn33/antigravity-awesome-skills) - Build enterprise-grade AI agents with over one thousand official skills. `MIT` · JavaScript/TypeScript · ★? · 2026-12
- [NirDiamant/agents-towards-production](https://github.com/NirDiamant/agents-towards-production) - End-to-end, code-first tutorials for building production-grade GenAI agents. From prototype to enterprise deployment. `NOASSERTION` · Python · ★22k · 2026-11
- [MadsLorentzen/ai-job-search](https://github.com/MadsLorentzen/ai-job-search) - An AI-powered job application framework built on Claude Code. Fork it, fill in your profile, and let Claude evaluate job postings, tailor your CV, write cove… `MIT` · Python · ★74.5k · 2026-12
- [labmlai/annotated_deep_learning_paper_implementations](https://github.com/labmlai/annotated_deep_learning_paper_implementations) - 60+ Implementations/tutorials of deep learning papers with side-by-side notes; including transformers (original, xl, switch, feedback, vit, ...), optimizers… `MIT` · Python · ★67.8k · 2026-11
- [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills) - A collection of 177 scientific and research skills for AI agents, created by K-Dense. The skills cover biology, chemistry, medicine, physics, engineering, Ea… `MIT` · Python · ★59.5k · 2026-11
- [anthropics/claude-cookbooks](https://github.com/anthropics/claude-cookbooks) - A collection of notebooks/recipes showcasing some fun and effective ways of using Claude. `MIT` · Python · ★55.6k · 2026-11
- [luongnv89/claude-howto](https://github.com/luongnv89/claude-howto) - A visual, example-driven guide to Claude Code, from basic concepts to advanced agents, with copy-paste templates that bring immediate value. `MIT` · Python · ★47.8k · 2026-11
- [wshobson/agents](https://github.com/wshobson/agents) - Use one collection of plugins, agents, skills, and commands across Claude Code, OpenAI Codex CLI, Cursor, OpenCode, Antigravity CLI, GitHub Copilot, and Pi.… `MIT` · Python · ★43.2k · 2026-12

### Apprentissage, LMS, école

- [HKUDS/DeepTutor](https://github.com/HKUDS/DeepTutor) - DeepTutor is an agent-native learning workspace that connects tutoring, problem solving, quiz generation, research, visualization, and mastery practice in on… `Apache-2.0` · Python · ★65.5k · 2026-12
- [THU-MAIC/OpenMAIC](https://github.com/THU-MAIC/OpenMAIC) - Open Multi-Agent Interactive Classroom, Get an immersive, multi-agent learning experience in just one click. `MIT` · JavaScript/TypeScript/Next.js · ★45.7k · 2026-12
- [ashishpatel26/500-AI-Agents-Projects](https://github.com/ashishpatel26/500-AI-Agents-Projects) - The 500 AI Agents Projects is a curated collection of AI agent use cases across various industries. It showcases practical applications and provides links to… `MIT` · Python · ★41k · 2026-11
- [aishwaryanr/awesome-generative-ai-guide](https://github.com/aishwaryanr/awesome-generative-ai-guide) - A one stop repository for generative AI research updates, interview resources, notebooks and much more! `MIT` · JavaScript/TypeScript · ★30.5k · 2026-11
- [mrdbourke/pytorch-deep-learning](https://github.com/mrdbourke/pytorch-deep-learning) - Materials for the Learn PyTorch for Deep Learning: Zero to Mastery course. `MIT` · Python · ★19.5k · 2026-09
- [ed-donner/llm_engineering](https://github.com/ed-donner/llm_engineering) - Repo to accompany my mastering LLM engineering course. `MIT` · Python · ★8.2k · 2026-11
- [farzaa/clicky](https://github.com/farzaa/clicky) - It's an AI teacher that lives as a buddy next to your cursor. It can see your screen, talk to you, and even point at stuff. `MIT` · Swift/iOS · ★8.1k · 2026-10
- [ed-donner/agents](https://github.com/ed-donner/agents) - Repo for the Complete Agentic AI Engineering Course. `MIT` · Python · ★6.7k · 2026-11

## Contenu & médias

455 projets · [liste complète](liste/contenu-medias.md)

### Vidéo, audio, image

- [Genymobile/scrcpy](https://github.com/Genymobile/scrcpy) - This application mirrors Android devices (video and audio) connected via USB or TCP/IP and allows control using the computer's keyboard and mouse. It does no… `Apache-2.0` · C/C++/Gradle · ★156.5k · 2026-11
- [harry0703/MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo) - MoneyPrinterTurbo generates HD short videos from a keyword using AI. `MIT` · Python · ★147.5k · 2026-12
- [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) - HyperFrames: write HTML, render video, no React needed. `Apache-2.0` · JavaScript/TypeScript · ★95.6k · 2026-12
- [hugohe3/ppt-master](https://github.com/hugohe3/ppt-master) - AI turns documents or topics into real, native PowerPoint decks,with native shapes, transitions and animations, data-backed charts and tables on demand, audi… `MIT` · Python · ★82.3k · 2026-12
- [remotion-dev/remotion](https://github.com/remotion-dev/remotion) - Video tools for the agent era. `MIT` · JavaScript/TypeScript · ★77.6k · 2026-12
- [jamiepine/voicebox](https://github.com/jamiepine/voicebox) - The open-source AI voice studio. Clone any voice. Generate speech. Dictate into any app. Talk to agents in voices you own. The full voice I/O stack, running… `MIT` · Python · ★61.8k · 2026-12
- [microsoft/VibeVoice](https://github.com/microsoft/VibeVoice) - Open-Source Frontier Voice AI. `MIT` · Python · ★57.7k · 2026-10
- [mudler/LocalAI](https://github.com/mudler/LocalAI) - LocalAI is the open-source AI engine. Run any model - LLMs, vision, voice, image, video - on any hardware. No GPU required. `MIT` · Go · ★50.7k · 2026-12

### Sites, CMS, no-code

- [4ian/GDevelop](https://github.com/4ian/GDevelop) - Open-source, cross-platform 2D/3D/multiplayer game engine designed for everyone. `MIT` · JavaScript/TypeScript · ★29.6k · 2026-12
- [emdash-cms/emdash](https://github.com/emdash-cms/emdash) - A full-stack TypeScript CMS built on Astro. EmDash takes the ideas that made WordPress dominant -- extensibility, admin UX, a plugin ecosystem -- and rebuild… `MIT` · JavaScript/TypeScript · ★14.7k · 2026-12
- [mmistakes/minimal-mistakes](https://github.com/mmistakes/minimal-mistakes) - Minimal Mistakes is a flexible two-column Jekyll theme, perfect for building personal sites, blogs, and portfolios. `MIT` · JavaScript/TypeScript · ★13.6k · 2026-12
- [OrchardCMS/OrchardCore](https://github.com/OrchardCMS/OrchardCore) - Orchard Core is an open-source, modular, multi-tenant application framework and CMS for ASP.NET Core. `BSD-3-Clause` · C#/.NET · ★8.2k · 2026-12
- [bethington/ghidra-mcp](https://github.com/bethington/ghidra-mcp) - Ghidra MCP Server , 200+ MCP tools for AI-powered reverse engineering. GUI plugin + headless server, lazy tool loading, convention enforcement, batch operati… `Apache-2.0` · Python/Maven · ★6.4k · 2026-11
- [manavarya09/design-extract](https://github.com/manavarya09/design-extract) - Extract any website's complete design system with one command. DTCG tokens, semantic+primitive+composite, MCP server for Claude Code/Cursor/Windsurf, multi-p… `MIT` · JavaScript/TypeScript · ★5.3k · 2026-12
- [vercel-labs/vgpu](https://github.com/vercel-labs/vgpu) - Vgpu is a TypeScript library for WebGPU: typed shader imports, a tiny gpu-first API, and the same code running in the browser, headless Node, and your test s… `MIT` · JavaScript/TypeScript · ★2.8k · 2026-12
- [amitshekhariitbhu/forward-deployed-engineer-roadmap](https://github.com/amitshekhariitbhu/forward-deployed-engineer-roadmap) - Forward Deployed Engineer Roadmap - A step-by-step roadmap to become a Forward Deployed Engineer (FDE) in AI, with a blog for every topic. `Apache-2.0` · Non précisé · ★1.1k · 2026-12

## Productivité & collaboration

169 projets · [liste complète](liste/productivite-collaboration.md)

### Notes, docs, gestion de projet

- [toeverything/AFFiNE](https://github.com/toeverything/AFFiNE) - There can be more than Notion and Miro. AFFiNE(pronounced ə‘fain) is a next-gen knowledge base that brings planning, sorting and creating all together. Priva… `MIT` · JavaScript/TypeScript · ★82.3k · 2026-12
- [usememos/memos](https://github.com/usememos/memos) - Memos is a timeline for your notes, and it belongs to you. Write in Markdown, post in seconds, and choose who sees each memo: just you, the people you invite… `MIT` · Go · ★64.9k · 2026-12
- [go-gitea/gitea](https://github.com/go-gitea/gitea) - The goal of Gitea is to make the easiest, fastest, and most painless way of setting up a self-hosted all-in-one software development service, including Git h… `MIT` · Go · ★59.5k · 2026-12
- [s1dashu/quiet-md](https://github.com/s1dashu/quiet-md) - Blazing-fast native notes app and rich-text editor for macOS, Windows, and Linux. Built with Rust + GPUI. Local-first and beautifully designed. `MIT` · Rust · ★3.4k · 2026-12
- [opf/openproject](https://github.com/opf/openproject) - OpenProject is a web-based open source project management software for teams and organizations that require transparency, flexibility, and data sovereignty. `GPL-3.0` · Ruby/Rails · ★18k · 2026-12
- [Achilng/floral-notepaper](https://github.com/Achilng/floral-notepaper) - Stop wrestling with bloated note apps when all you need is a quick note on the d... `MIT` · JavaScript/TypeScript · ★? · 2026-11
- [excalidraw/excalidraw](https://github.com/excalidraw/excalidraw) - An open source hand-drawn style whiteboard, collaborative and end-to-end encrypt... `MIT` · JavaScript/TypeScript · ★? · 2026-12
- [gamosoft/NoteDiscovery](https://github.com/gamosoft/NoteDiscovery) - Your Self-Hosted Knowledge Base. `MIT` · Python · ★? · 2026-11

## Données & infrastructure

475 projets · [liste complète](liste/donnees-infrastructure.md)

### Auto-hébergement, DevOps, réseau

- [kubernetes/kubernetes](https://github.com/kubernetes/kubernetes) - Kubernetes, also known as K8s, is an open source system for managing containerized applications across multiple hosts. It provides basic mechanisms for the d… `Apache-2.0` · Go · ★129.2k · 2026-12
- [louislam/uptime-kuma](https://github.com/louislam/uptime-kuma) - A fancy self-hosted monitoring tool. `MIT` · JavaScript/TypeScript · ★95.2k · 2026-12
- [pingdotgg/t3code](https://github.com/pingdotgg/t3code) - T3 Code from the Ping team, the folks behind the T3 stack. `MIT` · JavaScript/TypeScript · ★88.9k · 2026-12
- [prometheus/prometheus](https://github.com/prometheus/prometheus) - Prometheus, a Cloud Native Computing Foundation project, is a systems and service monitoring system. It collects metrics from configured targets at given int… `Apache-2.0` · Go · ★68.2k · 2026-12
- [rustfs/rustfs](https://github.com/rustfs/rustfs) - RustFS is an open-source, S3-compatible high-performance object storage system supporting migration and coexistence with other S3-compatible platforms such a… `Apache-2.0` · Rust · ★36.9k · 2026-12
- [k3s-io/k3s](https://github.com/k3s-io/k3s) - Lightweight Kubernetes. `Apache-2.0` · Go · ★34.6k · 2026-12
- [xtool-org/xtool](https://github.com/xtool-org/xtool) - Cross-platform Xcode replacement. Build and deploy iOS apps with SwiftPM on Linux, Windows, macOS. `MIT` · Swift/iOS · ★16.4k · 2026-12
- [oblien/openship](https://github.com/oblien/openship) - Openship is a self-hosted deployment platform that lets you own the whole stack. `Apache-2.0` · JavaScript/TypeScript · ★15.5k · 2026-12

### Bases de données, analytics

- [coollabsio/coolify](https://github.com/coollabsio/coolify) - Coolify is an open-source and self-hostable alternative to Heroku, Netlify, and Vercel. It helps you manage servers, applications, and databases on your own… `Apache-2.0` · PHP/Laravel · ★67.7k · 2026-12
- [AykutSarac/jsoncrack.com](https://github.com/AykutSarac/jsoncrack.com) - Innovative and open-source visualization application that transforms various data formats, such as JSON, YAML, XML and CSV into interactive graphs. `Apache-2.0` · JavaScript/TypeScript · ★44.7k · 2026-11
- [PostHog/posthog](https://github.com/PostHog/posthog) - PostHog, the open-source product analytics platform with 800+ contributors. `MIT` · Python/Django · ★41.4k · 2026-12
- [henrygd/beszel](https://github.com/henrygd/beszel) - Lightweight server monitoring with historical data, docker stats, and alerts. `MIT` · Go · ★27.9k · 2026-12
- [Lissy93/dashy](https://github.com/Lissy93/dashy) - 🚀 A self-hostable personal dashboard built for you. Includes status-checking, widgets, themes, icon packs, a UI editor and tons more! `MIT` · JavaScript/TypeScript · ★27.1k · 2026-11
- [tursodatabase/turso](https://github.com/tursodatabase/turso) - Turso is an in-process SQL database written in Rust, compatible with SQLite. It runs in production today at multiple organizations. `MIT` · Rust · ★25.4k · 2026-12
- [dolthub/dolt](https://github.com/dolthub/dolt) - Dolt is a SQL database that you can fork, clone, branch, merge, push and pull just like a Git repository. `Apache-2.0` · Go · ★25k · 2026-12
- [qax-os/excelize](https://github.com/qax-os/excelize) - Go language library for reading and writing Microsoft Excel™ (XLAM / XLSM / XLSX / XLTM / XLTX) spreadsheets. `BSD-3-Clause` · Go · ★21.2k · 2026-12

## Sécurité

88 projets · [liste complète](liste/securite.md)

### Cybersécurité, vie privée

- [nationalsecurityagency/ghidra](https://github.com/nationalsecurityagency/ghidra) - Ghidra is a software reverse engineering (SRE) framework. `Apache-2.0` · Java/Gradle · ★102.1k · 2026-12
- [keycloak/keycloak](https://github.com/keycloak/keycloak) - Open Source Identity and Access Management. `Apache-2.0` · Java/Maven · ★38.2k · 2026-12
- [gitleaks/gitleaks](https://github.com/gitleaks/gitleaks) - Gitleaks: catch passwords, API keys and tokens in your git repos before someone else does. `MIT` · Go · ★31.5k · 2026-10
- [zephyrproject-rtos/zephyr](https://github.com/zephyrproject-rtos/zephyr) - The Zephyr Project is a scalable real-time operating system (RTOS) supporting multiple hardware architectures, optimized for resource constrained devices, an… `Apache-2.0` · C/C++ · ★17.3k · 2026-12
- [ffuf/ffuf](https://github.com/ffuf/ffuf) - Ffuf: the fast Go web fuzzer bug bounty hunters keep in their toolbox. `MIT` · Go · ★17.2k · 2026-09
- [redcanaryco/atomic-red-team](https://github.com/redcanaryco/atomic-red-team) - Small and highly portable detection tests based on MITRE's ATT&CK. `MIT` · C/C++ · ★13k · 2026-11
- [google/osv-scanner](https://github.com/google/osv-scanner) - Use OSV-Scanner to find existing vulnerabilities affecting your project's dependencies. `Apache-2.0` · Go · ★11.7k · 2026-12
- [reconurge/flowsint](https://github.com/reconurge/flowsint) - Flowsint: open-source OSINT with a visual graph interface that actually makes sense. `Apache-2.0` · JavaScript/TypeScript · ★10.3k · 2026-10

## IA & agents

1223 projets · [liste complète](liste/ia-agents.md)

### Agents, assistants, LLM

- [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) - Agent Skills: Addy Osmani packaged a senior engineer's workflow so your AI coding agent stops winging it. `MIT` · JavaScript/TypeScript · ★122.5k · 2026-12
- [affaan-m/ECC](https://github.com/affaan-m/ECC) - ECC: the agent performance optimization system that blew up overnight. `MIT` · JavaScript/TypeScript · ★316.2k · 2026-11
- [dietrichgebert/ponytail](https://github.com/dietrichgebert/ponytail) - Ponytail makes your AI agent think like the laziest senior dev in the room. `MIT` · JavaScript/TypeScript · ★204.5k · 2026-11
- [earendil-works/pi](https://github.com/earendil-works/pi) - Pi is the AI agent toolkit that unifies everything into one CLI. `MIT` · JavaScript/TypeScript · ★125.6k · 2026-12
- [farion1231/cc-switch](https://github.com/farion1231/cc-switch) - The All-in-One Manager for Claude Code, Claude Desktop, Codex, Gemini CLI, Grok Build, OpenCode, OpenClaw, Hermes Agent, Pi & MiniMax Code. `MIT` · Rust · ★159.1k · 2026-12
- [garrytan/gstack](https://github.com/garrytan/gstack) - Garry Tan open-sourced his entire Claude Code setup, 23 tools included. `MIT` · JavaScript/TypeScript · ★142.5k · 2026-12
- [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman) - Caveman: "Why use many token when few token do trick". `Apache-2.0` · Go · ★124.8k · 2026-11
- [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill) - Portable Agent Skills that upgrade AI-built interfaces: stronger layout, typography, motion, and spacing instead of boilerplate-looking UIs. This repo also i… `MIT` · JavaScript/TypeScript · ★125.4k · 2026-11

## Développement logiciel

676 projets · [liste complète](liste/developpement-logiciel.md)

### Outils dev, CLI, frameworks

- [gathin23/cleanyourtv](https://github.com/gathin23/cleanyourtv) - Debloat any Android or Google TV over Wi-Fi and get an Apple TV-style home. `MIT` · Python · ★62.9k · 2026-12
- [usebruno/bruno](https://github.com/usebruno/bruno) - Opensource IDE For Exploring and Testing API's (lightweight alternative to Postman/Insomnia). `MIT` · JavaScript/TypeScript · ★48.7k · 2026-12
- [phaserjs/phaser](https://github.com/phaserjs/phaser) - Phaser is a fun, free and fast 2D game framework for making HTML5 games for desktop and mobile web browsers, supporting Canvas and WebGL rendering. `MIT` · JavaScript/TypeScript · ★40.9k · 2026-12
- [utmapp/UTM](https://github.com/utmapp/UTM) - UTM is a full featured system emulator and virtual machine host for iOS, macOS, and visionOS. It is based off of QEMU. In short, it allows you to run Windows… `Apache-2.0` · Swift/iOS · ★37.2k · 2026-11
- [iBotPeaches/Apktool](https://github.com/iBotPeaches/Apktool) - A tool for reverse engineering Android apk files. `Apache-2.0` · Java/Gradle · ★27.5k · 2026-12
- [nilbuild/driver.js](https://github.com/nilbuild/driver.js) - A lightweight, dependency-free JavaScript library for guiding user focus across the page. `MIT` · JavaScript/TypeScript · ★27.3k · 2026-11
- [mihonapp/mihon](https://github.com/mihonapp/mihon) - Full-featured reader. Discover and read manga, webtoons, comics, and more – easier than ever on your Android device. `Apache-2.0` · Kotlin/Android/Gradle · ★25.9k · 2026-12
- [Lakr233/vphone-cli](https://github.com/Lakr233/vphone-cli) - Vphone-cli boots real virtual iPhones on your Mac natively. `MIT` · Swift/iOS · ★17.2k · 2026-12

## Divers & expérimental

570 projets · [liste complète](liste/divers-experimental.md)

### Divers

- [golang/go](https://github.com/golang/go) - The Go programming language: the boring, fast, single-binary language behind half your infrastructure. `BSD-3-Clause` · Go · ★139.8k · 2026-12
- [obra/superpowers](https://github.com/obra/superpowers) - Superpowers just crossed 293,000 stars and I finally understand why. `MIT` · Shell · ★332.5k · 2026-11
- [OpenCut-app/OpenCut](https://github.com/OpenCut-app/OpenCut) - OpenCut, the open-source CapCut alternative. `MIT` · JavaScript/TypeScript · ★99.9k · 2026-09
- [spring-projects/spring-boot](https://github.com/spring-projects/spring-boot) - Spring Boot helps you to create Spring-powered, production-grade applications and services with absolute minimum fuss. It takes an opinionated view of the Sp… `Apache-2.0` · Java/Gradle · ★82k · 2026-12
- [agalwood/Motrix](https://github.com/agalwood/Motrix) - Motrix is a clean, full-featured desktop download manager for HTTP, FTP, BitTorrent, magnet links, and more. `MIT` · JavaScript/TypeScript · ★59.2k · 2026-12
- [omacom/omarchy](https://github.com/omacom/omarchy) - Omarchy is a beautiful, fun & agentic Linux distribution by DHH. `MIT` · Shell · ★48.1k · 2026-12
- [spacedriveapp/spacedrive](https://github.com/spacedriveapp/spacedrive) - Spacedrive is an open source cross-platform file explorer, powered by a virtual distributed filesystem written in Rust. `Apache-2.0` · JavaScript/TypeScript/Bun · ★39.7k · 2026-12
- [block/buzz](https://github.com/block/buzz) - A hive mind communication platform. `Apache-2.0` · JavaScript/TypeScript · ★37.9k · 2026-12


## Sources et attribution

Les sélections viennent de [opensourceprojects.dev](https://www.opensourceprojects.dev) et de [bestgithubrepositories.com](https://bestgithubrepositories.com) ; chaque fiche de `data/projects.jsonl` garde le lien vers la page source. Les descriptions sont celles des sites ou des dépôts. La collecte respecte les `robots.txt` des deux sites, s'identifie par son User-Agent et attend une seconde entre deux pages. Les informations de licence sont indicatives : vérifiez la licence du commit que vous forkez.

Code sous licence MIT, catalogue sous CC0 (voir [LICENSE](LICENSE)).
