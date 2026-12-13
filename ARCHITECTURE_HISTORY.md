# Nubenetes Architecture History & Learning Diary

> This document preserves the detailed structural evolution notes, README sync history, block-evasion notes, and chronological 2026 learning diary archived from [`GEMINI.md`](GEMINI.md) so the 62 Core Mandates remain compact and untruncated in agent context windows. Canonical operational rules live in [`AGENTS.md`](AGENTS.md).

## 🛠️ Structural Evolution & Navigation

*   **No Link Limits**: There are NO hard limits on the number of links per page or per section (##/###). Nubenetes is built to host thousands of references.
*   **TOC Consistency**: Every `.md` page (including the main index `docs/index.md`) MUST maintain an internal Table of Contents (TOC) at the beginning. This TOC must include all sections (##) and subsections (###) nested correctly using a numbered list format with working anchors.
*   **Relative References & Anchors**:
    *   **Internal**: Use simplified lowercase slugs for anchors (remove special characters, replace spaces with hyphens).
    *   **External/Cross-page**: Ensure references between different `.md` files are correct and up-to-date.
*   **Main Index Maintenance (`docs/index.md`)**:
    *   `docs/index.md` is the landing page for nubenetes.com and the primary entry point. It MUST be updated whenever a new page is added or a major category is renamed.
    *   **Top Links Preservation**: The "Motivation" section in `docs/index.md` contains highly relevant links. These MUST be preserved even if they are duplicated in other thematic pages. The AI should prioritize keeping this index curated and high-signal.
*   **Intelligent Internal Reorganization**:
    *   **No File Splitting**: Do NOT create new `.md` files unless strictly necessary for a major new theme. Prefer creating new sub-sections (## or ###) within existing files to maintain order.
    *   **Semantic Polish**: When a section becomes excessively flat, the AI should propose and implement a reorganization into logical sub-sections purely to improve readability and classification, without restricting the volume of content.
*   **Navigation Integrity**: Every structural change must be reflected in:
    *   `mkdocs.yml` (Navigation menu).
    *   `v2-mkdocs.yml` (V2 Navigation menu).
    *   `docs/index.md` (Main Table of Contents).
    *   The internal TOC of the modified page.
*   **Orphan Curation**: Periodically audit the `docs/` folder to find unlinked files and integrate them into the navigation based on their topic.

## 📊 Mermaid Diagram Best Practices

To ensure robust rendering across GitHub, VSCode, and MkDocs, follow these standards when creating or modifying Mermaid diagrams:

1.  **Mandatory Node Label Quoting**: ALWAYS wrap node labels in double quotes (e.g., `A["Label Text"]`). This is a hard requirement for all diagrams to ensure robust rendering and prevent truncation or parsing errors across GitHub, VSCode, and MkDocs.
2.  **Label Length & Multi-line Support**: Keep labels concise (under 25 characters). If a label is longer, you MUST use the HTML `<br/>` tag to force a line break (e.g., `A["Long Label<br/>Split in Two"]`) to prevent horizontal clipping.
3.  **Explicit Direction**: Use `graph TD` (Top-Down) for deep hierarchies and `graph LR` (Left-to-Right) for flat process flows to optimize readability and prevent horizontal clipping.
4.  **Syntax Validation**: Before committing, verify the syntax using a Mermaid previewer. Common pitfalls include:
    *   Unescaped brackets `[` or `]` inside labels.
    *   Missing semicolons or newlines between node definitions.
    *   Recursive loops without proper termination.
5.  **No Special Characters in ID**: Node IDs should be simple alphanumeric strings (e.g., `A`, `B`, `START`). Never use spaces or special characters in the ID itself, only in the quoted label.

## 🛡️ Repository Policies & Branch Protection

To maintain the integrity of the archive and ensure the AI agents operate correctly:

1.  **Trunk Hierarchy**:
    *   `master`: Single canonical trunk for production, CI schedules, inventory, V1/V2 sources, and automated enrichment pipelines.
    *   `feat/*`, `fix/*`, `bot/*`: Short-lived working branches created from `master` and merged back via Pull Request.
2.  **Pull Request & Direct Bot Synchronization**:
    *   Human contributors and AI feature work MUST target `master` via short-lived branches and formal Pull Requests (`gh pr create --base master`).
    *   AI agents MUST NEVER bypass PR review for code/structural changes via ad-hoc force pushes to `master` or `main`.
    *   `07.2. Markdown Linter` (Stage 1 sandbox) and `07.1. PR Guardian AI` (Stage 2 trusted gatekeeper) automatically verify, approve, and merge compliant PRs while holding external structural changes open for `@inafev`.
    *   Automated `[skip ci]` state pipelines (`03.1`–`05.1`, `09`) and `07.1` `GITHUB_TOKEN` PR merges serialize updates on `master` via concurrency groups and trigger `04.1. V2 Publisher` / [`06.deploy_final.yml`](.github/workflows/06.deploy_final.yml) through `workflow_run` deduplication.
3.  **Tagging & Releases**:
    *   Version tags (`git tag -a vX.Y.Z`) and GitHub Releases (`gh release create`) are cut directly from `master` after PR merge and validation.

## 📝 README Synchronization & Maintenance Protocols

The `README.md` is the primary entry point for Nubenetes and must accurately reflect the state of both the **V1 (Exhaustive)** and **V2 (Elite)** editions. AI agents and contributors MUST follow these protocols:

### 1. Mandatory Updates Before Release on `master`
Whenever structural, algorithmic, or inventory changes land on `master`, `README.md` must be kept audited and synchronized (automatically by `04.1`/`05.1` or manually via `src/readme_updater.py`) to maintain "Source of Truth" status.

### 2. Metric Recalculation (Database-First)
Whenever a significant curation cycle (automatic or manual) is completed, the README MUST be updated using the **Unified Metadata Database** (`inventory.yaml`) as the sole source of truth:
*   **Database-Driven Exactness**: Link counts and density tables MUST NOT be derived from `grep` or file-system scans. They must reflect the actual entries in the inventory.
*   **Link Counts:** Update the "Heart of Nubenetes" table with the current total link count and specialized page count.
*   **Top Categories:** Recalculate the density of the top 10 categories based on metadata.
*   **Historical Growth:** Add/update the monthly surge rows in the "2026: The Agentic Monthly Surge" table.

### 3. Visual & Diagram Sync
*   **Mermaid Charts:** 
    - Update the "Major Ecosystem Pillars" pie chart to align with the **Strategic Dimensions** defined in the V2 portal.
    - **Annual Growth Metrics**: Include a Mermaid `xychart-beta` bar chart comparing "Commits" and "Estimated New Refs" side-by-side for each year, perfectly synchronized with the Annual Growth Summary table.
*   **Linguistic Diversity**: Maintain a dedicated chart visualizing the project's commitment to **Global Access** (Mandate 10).
*   **Architecture Flow**: If the Agentic Stack or the deployment lifecycle changes, the corresponding Mermaid diagrams MUST be updated immediately.
*   **Robustness**: Follow the "Mermaid Diagram Best Practices" (node quoting, explicit direction) as defined in this document.

### 4. V1 vs V2 Alignment
*   Ensure any changes to the `V2VisionEngine` or the elite selection criteria are reflected in the "Dual-Edition Architecture" section.
*   Update the "Comparison Matrix" if the technical differences between V1 and V2 evolve.

### 5. Automation vs Manual Intervention
*   **Automated Updates**: The Agentic Bot should ideally include a step to refresh these metrics in its curation PRs.
*   **Manual Fallback**: If a manual update is performed (emergency fixes, structural changes), the human/AI agent is responsible for manually running the metric extraction scripts and updating the `README.md` accordingly.
*   **README Integrity Guardrail**: Whenever `README.md` is modified, the agent MUST execute `python3 src/safety_readme.py`. This tool verifies the presence and correct numbering of all **15 mandatory technical sections**. Any PR that fails this audit MUST NOT be merged.
*   **Algorithm-README Sync**: Whenever the AI curation logic, model tiering, or the extraction algorithm is modified (e.g., `src/gemini_utils.py` or `src/v2_optimizer.py`), the `README.md` MUST be updated to reflect these technical changes in the "Agentic Stack" and "Architectural Shift" sections.

*   **Hierarchical README Maintenance**: Whenever `README.md` is modified, the Table of Contents (TOC) MUST be updated to reflect all changes in sections (H2) and subsections (H3). All titles in the document MUST include hierarchical numbering (e.g., "1. Section", "1.1. Subsection") perfectly synchronized with the TOC.
*   **Universal Title Standards**: Emojis and ampersands (&) MUST NOT be used in any section titles or Table of Contents. Ampersands MUST be replaced with "and". All anchors MUST be lowercase slugs (Mandate 30).
*   **Asset Inventory and Configuration**: The `README.md` MUST maintain a "Repository Inventory and Configuration" section (Section 13) that provides an exhaustive list of all key configuration files, centralized metadata databases, autonomous workflows, and core source code files. Each item MUST be linked using a relative Markdown path (e.g., `[file.yaml](data/file.yaml)`) to facilitate direct navigation.
*   **Source Transparency**: Specific curation sources (e.g., X.com accounts) MUST be documented in the "Agentic AI Engine" section of the `README.md`. Any addition or removal of primary sources in `data/curation_sources.yaml` requires a corresponding update to the documentation.

## 🚀 Block Evasion Strategies

The bot must rotate between profiles to avoid detection:
1.  **Desktop/Google**: Standard desktop request.
2.  **Mobile/Twitter**: Mobile request with Twitter Referer (high success rate).
3.  **Playwright/LinkedIn**: Real navigation with JS enabled.
4.  **Firefox/Reddit**: Alternative desktop profile.

## 📈 Learning Diary (Improvement History)

*   **May 2026**: Initial implementation of the autonomous engine with Playwright and GitHub API.
*   **May 2026**: Added Multidimensional Evasion system (5 attempts, profile rotation).
*   **May 2026**: Creation of `AgenticCurator` for navigation audit and repository consolidation.
*   **May 2026**: Generation of PRs with visual analytics (Mermaid) and Health Matrix.
*   **May 2026**: Implementation of Backup-based Curation (JSON/MD) to avoid X.com blocks.
*   **May 2026**: Implementation of multi-source curation and category-based filtering in GitHub Workflow.
*   **May 2026**: Introduction of **Nubenetes V2 (Agentic Elite)** architecture. Implemented persistent `v2-docs/` storage, the `v2_optimizer.py` engine for 2026 standard filtering, and a dual-deployment pipeline to host both V1 (Exhaustive) and V2 (Elite) versions in parallel.
*   **May 2026**: **V1 Restoration & V2 Optimization**:
    - **V1 Integrity Restored**: Recovered all V1 files in `docs/` to ensure original descriptive content and images are preserved.
    - **V2 Navigation Fixed**: Converted V2 top bar to a flat structure for better UX and link stability.
    - **Relative Asset Routing**: Updated all V2 image and configuration paths to point relatively to `../docs/` to avoid asset duplication.
    - **Rendering & Path Resolution**: Restored `use_directory_urls: true` to prioritize SEO and clean URLs. Standardized on root-relative paths for manual HTML assets and `<center markdown="1">` for Markdown content within HTML blocks to prevent asset breakage across directory levels.
    - **Optimizer Alignment**: Hardened `src/v2_optimizer.py` to enforce these architectural rules (flat navigation, relative paths, and resilient V1 content extraction).
    - **Incremental Elite Engine**: Implemented a sophisticated V2 sync strategy using `data/centralized YAML inventory`.
        - **Automatic Detection**: The `agentic_v2_builder.yml` workflow now triggers automatically whenever `docs/` changes or after a curation run.
        - **Cost Efficiency**: Only NEW links from V1 are sent to Gemini. Existing links use cached AI evaluations but are locally "upgraded" with real-time GitHub metadata (stars/dates) and dynamic maturity tagging.
        - **Maturity Taxonomy**: Replaced generic labels with a professional 5-tier system (`[DE FACTO STANDARD]`, `[ENTERPRISE-STABLE]`, `[EMERGING]`, `[LEGACY]`, `[GUIDE]`) explained in the V2 Index.
        - **Mandatory Descriptions**: Every resource in V2 MUST have a description. If the V1 source is missing one, the Optimizer uses Gemini to generate a professional 1-2 sentence summary and caches it.
        - **Manual Control**: The workflow supports a `force_reevaluate` flag for full architectural refreshes.
*   **May 2026**: **V2 UI Hardening & Unified Curation Engine**:
    - **Highlighting Fixed**: Enabled `pymdownx.mark` in V2 and implemented strategic highlighting (`==text==`) for top-tier/Standard resources.
    - **Clean Chronology**: Refined V1 and V2 engines to hide `(N/A)` dates, providing a cleaner UI.
    - **Impact-Driven Synthesis**: Shifted V2 mission from pure "chronological clarity" to "impact-driven synthesis", prioritizing Stars/Impact over dates while maintaining chronological data.
    - **Relevance-First Sorting**: Updated V2 logic to prioritize Stars/Impact over dates within dimension categories.
    - **Unified Metadata Engine**: Integrated V2's year extraction and professional description logic into the main V1 curation workflow (`src/agentic_curator.py`).
    - **Advanced MVQ Cleaning**: Upgraded the `IntelligentLinkCleaner` to use V2's MVQ logic (GitHub activity checks) and unbuffered real-time logging.
    - **Smart Batching (Performance Fix)**: AI enrichment MUST exclusively use batch processing (e.g., 10 links per prompt). Individual AI calls within large loops are strictly forbidden to prevent 429 rate limit deadlocks and workflow hangs.
    - **Maturity Audit Transparency**: All curation workflows MUST maintain the **Maturity Audit Log** (`v2-docs/audit-log.md`) to document technical promotions, reclassifications, and AI-driven curation decisions.
    - **Database-First Resilience**: Implemented a global YAML inventory as the system's "Persistent Memory," reducing AI costs by >90% through metadata reuse.
    - **Technical Immutability (V1)**: Established strict preservation rules for human-curated titles, stars, and deep-links to ensure AI optimization never sacrifices technical depth.
    - **Self-Healing Infrastructure**: Added automatic GitHub branch recovery (master -> main) and parked domain detection to rescue broken links and eliminate expired content.
    *   **AI Observability & Transparency (May 2026)**:
        - **Session Tracking**: Every AI call MUST be tracked via `SESSION_TRACKER` to record model usage and key health.
        - **Infrastructure Reporting**: All curation PRs MUST include the `Intelligence Report` to provide transparency on models used (Pro vs Flash) and API key identities (Identity A/B).
        - **Dynamic Discovery**: Agents MUST utilize the dynamic discovery engine to automatically adopt the newest Gemini models and rotate keys upon reaching quotas.
    - **Engineering Blog Discovery**: Integrated RSS/Atom ingestion into the curation engine to source high-depth architectural content directly from top-tier technical companies.
    - **CI/CD Hardening & Trigger Loop Prevention (May 2026)**:
        - **Trigger Loop Prevention**: Implemented `[skip ci]` message filtering across all workflows to prevent infinite loops after automated merges.
        - **Concurrency Control**: Added mandatory concurrency groups to all workflows to prevent race conditions during parallel automated updates.
        - **Playwright Caching**: Integrated `actions/cache` for Playwright binaries to reduce curation/cleaning setup time by >70%.
        - **Metric Consolidation**: Integrated `README.md` metric synchronization directly into the `V2 Agentic Builder` workflow to reduce redundant maintenance commits on the `develop` branch.
        - **O'Reilly Learning Flow**: Refined the O'Reilly-style technical hierarchy in the V2 portal to ensure a logical knowledge progression from foundations to advanced internals.
    - **Platinum Maintenance & Security (May 2026)**:
        - **Automated Triage System**: The health monitoring engine MUST open/update a GitHub Issue whenever high-value resources (`review_required`) fail validation. This ensures visibility for manual rescue attempts.
        - **OpenGraph Social Cards**: The V2 Portal MUST generate dynamic social sharing cards for every page using the `social` plugin to maximize ecosystem engagement.
        - **Dependency Guard (Dependabot)**: Automated monitoring of Python and GitHub Action dependencies is mandatory. Any security vulnerability MUST be addressed via prioritized bot-generated PRs.

    - **AI Dimension**: Renamed from "Intelligent Control Plane" for better industry alignment.
    - **Zero-to-Hero Grouping**: Implemented complexity-based levels (Fundamentals to Architect) for high-density learning paths.
    - **Special Assets Logic**: Integrated data/special_assets.yaml to ensure exhaustive preservation of critical lists (Introduction, YAML, Awesome repos).
*   **May 2026**: **Modernization of CI/CD, MkDocs Features, and UI (Cyber Cloud)**:
    - **Native GitHub Pages**: Migrated deployment to use native artifacts instead of the `gh-pages` branch for improved security and speed.
    - **CI/CD Caching**: Implemented `cache: pip` via `requirements.txt` to significantly speed up build times.
    - **V2 Elite Cyber Cloud Aesthetic**: Upgraded UI with high-contrast pure black backgrounds, neon cyan accents, advanced glassmorphism, and hover glow effects.
    - **Visual Identity Modernization**: Replaced the legacy car favicon with a new modern "Gemini construction car" PNG (`favicon-car-modern.png`) to improve search engine appearance and brand consistency.
    - **MkDocs Features Enabled**: Activated native Privacy Plugin (GDPR compliance), Pruned Navigation (performance), Social Cards in V1, Code Copy, Tab Sync, and Tooltips.
    - **Announce Banner**: Added a global announcement banner to V1 directing users to the V2 Elite Portal.
    - **Resilient Architectural Refinements (Phase 2)**:
        - **Fast-Track V2 Elite Builder**: Optimized the builder to run sequentially for maximum stability and simplicity, bypassing the overhead of distributed systems.
        - **Workflow Hardening (Race Condition Fix)**: Implemented a mandatory `git pull --rebase` strategy across all automated bots to prevent concurrent push failures.
        - **Ultra-Visible Branding**: Standardized on a minimalist Cyan "N" favicon (`favicon-ultra.png`) and restored the original hero car imagery to the V2 index.
        - **O'Reilly Journey Builder**: Refined the O'Reilly-style technical hierarchy in the V2 portal to ensure a logical knowledge progression from foundations to advanced internals.
        - **Platinum SEO Mitigation**: Implemented a "Smart 404" rescue system and a **Hybrid SEO-First Architecture** that preserves V1 at the root while redirecting human traffic to the V2 Elite Portal.
        *   **May 2026**: **Hybrid SEO-First Architecture Reversion**:
        - **V1 Restoration (Root)**: Restored the V1 Archive to the root (`/`) to protect historical deep-links and SEO authority.
        - **V2 Relocation (/v2/)**: Moved the Elite Portal to a dedicated subdirectory.
        - **Smart Root Redirect**: Implemented an automatic meta-refresh in the root `index.html` to guide human visitors to the V2 experience without breaking search engine indices.
        - **V1 Fallback (/v1/)**: Duplicated the archive to `/v1/` for explicit navigation.
*   **November 2026**: **Trunk-Based Architecture Migration (`master`), Gen-4 AI Selector & Critical Asset Monitor**:
    - **Trunk Consolidation**: Eliminated the long-lived `develop` branch and promotion PR overhead; `master` is now the single canonical trunk for code, workflows, `schedule` crons, V1/V2 sources, and automated pipelines.
    - **Deduplicated Trunk Deploy (`06.1`)**: Scoped push deploys to site-affecting paths and added `workflow_run` precheck deduplication against `04.1. V2 Publisher` and `09. Weekly Intelligence Digest` so `[skip ci]` bot publishes deploy cleanly without deploy storms.
    - **Metadata-Driven Gemini Model Selector (`src/gemini_utils.py`)**: Replaced strict keyword allowlists with lexicographic version-first tuple ranking and description fallback, adopting `gemini-4-hydrogen`, `gemini-4-carbon`, `gemini-4-argon`, and unseen future naming schemes.
    - **Async Critical Asset Monitor (`src/critical_asset_monitor.py`)**: Replaced the inline sequential monitor with concurrent per-host-throttled probing and `inventory_manager` SQL+YAML synchronization.
- **V2 Index Metrics Protocol**: The "Knowledge Architecture and AI Coverage Status" report in the V2 index MUST include a direct comparison between V1 and V2 inventory. This report MUST display: 1. **V1 Base Inventory** (Total resources in the master archive), 2. **V2 Elite Selection** (Count of candidates and the resulting density ratio), 3. **AI Enrichment Coverage**, and 4. **GitHub Metadata Coverage**. This ensures transparency in the knowledge distillation process.
- **Redundancy-Free Branding**: To ensure professional UI density, the V2 Portal header MUST NOT repeat the "Nubenetes" brand. The title MUST follow the pattern: "Nubenetes Elite Portal (V2) | Awesome Kubernetes and Cloud".
- **Decoupled Workflow Architecture**: The Agentic V2 ecosystem MUST utilize a decoupled micro-workflow structure (Health Monitor, Metadata Engine, AI Curator, and Publisher) to optimize compute quotas and minimize Gemini token consumption. Any update to the V2 rendering logic MUST use the `--render-only` flag in the Publisher pipeline to maintain execution speed.

## Git Workflow: Trunk-Based Development (Mandatory)

This repository uses **Trunk-Based Development**. All agents and automated processes MUST follow this branching model:

- **`master`**: Canonical trunk and production branch. Receives all short-lived PR merges and serialized `[skip ci]` bot state commits (`03.1`–`05.1`, `09`). Releases are tagged (`vX.Y.Z`) and published directly from `master`.
- **`feat/*`**, **`fix/*`**, **`bot/*`**: Short-lived branches created from `master` and merged back to `master` via PR.
- **`gh-pages`**: Deployment artifact branch (if present). NEVER modified directly.
- **Protected branches**: `master`, `gh-pages` — NEVER deleted.

### Release Sequence
1. Short-lived branch (`feat/*`, `fix/*`, `bot/*`) → PR to `master` → merge (`--delete-branch`)
2. Pull latest `master` locally
3. Create annotated tag: `git tag -a vX.Y.Z -m "..."`
4. Push tag to `origin`
5. Create GitHub Release with `gh release create`

### Versioning: `v{major}.{minor}.{patch}`
- **Major**: breaking changes or architectural shifts
- **Minor**: new features (modules, digest categories, new pipelines)
- **Patch**: bug fixes, config tweaks, content updates

## URL Policy: Clean URLs (Mandatory)
Both V1 (`mkdocs.yml`) and V2 (`v2-mkdocs.yml`) MUST use `use_directory_urls: true` to produce clean URLs like `/kubernetes/` instead of `/kubernetes.html`. **NEVER** enable the MkDocs `offline` plugin — it forces `.html` suffixes on all URLs, breaking SEO authority and thousands of existing deep-links. This is a hard, non-negotiable rule.

## YouTube Video Hub & Channel Sync (Mandatory)
- **Two-Plane Architecture & Discovery**: All `@nubenetes` YouTube write operations run from the **private** companion repo `git@github.com:nubenetes/youtube-playlist-organizer.git` (`~/github/youtube-playlist-organizer`, bootstrap via `./scripts/bootstrap_laptop.sh`, external OAuth store at `~/.config/nubenetes/youtube/` (`0700`/`0600`) or `youtube-production` GitHub Environment). This public repo runs strictly read-only metadata syncs without YouTube OAuth write tokens.
- **Single Source of Truth (`src/v2_video_portal.py`)**: `04.1. V2 Publisher` regenerates `v2-docs/videos/index.md` via `src/v2_video_portal.py`. Always update `PLAYLIST_DATES`, `known_playlist_ids`, the domain table, and track count inside `src/v2_video_portal.py`, and run `PYTHONPATH=. python3 src/v2_video_portal.py` before pushing.
- **Podcast Playlist Isolation**: `PLBMAtCXWYfZA` (EN Podcasts) and `PLB-3xSV3dAoU` (ES Podcasts) MUST ONLY contain genuine two-host NotebookLM Audio Overviews without slides/visuals (never explainer slide videos or Shorts).
- **YouTube Upload Standards**: Set `containsSyntheticMedia: True` ("Uso de IA"), `privacyStatus: "public"`, `embeddable: True`, `publicStatsViewable: True`, `selfDeclaredMadeForKids: False`, and include HTTP-200 verified official documentation URLs per topic in every video description. Tool-agnostic runbooks live in `nubenetes/youtube-playlist-organizer` (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.github/copilot-instructions.md`, `.cursor/rules/`) and `~/.gemini/config/skills/nubenetes-youtube-publishing/SKILL.md`.
