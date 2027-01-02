# Nubenetes V2 AI Architect Advisor — Cloudflare Worker Proxy (`<= €3.00/month` Hard Guard)

This optional Edge RAG proxy powers **Layer 2 (Option A)** of the Nubenetes V2 AI Architect Advisor while enforcing an unbreakable **`<= €3.00/month`** FinOps safeguard inside a single global SQLite-backed Cloudflare Durable Object (`FinOpsBudgetLedger`).

Even without deploying this Worker, Nubenetes V2 works at **€0.00/month** via **Layer 1 (Option C)** in `docs/static/v2_advisor.js` (instant client-side hybrid retrieval, Architect Guardrail filters, multilingual detection, consultative synthesis, optional BYOK / on-device Chrome Prompt API, and 1-click prompt handoff to ChatGPT/Claude/Perplexity).

## FinOps Safeguard Architecture (`<= €3.00/month`)

1. **Single Global Atomic Durable Object (`FinOpsBudgetLedger`)**: Replaces eventually consistent KV with serialized SQLite-backed transactions across all Cloudflare PoPs.
2. **Integer Micro-Euros (`1 EUR = 1,000,000 micro-EUR`)**: Eliminates floating-point drift. `ABSOLUTE_MAX_MONTHLY_MICROS = 3_000_000` (`€3.00`) is hard-clamped in code (`src/finops_guard.mjs`) — even setting `MAX_MONTHLY_EUR = "50.00"` cannot exceed `€3.00/month`. Invalid/negative values fail closed to `0`.
3. **Two-Phase Pre-Call Worst-Case Reservation**: Atomically reserves worst-case cost *before* calling Gemini, using conservative rates (`€0.15 / 1M` input, `€0.60 / 1M` output) and a `512`-token thinking buffer.
4. **Fail-Closed Settlement**: Crashed or expired in-flight reservations (`> 90s`) and responses missing `usageMetadata` commit **100% of `worstCaseMicros`**.
5. **Defense-in-Depth Controls**:
   - Daily smooth-pacing sub-cap (`MAX_DAILY_EUR = "0.15"` / day, bounded by remaining monthly budget).
   - **Dynamic Lite/Flash Model Discovery**: Queries `GET /v1beta/models` at runtime (ranking Lite models first, retrying HTTP `400` without `thinkingConfig`, zero Google Search Grounding tools) and strictly rejects all Pro/Frontier models via `MODEL_FORBIDDEN` in `src/finops_guard.mjs`.
   - **Max `10` Concurrent Requests & Rate Limits**: Max `10` concurrent in-flight requests and per-IP sliding rate limits (`6/min`, `35/day` on salted hashed IPs).
   - **24h Edge Cache (`caches.default`)**: Returns `€0.00` on repeated single-turn queries.
   - **Case B Free-First Cascade**: Uses an isolated unbilled Google AI Studio project (`GEMINI_FREE_API_KEY` → **`€0.00/month` real spend**) tried first, optionally cascading to `GEMINI_API_KEY` under the atomic `<= €3.00/month` (`€0.15/day`) Durable Object ledger.
   - **External Provider Hard Cap (Recommended)**: Also configure a dedicated Google Cloud / AI Studio project monthly budget / spend cap of `€3.00` (or `$3.00`) strictly for the Advisor's `GEMINI_API_KEY`.

## Quick Start (1-Command Guided Deploy — Case B)

```bash
./workers/advisor-proxy/deploy_case_b.sh
```

The script checks Cloudflare login (free account, no credit card, `nubenetes.com` DNS untouched), lets you choose Free-First (`GEMINI_FREE_API_KEY`, **€0.00/mo**), Paid (`GEMINI_API_KEY`, hard-guarded **`<= €3.00/mo`**), or both (automatic Free-First -> Paid cascade), deploys the Worker + SQLite Durable Object, verifies `/api/advisor/status` reports `"max_monthly_eur": 3`, and automatically updates `extra.advisor.endpoint` in `v2-mkdocs.yml`.

**Public-Repo Security & Privacy Guarantees**: `deploy_case_b.sh` is intentionally safe to version in a public repository — zero secrets, zero `account_id`, and zero Gmail/email identities are stored in Git or echoed to terminal output (`umask 077` temp files with cleanup traps, automatic `[REDACTED_EMAIL]` / `[REDACTED_ACCOUNT_ID]` terminal scrubbing on `wrangler whoami`, encrypted Cloudflare Secrets via stdin, and `.gitignore` rules blocking `.wrangler/` and `.dev.vars*`).

## Manual Deployment (Cloudflare Workers Free Plan)

```bash
cd workers/advisor-proxy

# 1. Authenticate with Cloudflare
npx wrangler login

# 2. Configure secrets (never commit keys!)
npx wrangler secret put GEMINI_API_KEY
# Optional unbilled free-tier key tried first:
npx wrangler secret put GEMINI_FREE_API_KEY
# Optional IP hashing salt & Turnstile secret:
npx wrangler secret put IP_HASH_SALT
npx wrangler secret put TURNSTILE_SECRET_KEY

# 3. Deploy Worker + SQLite Durable Object
npx wrangler deploy
```

Then set the deployed Worker URL (`https://<your-worker>.workers.dev/api/advisor/chat`) in `v2-mkdocs.yml`:

```yaml
extra:
  advisor:
    endpoint: "https://<your-worker>.workers.dev/api/advisor/chat"
    max_monthly_eur: "3.00"
```

## Endpoints

- `GET /api/advisor/status`: Public FinOps guard telemetry (`max_monthly_eur`, `spent_month_eur`, `remaining_month_eur`, `circuit_open`).
- `POST /api/advisor/chat`: Grounded SSE streaming endpoint (auto-discovered Gemini Lite/Flash tier; Pro/Frontier blocked).
- `POST /mcp` (alias: `POST /api/advisor/mcp`): Backward-compatible alias for the dedicated zero-secret MCP Worker (`workers/mcp/`, primary URL `https://mcp.nubenetes.com/mcp`, `workers.dev` fallback `https://mcp.nubenetes.workers.dev/mcp`). Exposes the same read-only **Streamable HTTP MCP server** (`2025-06-18` / `2025-03-26` / `2024-11-05`) at **€0.00** LLM spend and zero Durable Object calls:
  - **5 Tools** (all `readOnlyHint: true`): `search_resources` (Query DSL, `last_years`, `min_year`/`max_year`, `year_mode`, licenses, CNCF, stars), `search_blueprints`, `get_category_hub`, `audit_stack_governance`, `list_categories` (plus backward-compatible aliases `search_nubenetes_v2`, `list_nubenetes_blueprints`).
  - **3 Resources**: `nubenetes://portal/overview`, `nubenetes://portal/blueprints`, `nubenetes://portal/llms.txt`.
  - **2 Prompts**: `recommend-cloud-native-stack`, `audit-bill-of-materials`.
- `GET /.well-known/mcp.json`: Public MCP discovery manifest JSON.
