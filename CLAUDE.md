# CLAUDE.md — Nubenetes Project Instructions for Claude Code

> **Universal Cross-Agent Handbook**: See [`AGENTS.md`](AGENTS.md) for the complete cross-agent operational standard (including the 2-Stage Safe PR Gatekeeper `07.2` -> `07.1`) and [`GEMINI.md`](GEMINI.md) for the 62 curation mandates ingested at runtime by `src/mandate_ingestor.py`.

## Git Workflow: Trunk-Based Development

This repository uses **Trunk-Based Development**. All agents MUST follow this branching model:

### Branches
- **`master`** — Canonical trunk (single source of truth for code, docs, inventory, CI schedules, and GitHub Pages deployment). Every release gets a **tag** and a **GitHub Release** directly from `master`.
- **`feat/*`**, **`fix/*`**, **`bot/*`** — Short-lived feature/automation branches created from `master` and merged back to `master` via Pull Request.
- **`gh-pages`** — Deployment artifact branch (if present). Never touch directly.

### Release Process (mandatory for all releases)
1. Create short-lived branch from `master`: `git checkout -b feat/description master`
2. Implement changes, test locally, commit, and push branch
3. Create PR: `gh pr create --base master --head feat/description`
4. Merge PR to `master`: `gh pr merge N --merge --delete-branch`
5. Tag directly on `master`: `git checkout master && git pull origin master && git tag -a vX.Y.Z -m "description"`
6. Push tag: `git push origin vX.Y.Z`
7. Create GitHub Release: `gh release create vX.Y.Z --title "..." --notes "..."`

### Versioning
- Current: `v2.11.1`
- Format: `v{major}.{minor}.{patch}`
- Major: breaking changes or major platform overhauls
- Minor: new features or architectural shifts (like Trunk migration, digest engine, Gen-4 AI selector)
- Patch: bug fixes, config tweaks

### Protected Branches
`master` and `gh-pages` are NEVER deleted. Branch cleanup runs bi-monthly (`08.1`) for merged and stale short-lived branches.

## Repository Structure

### Key Directories
- `docs/` — V1 source (exhaustive archive, source of truth)
- `v2-docs/` — V2 source (AI-curated elite portal, derived from V1)
- `src/` — Python pipeline source code
- `data/` — Inventory (YAML + SQL), config files, digest JSON
- `scripts/` — Utility scripts (backfill, etc.)
- `.github/workflows/` — CI/CD (15 workflows)

### Key Config Files
- `v2-mkdocs.yml` — V2 MkDocs Material configuration
- `mkdocs.yml` — V1 MkDocs configuration
- `data/inventory.yaml` / `data/inventory.sql` — Unified inventory (18K+ entries)
- `data/curation_sources.yaml` — RSS feeds and X/Twitter accounts
- `data/link_rules.yaml` — Curation policies
- `GEMINI.md` — AI mandates and learning roadmap (read by Gemini agents)

### Pipeline Modules
- `src/v2_optimizer.py` — Main rendering engine (V2VisionEngine class)
- `src/news_digest.py` — 26-category temporal digest with Gemini ranking
- `src/enrichment.py` — CNCF Landscape + GitHub activity + license detection
- `src/dedup.py` — URL/hash/title deduplication engine
- `src/agentic_curator.py` — Ingestion pipeline with AI evaluation
- `src/autonomous_discovery.py` — GitHub trending discovery (14 queries)
- `src/gemini_utils.py` — Gemini API wrapper with key rotation
- `src/inventory_manager.py` — Dual YAML+SQL inventory management
- `src/pr_guardian.py` — 4-Gate Safe PR Gatekeeper & Auto-Merger (`07.1.pr_guardian.yml`)

## Build and Run

### Local testing (no API keys needed)

```bash
pip install -r requirements.txt
mkdocs serve -f v2-mkdocs.yml          # Preview V2 portal
mkdocs serve -f mkdocs.yml             # Preview V1 portal
```

### Pipeline commands

```bash
python3 -m scripts.backfill_discovered_at   # Backfill discovered_at field
python3 -m src.news_digest                   # Generate digest (needs Gemini API key)
python3 -m src.enrichment                    # CNCF + GitHub enrichment (needs GH_TOKEN)
python3 -m src.dedup                         # Dedup scan (dry-run by default)
python3 -m src.v2_optimizer --render-only    # Render V2 portal (no AI calls)
```

## Coding Conventions
- All Python exceptions must use `except Exception as e: log_event(f"[WARN] context: {str(e)[:100]}")` — never bare `except: pass`
- Use `from src.logger import log_event` for logging
- Use `from src.config import MADRID_TZ` for timezone-aware timestamps
- Inventory fields: `discovered_at` (ISO), `last_ai_eval` (ISO), `company`, `geo_region` must be preserved during merges
- The `update_inventory_entry()` function preserves `discovered_at` — never overwrite it with new data

## URL Policy: Clean URLs, No .html Suffix
Both V1 and V2 MUST use `use_directory_urls: true` in their mkdocs.yml. This produces clean URLs like `/kubernetes/` instead of `/kubernetes.html`. **NEVER** enable the `offline` plugin — it forces `.html` suffixes on all URLs, breaking SEO and existing deep-links. This is a hard rule.

## Visual Blueprints, Whole-Portal Sync and Option-A V1 Enrichment (Mandate 62)
- Ship original, XML-validated dark-slate SVGs in `docs/images/` (zero third-party watermarks/handles, placeholder-only credentials, HTTP-200 official URLs).
- Add deep-dive blueprints in `src/cloud_landing_zone_blueprints.py` (with trade-off tables plus minimal placeholder-only YAML/CLI/JSON manifests and pitfall takeaways where applicable) and uniform `3`-bullet folded cards across balanced domain tracks in `src/v2_optimizer.py` (keeping `## Foundations, Kubernetes and Multi-Cloud Security` exact for tests).
- Keep **all portal sync surfaces** aligned on every blueprint/track change: Hero badge (`N Blueprints`), `## Visual Architecture Blueprints: Start Here and Track Guide` (total/open/folded/gallery/Navigation-Tip counts, numbered `1–7` track counts & summaries, Role-Based Learning Paths, and the folded Quick Decision Matrix — without duplicating the right-hand `On this page` TOC), the bottom Reference strip (`N Architecture Blueprints`), `/blueprints/` (`v2-docs/blueprints.md`), `v2-docs/api/blueprints.json`, `v2-docs/api/index.json` (`v2_architecture_blueprints`), `v2-docs/llms.txt`, and `v2-docs/llms-full.txt`.
- Enrich V1 `docs/*.md` solely with `>` callouts and `<center markdown="1">` SVG embeds (no new `##` headings or external bullets) to prevent `data/inventory.sql` / category drift, then run `--render-only`, discard `data/inventory.yaml` + `v2-docs/tags.md` noise, and verify `markdownlint-cli2` + `unittest` (including `tests/test_blueprints_portal_sync.py`).

## YouTube Video Hub & Playlist Synchronization (`src/v2_video_portal.py`)
- **Two-Plane Split & Discovery**: YouTube write automation (publishing, `containsSyntheticMedia=True`, playlists) lives in the **private** companion repo `git@github.com:nubenetes/youtube-playlist-organizer.git` (`~/github/youtube-playlist-organizer`; bootstrap `./scripts/bootstrap_laptop.sh`, external OAuth store `~/.config/nubenetes/youtube/` or `youtube-production` GitHub Environment). This public repo stays 100% read-only against public `@nubenetes` metadata.
- [`src/v2_video_portal.py`](src/v2_video_portal.py) is the single source of truth for `v2-docs/videos/index.md` (regenerated by `04.1. V2 Publisher`). Always update `PLAYLIST_DATES`, `known_playlist_ids`, the domain table, and the track count in `src/v2_video_portal.py`, then run `PYTHONPATH=. python3 src/v2_video_portal.py`.
- Keep `@nubenetes` Podcast playlists (`PLBMAtCXWYfZA` / `PLB-3xSV3dAoU`) strictly for two-host NotebookLM Audio Overviews (no slide-explainer videos or Shorts), set `containsSyntheticMedia=True` ("Uso de IA") on all uploads, and include HTTP-200 verified official per-topic references in descriptions.

## RSS/Twitter Sources
RSS feeds are limited to those that actually work (many block bots). Don't add new RSS feeds without testing. Current working feeds are defined in `data/curation_sources.yaml`.
