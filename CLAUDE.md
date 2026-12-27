# CLAUDE.md — Nubenetes Claude Code Pointer

This file is a lightweight pointer to keep cross-agent rules DRY and drift-free:

- **Canonical Operational Rules**: Read [`AGENTS.md`](AGENTS.md) for Trunk-Based Development (`master` + short-lived `feat/*`/`fix/*` branches via squash PRs), the 2-Stage Safe PR Gatekeeper (`07.2` -> `07.1`), Clean URLs (`use_directory_urls: true`, never enable `offline`), coding conventions (`from src.logger import log_event`, `MADRID_TZ`), README integrity, and YouTube portal governance (`src/v2_video_portal.py`).
- **62 Core Mandates**: Read [`GEMINI.md`](GEMINI.md) (`## 🧠 Core Mandates`) — parsed programmatically at runtime by [`src/mandate_ingestor.py`](src/mandate_ingestor.py). Historical phase notes live in [`ARCHITECTURE_HISTORY.md`](ARCHITECTURE_HISTORY.md).
- **Specialized Skills (`~/.gemini/config/skills/`)**:
  - `nubenetes-architecture-blueprints` — End-to-end blueprint runbook (tight `1600x1120` dark-slate SVGs with `viewBox`-matched `width`/`height`, `top_pad <= 65px` / `bottom_pad <= 80px`, `aspect-ratio: auto;` on `.devops-stack-image`, curated homepage showcase via `HOMEPAGE_FEATURED_FOLDED_ANCHORS`, V2 deep dives, Start Here & Quick Decision Matrix sync, Option-A V1 embeds, `--render-only`, `tests/test_blueprints_portal_sync.py`).
  - `nubenetes-youtube-publishing` — `@nubenetes` channel write plane (`~/github/youtube-playlist-organizer`) & portal video hub sync.
  - `nubenetes-repo-standards` — Repository hygiene, zero-credential enforcement, and GitHub Actions hardening.

## Quick Verification Commands

```bash
PYTHONPATH=. .venv/bin/python -m src.v2_optimizer --render-only
.venv/bin/python -m src.mandate_ingestor
.venv/bin/python src/safety_readme.py
npx -y markdownlint-cli2 <changed-markdown-files>
GH_TOKEN="$(gh auth token)" .venv/bin/python -m unittest discover -s tests -v
```
