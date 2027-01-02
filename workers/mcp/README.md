# Nubenetes V2 — Dedicated Public Streamable HTTP MCP Worker (`€0.00`)

Standalone, zero-secret, zero-Durable-Object Cloudflare Worker serving the read-only Nubenetes V2 **Streamable HTTP MCP server** at:

- **Primary MCP Endpoint:** `https://mcp.nubenetes.com/mcp` (also responds on `/`, health check at `/healthz`, and `workers.dev` fallback at `https://mcp.nubenetes.workers.dev/mcp`)
- **Discovery Manifest:** `https://mcp.nubenetes.com/.well-known/mcp.json` (mirrored on `https://nubenetes.com/.well-known/mcp.json`)

## Isolation and Security Guarantees

1. **Zero Secrets:** No API keys or environment secrets exist in this Worker.
2. **Zero Durable Objects:** Completely decoupled from `nubenetes-v2-advisor-proxy` and its `FinOpsBudgetLedger` (`<= €3.00/month`).
3. **Dedicated Runtime:** Separate `128 MB` V8 isolate and independent Cloudflare Workers metrics/logs.
4. **Isolated Custom Domain:** `nubenetes.com` and `www.nubenetes.com` stay in `DNS only` mode straight to GitHub Pages, while `mcp.nubenetes.com` binds exclusively to this isolated Worker via Cloudflare Custom Domains.
5. **Anti-DoS Hardening (shared engine `workers/advisor-proxy/src/mcp_server.mjs`):**
   - `Content-Type: application/json` required on `POST` (`HTTP 415`).
   - Max `32 KB` request payload (`HTTP 413`).
   - Max `10` JSON-RPC messages per batch (`HTTP 400 / -32600`).
   - Max `25` tools per `audit_stack_governance` call (`-32602`), `400`-char query limit, `16` DSL tokens.
   - In-memory per-IP rate limiting (`120 req/min/IP` -> `HTTP 429` + `Retry-After: 60`).
   - Strict response headers (`CSP: default-src 'none'`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`).

## Deploy

```bash
cd workers/mcp
npx wrangler deploy
```

No secrets, KV namespaces, or Durable Object bindings are needed.
