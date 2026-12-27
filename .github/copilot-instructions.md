# GitHub Copilot Instructions — `nubenetes/awesome-kubernetes`

Follow [`AGENTS.md`](../AGENTS.md) as the canonical engineering guide and [`GEMINI.md`](../GEMINI.md) for the 62 Core Mandates (with historical notes in [`ARCHITECTURE_HISTORY.md`](../ARCHITECTURE_HISTORY.md)).

## Key Invariants

- **Trunk-Based Git Workflow**: Branch from `master` (`feat/*`, `fix/*`, `bot/*`) and open a Pull Request targeting `master`. Never force-push or delete `master` or `gh-pages`.
- **Clean URLs**: Keep `use_directory_urls: true` in [`mkdocs.yml`](../mkdocs.yml) and [`v2-mkdocs.yml`](../v2-mkdocs.yml); never enable the MkDocs `offline` plugin.
- **V1 vs. V2 Boundary**: Never edit `v2-docs/` manually without updating [`src/v2_optimizer.py`](../src/v2_optimizer.py), [`src/cloud_landing_zone_blueprints.py`](../src/cloud_landing_zone_blueprints.py), or [`src/v2_video_portal.py`](../src/v2_video_portal.py), then run `PYTHONPATH=. python3 -m src.v2_optimizer --render-only`. Enrich V1 `docs/*.md` non-destructively (Option A: `>` callouts + `<center markdown="1">` SVG embeds) so `data/inventory.sql` remains drift-free.
- **Blueprint SVG & Showcase Guardrails**: Author tight dark-slate SVGs (`viewBox="0 0 1600 1120" width="1600" height="1120"`, `top_pad <= 65px`, `bottom_pad <= 80px`), keep `aspect-ratio: auto;` on `.devops-stack-image` / `.devops-stack-image--agentic-9l` in [`docs/static/v2_elite.css`](../docs/static/v2_elite.css), avoid multiple consecutive blank lines around `<center markdown="1">` blocks, and keep applied/stack-specific blueprints out of `HOMEPAGE_FEATURED_FOLDED_ANCHORS` in [`src/blueprints_gallery.py`](../src/blueprints_gallery.py).
- **Python & Markdown Hygiene**: Log exceptions via `from src.logger import log_event` (never `except: pass`); use `MADRID_TZ`; declare languages on fenced code blocks; avoid emojis and `&` in Markdown headings/TOCs; verify all new official docs return HTTP `200 OK`.
- **Verification**: Pass `markdownlint-cli2`, `python3 src/safety_readme.py`, and `python3 -m unittest discover -s tests -v` (including `tests/test_blueprints_portal_sync.py`).
