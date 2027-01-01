# AGENTS.md — Universal Agent Instructions for Nubenetes

This file is the canonical, vendor-neutral operational guide for **all AI coding agents** working in `nubenetes/awesome-kubernetes` (Antigravity, Gemini CLI, Claude Code, GitHub Copilot, OpenAI Codex, Cursor, Windsurf).

## How Instruction Files Coexist in This Repository

- **`AGENTS.md` (this file)**: Concise operational rules, Trunk-Based Git workflow, Safe PR Gatekeeper governance, coding conventions, Visual Architecture Blueprints protocol, and verification commands for all agents.
- **[`GEMINI.md`](GEMINI.md)**: Exhaustive 62-mandate curation constitution. **Do not remove or reformat its `## 🧠 Core Mandates` numbered list** — [`src/mandate_ingestor.py`](src/mandate_ingestor.py) parses `GEMINI.md` programmatically at runtime (`Doc-as-Behavior Mandate Bridge`). Historical learning diary and phase notes live in [`ARCHITECTURE_HISTORY.md`](ARCHITECTURE_HISTORY.md).
- **[`CLAUDE.md`](CLAUDE.md)** & **[`.github/copilot-instructions.md`](.github/copilot-instructions.md)**: Lightweight pointers referencing `AGENTS.md` and `GEMINI.md` to avoid rule drift.
- **Global Skills (`~/.gemini/config/skills/`)**: Authoritative step-by-step runbooks for [`nubenetes-architecture-blueprints`](https://github.com/nubenetes/agent-skills), `nubenetes-youtube-publishing`, and `nubenetes-repo-standards`.

---

## 1. Dual-Edition Architecture & Source of Truth

- **`docs/` (V1 Exhaustive Archive — Source of Truth)**: 185+ human- and AI-curated category pages (`>20,800` links). Preserve existing titles, manual descriptions, deep links, and `🌟` badges (Mandates 1, 8, 10).
- **`v2-docs/` (V2 Agentic Elite Portal — Derived View)**: Rendered deterministically from `docs/` + `data/inventory.yaml` via `python3 -m src.v2_optimizer --render-only` (`04.1. V2 Publisher`). External contributors never edit `v2-docs/` directly.
- **`data/inventory.sql` & `data/inventory.yaml`**: Coexisting SQLite dump + YAML mirror managed through [`src/inventory_manager.py`](src/inventory_manager.py). Never discard database updates during curation runs.

---

## 2. Git Workflow: Trunk-Based Development

- **`master`**: Single canonical trunk for code, `docs/`, `v2-docs/`, inventory databases, scheduled crons, and GitHub Pages deployments.
- **`feat/*`, `fix/*`, `bot/*`**: Short-lived branches created from `master` and merged back into `master` via Pull Request (`gh pr create --base master`).
- **Protected branches**: `master` and `gh-pages` MUST NEVER be force-pushed or deleted.
- **Releases**: Cut annotated SemVer tags (`git tag -a vX.Y.Z`) and GitHub Releases directly from `master` after PR merge, updating [`CHANGELOG.md`](CHANGELOG.md).

---

## 3. Safe PR Gatekeeper & Auto-Merge Governance (`07.2` -> `07.1`)

Every Pull Request targeting `master` is governed by a **2-Stage Fork-Safe Pipeline** designed for zero "Pwn Request" exposure and €0.00 AI token operation:

1. **Stage 1 — Untrusted PR Sandbox ([`.github/workflows/07.2.markdown_linter.yml`](.github/workflows/07.2.markdown_linter.yml))**:
   - Runs on `pull_request` (`opened`, `synchronize`, `reopened`, `ready_for_review`) with `permissions: contents: read` and **0 secrets**.
   - Validates Markdown syntax via `markdownlint-cli2` without executing Python code from untrusted forks.
2. **Stage 2 — Trusted Gatekeeper & Auto-Merger ([`.github/workflows/07.1.pr_guardian.yml`](.github/workflows/07.1.pr_guardian.yml) + [`src/pr_guardian.py`](src/pr_guardian.py))**:
   - Triggered via `workflow_run` after `07.2. Markdown Linter` completes, 2-hourly `schedule` (`23 */2 * * *`, with fast-exit check so idle sweeps consume `0` setup/AI tokens), or manually via `workflow_dispatch` with a PR number or `all_open`. On `schedule`/`workflow_dispatch` sweeps, Stage 2 queries the `lint` check run on `pr.head.sha` so a failed or in-progress Stage 1 run is never bypassed (while allowing brand-new external fork PRs with no completed run — or a Stage 1 run stuck `queued` for `>= 25` minutes — through Gates 1–4). During `workflow_run` evaluations, Stage 2 also piggybacks open unheld external PRs (evaluating each against its own Stage 1 check run).
   - **Security Invariant**: Checks out **ONLY `ref: master`** and reads PR file lists, patches, and blobs as untrusted data via the GitHub API.
   - **Author Authority Tiers**:
     - **Maintainer (`inafev`)**: Full structural authority across V1, V2, `src/`, `data/`, `.github/`, `README.md`, and MkDocs configs. Auto-approved and merged (`€0.00` / 0 AI tokens) once Stage 1 lint, 15-section `README.md` validation, and Clean URL config checks pass.
     - **Trusted Automation (`dependabot[bot]` & same-repo `bot/*` branches)**: Auto-approved and merged (`€0.00` / 0 AI tokens) for minor/patch dependency updates and passing `SafetyGuard` curation runs; major SemVer jumps or code/workflow edits are held open for maintainer review (automated PR comments never expose or invite tagging `@inafev`).
     - **External Contributors (`author != 'inafev'`) — 4-Gate Funnel**:
       1. **Gate 0.5 & Gate 1 — Anti-Abuse Quotas & Deterministic Structural Lock (0 tokens)**:
          - **Contributor Velocity & Domain Editorial Balance (Auto-Decline)**: Max **1 merged external PR / 7 days**, **2 merged external PRs / 30 days**, **3 opened PRs / 24h**, and repeat-decline cooldown after **2** `auto-declined-policy` PRs / **60 days** per external author; max **1 link per non-official/personal domain (including path-scoped `medium.com/@author`, `dev.to/author`, `substack.com/@author`, `hashnode.com/@author`, and self-owned `github.com/<author>/*` repos) per PR** and **3 curated links across `docs/`** (third-party OSS forges and official Cloud Native/cloud vendor docs are exempt). Exceeding these thresholds (including post-redirect destination URLs in Gate 2.5) automatically closes the PR with label `auto-declined-policy` and a clear explanation (0 AI tokens).
          - **Structural & Prominence Lock (Hold for Review)**: Only `modified` files in existing `docs/<category>.md` pages (excluding `docs/index.md` and `docs/about.md`, max **2 files / 3 new links**, with intra-PR and cross-category global duplicate URL detection). Any touch to `v2-docs/**`, `mkdocs.yml`, `v2-mkdocs.yml`, `src/**`, `data/**`, `.github/**`, `README.md`, file additions/deletions/renames, `#`–`######` headings, TOC entries, raw HTML, prominence markup (`🌟`, `==highlight==`, `**bold**` link wrappers), top-posting above existing entries, or removal/modification of existing curated lines causes the bot to **leave the PR open**, apply `needs-maintainer-review`, and post a clear neutral explanation for maintainer review.
       2. **Gate 2 — Live URL & MVQ Verification (0 tokens)**: Multi-profile HTTP probe requiring `200 OK`, blocking soft-404s, parked domains, URL shorteners, tracking params (`utm_*`), and generic-homepage redirects (Mandate 35), plus GitHub REST API checks (`archived == false`, last push `<= 4` years per Mandate 3, permissive FOSS license per Mandate 37, and fast-track adoption threshold `>= 15` stars & `>= 30` days age). Post-redirect destination URLs (`final_url`) are re-checked against Gate 1.5 domain and self-owned GitHub namespace caps (Gate 2.5).
       3. **Gate 3 — Semantic Category & Section Fit (€0.00 Free Tier -> Flash-Lite)**: Compares the submitted entry against live-scraped `<title>`, `<meta description>`, and GitHub `topics` + 3 sibling links in the exact target `## / ###` section. GitHub Models (`models.github.ai`) is disabled by default following its July 30, 2026 retirement, so Gate 3 cascades directly via **`GEMINI_FREE_PR_KEY` (€0.00)** across evergreen `-latest` and self-healing Lite/Fast aliases (with opt-in Tier-1 paid fallback disabled by default), requiring `confidence >= 0.85` (fail-closed on outage).
       4. **Gate 4 — Auto-Approve, Merge & Active V2/Pages Dispatch**: Approves, merges to `master` (or queues external fork PRs verified during `workflow_run` without an `AUTOMERGE_PAT` under label `automerge-verified`, completed in `0` AI tokens by the 2-hourly `07.1` scheduled sweep running with `GITHUB_TOKEN`), and — **strictly when `merged_any == true` and site/inventory paths changed** — actively dispatches [`04.1. V2 Publisher`](.github/workflows/04.1.agentic_v2_publish.yml) (`--render-only`, 0 AI tokens) or [`06.deploy_final.yml`](.github/workflows/06.deploy_final.yml) via `gh workflow run` (declined, held, or non-site PRs trigger `0` downstream workflows).
   - **No-Bypass Governance Rule (Mandate 63 — `NUB-SEC-01`..`NUB-SEC-07`)**: Every policy decline/hold posted by `07.1` carries `<!-- NUBENETES_POLICY_BLOCK: NUB-SEC-0X | ACTION: ... -->` plus a `[!CAUTION]` banner stating the exact rule ID (`NUB-SEC-01` velocity quota, `NUB-SEC-02` domain/self-owned repo cap, `NUB-SEC-03` SEO Awesome-list fork-farm promoting non-OSS commercial web links, `NUB-SEC-04` new account `< 30` days, `NUB-SEC-05` global 24h breaker `>= 8`, `NUB-SEC-06` indirect prompt-injection, `NUB-SEC-07` SSRF/cloaking/hijacked/spam/parked URL, `NUB-SEC-08` self-declared commercial/paid/membership-gated product). **Neither the maintainer nor any AI agent may manually merge, reopen, or bypass a PR carrying `<!-- NUBENETES_POLICY_BLOCK: ... -->` or `auto-declined-policy` without explicitly reviewing the cited `NUB-SEC` rule ID and confirming the target is not SEO backlink-farming, a commercial lead-magnet, or a paid/freemium course.**

---

## 4. Non-Negotiable Engineering Guardrails

- **Clean URLs Policy**: Both [`mkdocs.yml`](mkdocs.yml) and [`v2-mkdocs.yml`](v2-mkdocs.yml) MUST keep `use_directory_urls: true`. **NEVER** enable the MkDocs `offline` plugin (forces `.html` suffixes and breaks SEO/deep links).
- **Zero-Token V2 Publisher**: [`04.1.agentic_v2_publish.yml`](.github/workflows/04.1.agentic_v2_publish.yml) MUST NOT reference `GEMINI_API_KEY` or `src.news_digest`.
- **README 15-Section Integrity**: Whenever modifying [`README.md`](README.md), preserve all 15 numbered `## N.` sections, synchronize the Table of Contents, avoid emojis and `&` (use `and`) in headings/TOC, use Euros (`€`) as primary currency in Section 7, and run `python3 src/safety_readme.py`.
- **Markdown & Mermaid Standards**: Every fenced code block must declare a language; link brackets must have no inner padding (`[Title](URL)`); Mermaid diagrams must quote node labels (`A["Label"]`) and wrap lines with `<br/>` (`<= 30` chars per line).
- **Python Error Handling**: Never use bare `except: pass`. Log exceptions via `from src.logger import log_event` (`except Exception as e: log_event(f"[WARN] context: {str(e)[:100]}")`) and use `MADRID_TZ` from `src.config` for timestamps.

---

## 5. Visual Architecture Blueprints and Option-A V1 Enrichment Protocol

1. **Vector SVG Diagrams (`docs/images/`) and Zero-Letterboxing Layout**: Create original dark-slate vector SVGs (`xmlns="http://www.w3.org/2000/svg"`, matching numeric `viewBox="0 0 1600 1120" width="1600" height="1120"`, valid XML verified via `xml.etree.ElementTree.parse`, zero third-party handles/watermarks, and placeholder-only credentials in any YAML/JSON snippets). Drawn content MUST maintain tight vertical bounds inside the `viewBox` (`top_pad <= 65px`, `bottom_pad <= 80px`, zero empty top/bottom canvas). In [`docs/static/v2_elite.css`](docs/static/v2_elite.css), `.devops-stack-image` and `.devops-stack-image--agentic-9l` MUST keep `aspect-ratio: auto;` (never force portrait `1164 / 1216` or mismatched `1600 / 1020` ratios onto generic shared classes). During `--render-only`, `inject_svg_intrinsic_dimensions()` and `collapse_excess_blank_lines()` in [`src/blueprints_gallery.py`](src/blueprints_gallery.py) automatically inject `viewBox`-matched `width="W" height="H"` attributes onto diagram SVG embeds (`>= 400px`) and collapse `3+` consecutive newlines outside fenced code blocks.
2. **Official HTTP-200 Verification and Zero Social-Post Provenance**: Whenever a blueprint is derived from an article, post, or thread, inspect both the body and comments to decode/expand every cited official vendor, CNCF, or project documentation/repository URL (resolving link shorteners to canonical English `en-us` URLs), verify `HTTP 200 OK`, and include those official references prominently in the blueprint's References section and card actions. Every newly cited reference link inside blueprints must be verified to return `HTTP 200 OK` against official vendor/project documentation. Never include LinkedIn post URLs (`linkedin.com/posts`, `linkedin.com/feed`, `lnkd.in`, `licdn.com`), social hashtags, or source-post author hints anywhere — including Markdown, SVGs, commit messages, public GitHub PR descriptions, or unit-test string literals (rely on the generic catalog-wide regex check in `tests/test_blueprints_portal_sync.py`).
3. **Dual V2 Registry, Curated Homepage Showcase & Whole-Portal Sync**: Register full category deep dives in [`src/cloud_landing_zone_blueprints.py`](src/cloud_landing_zone_blueprints.py) (with comparison/decision tables plus minimal placeholder-only YAML/CLI manifests and pitfall takeaways where hands-on config applies) and uniform `3`-bullet folded `.devops-stack-showcase` cards in [`src/v2_optimizer.py`](src/v2_optimizer.py) across balanced domain tracks (`8` tracks currently; preserve exact test-asserted track headings like `## Foundations, Kubernetes and Multi-Cloud Security`). `src/v2_optimizer.py` holds the master 8-track registry powering 100% of `/blueprints/` and Category Hubs, while `v2-docs/index.md` renders only the curated Homepage Showcase (`is_flagship_open` + `HOMEPAGE_FEATURED_FOLDED_ANCHORS` in [`src/blueprints_gallery.py`](src/blueprints_gallery.py)) with per-track `/blueprints/?track=N` bridge links. **Never add applied, lab, or stack-specific blueprints to `HOMEPAGE_FEATURED_FOLDED_ANCHORS`** unless intentionally promoting a foundational cross-domain anchor (homepage showcase stays bounded to `18–30` cards). Whenever adding, moving, or reorganizing blueprints/tracks, update **`## Visual Architecture Blueprints: Start Here and Track Guide`** in [`src/v2_optimizer.py`](src/v2_optimizer.py) (off-homepage `#anchor` links auto-rewrite to their V2 Category Hub deep dives). All numeric counters (`{{BP_TOTAL}}`, `{{BP_HOMEPAGE_TOTAL}}`, `{{BP_OPEN}}`, `{{BP_FOLDED}}`, `{{BP_TRACK_1}}`–`{{BP_TRACK_8}}`), the Hero badge, bottom Reference strip, [`v2-docs/blueprints.md`](v2-docs/blueprints.md), `v2-docs/api/blueprints.json`, `v2-docs/api/index.json` (`v2_architecture_blueprints`), [`v2-docs/llms.txt`](v2-docs/llms.txt), and `v2-docs/llms-full.txt` auto-compute and regenerate deterministically on `--render-only`. Follow global skill `~/.gemini/config/skills/nubenetes-architecture-blueprints/SKILL.md`.
4. **Option-A Non-Destructive V1 Enrichment**: Enrich V1 `docs/*.md` pages exclusively with non-destructive `>` callout blockquotes and `<center markdown="1">` SVG embeds (exactly one blank line before and after inner image links, no new `##` headings, and no new external `- [Title](URL)` bullets) so `data/inventory.sql` and `v2-docs/api/index.json` (`v2_categories` / link inventory) remain drift-free (Mandate 30 + Mandate 62).
5. **Deterministic Sync & Verification Gate**: After regenerating via `PYTHONPATH=. python3 -m src.v2_optimizer --render-only`, discard unrelated `data/inventory.yaml` / `v2-docs/tags.md` noise, verify XML SVG integrity, run `markdownlint-cli2` + `python3 src/safety_readme.py`, and run `python3 -m unittest discover -s tests -v` (`tests/test_blueprints_portal_sync.py` and `tests/test_pipeline_invariants.py` enforce count, track-sum, anchor, SVG, `/blueprints/`, JSON API, and `llms.txt` parity plus tight SVG vertical bounds, `aspect-ratio: auto;` CSS invariants, `1:1` `viewBox` `width`/`height` embed attributes, and zero excess blank-line runs across V2 pages).

---

## 6. YouTube Video Hub & Playlist Sync (`nubenetes.com/videos/`)

- **Two-Plane Architecture & New-Laptop Discovery**:
  - **Channel Write Plane (Private Repo)**: `git@github.com:nubenetes/youtube-playlist-organizer.git` (local clone `~/github/youtube-playlist-organizer`). Holds `publish_series.py`, `config.yaml`, and tool-agnostic rules (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.github/copilot-instructions.md`, `.cursor/rules/nubenetes-youtube.mdc`). Bootstrap on any new laptop via `./scripts/bootstrap_laptop.sh`; OAuth credentials live strictly outside Git at `~/.config/nubenetes/youtube/` (`0700`/`0600`) locally or in the `youtube-production` GitHub Environment (`YOUTUBE_TOKEN_JSON` / `YOUTUBE_CLIENT_SECRET_JSON`).
  - **Portal Read Plane (This Public Repo)**: [`src/v2_video_portal.py`](src/v2_video_portal.py) and [`03.3. V2 Video Hub Builder`](.github/workflows/03.3.agentic_v2_videos.yml) are 100% read-only against public `@nubenetes` metadata and MUST NEVER store or receive YouTube OAuth write tokens.
- **Single Source of Truth (`src/v2_video_portal.py`)**: [`v2-docs/videos/index.md`](v2-docs/videos/index.md) and its sub-pages are regenerated automatically from [`src/v2_video_portal.py`](src/v2_video_portal.py) on every `04.1. V2 Publisher` run (`Execute Video Portal Generator`). **NEVER** edit `v2-docs/videos/index.md` manually without updating [`src/v2_video_portal.py`](src/v2_video_portal.py) (`PLAYLIST_DATES`, `known_playlist_ids`, the domain table, and the `Curated Architectural Tracks` count).
- **Regenerate After Edits**: Run `PYTHONPATH=. python3 src/v2_video_portal.py` locally before committing both `src/v2_video_portal.py` and `v2-docs/videos/index.md`.
- **Announcement Banner ([`docs/overrides/main.html`](docs/overrides/main.html))**: Keep the `{% block announce %}` banner concise and single-line linking flagship sections including `/videos/` (no specific newly added playlist names).
- **Strict NotebookLM Podcast Isolation**: In `@nubenetes` YouTube playlists, `PLBMAtCXWYfZA` (English Podcasts) and `PLB-3xSV3dAoU` (Spanish Podcasts) MUST contain strictly two-host NotebookLM Audio Overviews without slides/images — never explainer slide videos or Shorts. All `@nubenetes` uploads must set `containsSyntheticMedia=True` ("Uso de IA") and cite HTTP-200 verified official documentation per topic.
- **Repository Video References**: Individual Nubenetes GitHub repositories (e.g., `finops-agentic-ai-architectures`) must list only `@nubenetes` videos and playlists generated directly from that repository (linking `https://nubenetes.com/videos/` for broader channel tracks).

---

## 7. Verification & Local Commands

```bash
# Run pipeline, model-selector, and PR Gatekeeper unit tests
python3 -m unittest discover -s tests -v

# Validate README 15-section and TOC integrity
python3 src/safety_readme.py

# Refresh MandateIngestor prompt cache after editing GEMINI.md
python3 -m src.mandate_ingestor

# Deterministic V2 portal render (0 AI tokens)
python3 -m src.v2_optimizer --render-only

# Preview portals locally
mkdocs serve -f v2-mkdocs.yml
mkdocs serve -f mkdocs.yml
```
