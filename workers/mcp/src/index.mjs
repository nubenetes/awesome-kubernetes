// Nubenetes V2 — Dedicated Zero-Secret Public Streamable HTTP MCP Worker
// Live endpoint: https://mcp.nubenetes.com/mcp (also /, /healthz, fallback https://mcp.nubenetes.workers.dev/mcp)
// Isolation guarantees:
//   - Zero Cloudflare Secrets (no API keys exist in this Worker's environment)
//   - Zero Durable Objects (cannot affect the AI Advisor FinOps ledger)
//   - Dedicated 128 MB V8 isolate & independent Cloudflare dashboard metrics
// Shares the canonical read-only MCP engine with workers/advisor-proxy.

import {
  handleMcpHttpRequest,
  isMcpPathname,
  mcpCorsHeaders,
} from "../../advisor-proxy/src/mcp_server.mjs";

export default {
  async fetch(request) {
    const url = new URL(request.url);
    if (url.pathname === "/healthz") {
      return Response.json(
        { status: "ok", service: "nubenetes-mcp", url: `${url.origin}/mcp` },
        { headers: mcpCorsHeaders() }
      );
    }
    if (url.pathname === "/" || isMcpPathname(url.pathname)) {
      return handleMcpHttpRequest(request);
    }
    return Response.json(
      {
        error: "Not Found",
        mcp_endpoint: `${url.origin}/mcp`,
        discovery: `${url.origin}/.well-known/mcp.json`,
      },
      { status: 404, headers: mcpCorsHeaders() }
    );
  },
};
