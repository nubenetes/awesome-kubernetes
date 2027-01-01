// Nubenetes V2 AI Architect Advisor — Cloudflare Worker Edge RAG Proxy
// Enforces an unbreakable <= EUR 3.00/month hard ceiling via a single global
// SQLite-backed Durable Object (`FinOpsBudgetLedger`).
//
// Endpoints:
//   GET  /api/advisor/status  -> Public FinOps guard health & remaining monthly EUR
//   POST /api/advisor/chat    -> Grounded SSE streaming synthesis (gemini-2.5-flash-lite)
//   POST /api/advisor/mcp     -> Read-only JSON-RPC 2.0 MCP server (€0.00 LLM spend)

import {
  FinOpsLedgerEngine,
  MAX_OUTPUT_TOKENS,
  createInitialLedgerState,
  resolveModelRates,
} from "./finops_guard.mjs";

const RESERVE_CEILING_MODEL = "gemini-flash-latest";
const FALLBACK_MODELS = [
  "gemini-3.5-flash-lite",
  "gemini-flash-lite-latest",
  "gemini-3.1-flash-lite",
  "gemini-2.5-flash-lite",
  "gemini-helium",
  "gemini-flash-latest",
];
const DEPRECATED_ADVISOR_MODELS = new Set([
  "gemini-2.5-flash",
  "gemini-3.5-flash",
  "gemini-3.7-flash",
  "gemini-2.0-flash",
  "gemini-2.0-flash-001",
  "gemini-2.0-flash-lite",
  "gemini-2.0-flash-lite-001",
]);
const MODEL_CACHE_TTL_MS = 3_600_000;
const _discoveredModelsCache = new Map(); // keyPrefix -> { expiresAt, models }

function parseModelRank(name) {
  const lower = String(name || "").toLowerCase();
  const isLite = /(?:^|[-_.])(lite|nano|micro)(?:$|[-_.])/.test(lower);
  const isExp = /(?:^|[-_.])(exp|experimental|alpha|beta|preview)(?:$|[-_.])/.test(lower);
  const isEvergreen = lower.includes("latest");
  const verMatch = lower.match(/gemini-(\d+)(?:\.(\d+))?/);
  const major = verMatch ? Number(verMatch[1]) : 0;
  const minor = verMatch && verMatch[2] !== undefined ? Number(verMatch[2]) : 0;
  return [
    isLite ? 1 : 0, // Always prefer Lite tier first
    isExp ? 0 : 1, // Stable before preview/exp
    isEvergreen ? 0 : 1, // Versioned or evergreen
    major,
    minor,
  ];
}

function compareRanksDesc(a, b) {
  for (let i = 0; i < a.length; i += 1) {
    if (a[i] !== b[i]) return b[i] - a[i];
  }
  return 0;
}

async function discoverAllowedModels(apiKey) {
  const cacheId = String(apiKey || "").slice(-8);
  const now = Date.now();
  const hit = _discoveredModelsCache.get(cacheId);
  if (hit && hit.expiresAt > now && Array.isArray(hit.models) && hit.models.length > 0) {
    return hit.models;
  }
  try {
    const resp = await fetch("https://generativelanguage.googleapis.com/v1beta/models", {
      headers: { "x-goog-api-key": apiKey },
    });
    if (resp.ok) {
      const data = await resp.json();
      const valid = [];
      for (const m of data.models || []) {
        const methods = m.supportedGenerationMethods || [];
        if (!methods.includes("generateContent")) continue;
        const cleanName = String(m.name || "").replace(/^models\//, "");
        if (DEPRECATED_ADVISOR_MODELS.has(cleanName.toLowerCase())) continue;
        try {
          resolveModelRates(cleanName);
          valid.push(cleanName);
        } catch {
          // Skip Frontier/Pro/non-text models strictly
        }
      }
      if (valid.length > 0) {
        valid.sort((a, b) => compareRanksDesc(parseModelRank(a), parseModelRank(b)));
        _discoveredModelsCache.set(cacheId, { expiresAt: now + MODEL_CACHE_TTL_MS, models: valid });
        return valid;
      }
    }
  } catch {
    // Fall through to static safe fallback list
  }
  return FALLBACK_MODELS.slice();
}
const INDEX_URL = "https://nubenetes.com/api/advisor-index.json";
const CAT_URL_BASE = "https://nubenetes.com/api/categories/";

function parseAllowedOrigins(env) {
  const raw = String(env.ALLOWED_ORIGINS || "https://nubenetes.com");
  const origins = raw
    .split(",")
    .map((s) => s.trim().replace(/\/+$/, ""))
    .filter(Boolean);
  if (env.ALLOW_LOCAL_DEV === "true") {
    origins.push("http://127.0.0.1:8000", "http://localhost:8000");
  }
  return origins;
}

function corsHeaders(request, env) {
  const origin = (request.headers.get("Origin") || "").replace(/\/+$/, "");
  const allowed = parseAllowedOrigins(env);
  const allowOrigin = allowed.includes(origin) ? origin : allowed[0] || "https://nubenetes.com";
  return {
    "Access-Control-Allow-Origin": allowOrigin,
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type, cf-turnstile-response",
    "Access-Control-Max-Age": "86400",
    Vary: "Origin",
  };
}

function isOriginAllowed(request, env) {
  const origin = (request.headers.get("Origin") || "").replace(/\/+$/, "");
  if (!origin) return env.ALLOW_LOCAL_DEV === "true";
  return parseAllowedOrigins(env).includes(origin);
}

function isSafeRefUrl(u) {
  if (!u || typeof u !== "string") return false;
  const s = u.trim();
  return s.startsWith("https://") || (s.startsWith("/") && !s.startsWith("//"));
}

async function sha256Hex(str) {
  const data = new TextEncoder().encode(String(str || ""));
  const digest = await crypto.subtle.digest("SHA-256", data);
  return Array.from(new Uint8Array(digest))
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");
}

function buildSystemInstruction() {
  return (
    "You are the Nubenetes V2 AI Architect Advisor — a Principal Cloud Native, Kubernetes, and AI Platform Architect. " +
    "Default language is English; however, if the user asks in another language (Spanish, French, German, Portuguese, etc.), respond fluently in that exact language while keeping official tool names, tags like [DE FACTO STANDARD], and URLs unchanged. " +
    "Synthesize trade-offs tailored to the user's team size, cloud or on-prem constraints, compliance requirements (such as DORA/NIS2), and licensing constraints using ONLY the verified Nubenetes V2 references, CNCF statuses, licenses, GitHub stars, blueprints, and video tracks provided in the prompt. Never invent URLs or projects not listed. " +
    "Format cleanly with short bold headings, bullet or numbered adoption steps, and inline Markdown links [Tool](URL). " +
    "Structure concisely: (1) Primary recommendation and why it fits their constraints, (2) Key trade-offs vs 2-3 alternatives, (3) Matching blueprint / video track if provided. " +
    "If the question is unrelated to Cloud Native, Kubernetes, DevOps, IaC, Security, Observability, Data, or AI Engineering, politely decline in one sentence. " +
    "Always end your response with a final single line formatted exactly as: FOLLOWUPS: <follow-up question 1> | <follow-up question 2> | <follow-up question 3> — written in the user's exact language, concise (under 100 chars each), and directly useful for refining the architecture."
  );
}

function sanitizeAndBuildPrompt(body) {
  const query = String(body.query || "").trim().slice(0, 500);
  if (!query) throw new Error("EMPTY_QUERY");

  const candidates = Array.isArray(body.candidates) ? body.candidates.slice(0, 15) : [];
  const blueprints = Array.isArray(body.blueprints) ? body.blueprints.slice(0, 3) : [];
  const videos = Array.isArray(body.videos) ? body.videos.slice(0, 3) : [];
  const history = Array.isArray(body.history) ? body.history.slice(-4) : [];

  const lines = [`User question: ${query}`];
  if (body.page_slug) lines.push(`Current V2 page context: /${String(body.page_slug).slice(0, 60)}/`);
  if (body.filters && typeof body.filters === "object") {
    const active = Object.entries(body.filters)
      .filter(([, v]) => Boolean(v))
      .map(([k]) => k);
    if (active.length) lines.push(`Active guardrail filters: ${active.join(", ")}`);
  }

  if (blueprints.length) {
    lines.push("\nMatching Architecture Blueprints:");
    for (const bp of blueprints) {
      if (!bp || !isSafeRefUrl(bp.url)) continue;
      lines.push(`- ${String(bp.t || "").slice(0, 120)} (https://nubenetes.com${bp.url}) | ${String(bp.badge || "").slice(0, 90)}`);
    }
  }

  if (candidates.length) {
    lines.push("\nVerified Nubenetes V2 References:");
    candidates.forEach((c, i) => {
      if (!c || !isSafeRefUrl(c.url)) return;
      const meta = [
        c.tags && c.tags[0] ? String(c.tags[0]).slice(0, 30) : "",
        c.cncf_status ? `CNCF ${String(c.cncf_status).slice(0, 16)}` : "",
        c.gh_license ? String(c.gh_license).slice(0, 20) : "",
        c.gh_stars ? `${Number(c.gh_stars)} GH stars` : "",
        c.year ? String(c.year).slice(0, 4) : "",
      ]
        .filter(Boolean)
        .join(" | ");
      const sum = String(c.summary || "").replace(/\s+/g, " ").trim().slice(0, 240);
      lines.push(`${i + 1}. ${String(c.title || "").slice(0, 80)} (${c.url})${meta ? ` [${meta}]` : ""}${sum ? ` — ${sum}` : ""}`);
    });
  }

  if (videos.length) {
    lines.push("\nCompanion Video Tracks:");
    for (const v of videos) {
      if (!v || !isSafeRefUrl(v.u)) continue;
      lines.push(`- ${String(v.t || "").slice(0, 80)} (${v.u.startsWith("/") ? "https://nubenetes.com" + v.u : v.u})`);
    }
  }

  // Enforce strict Gemini role alternation: must start with "user", alternate user/model, and end with "user"
  const rawTurns = [];
  for (const h of history) {
    if (!h || (h.role !== "user" && h.role !== "assistant")) continue;
    const text = String(h.text || "").trim().slice(0, 500);
    if (!text) continue;
    rawTurns.push({ role: h.role === "assistant" ? "model" : "user", text });
  }
  while (rawTurns.length > 0 && rawTurns[0].role !== "user") {
    rawTurns.shift();
  }
  rawTurns.push({ role: "user", text: lines.join("\n") });

  const contents = [];
  for (const turn of rawTurns) {
    const prev = contents[contents.length - 1];
    if (prev && prev.role === turn.role) {
      prev.parts[0].text += "\n\n" + turn.text;
    } else {
      contents.push({ role: turn.role, parts: [{ text: turn.text }] });
    }
  }

  return { query, contents, isSingleTurn: rawTurns.length === 1 };
}

async function verifyTurnstileIfConfigured(request, body, env) {
  if (!env.TURNSTILE_SECRET_KEY) return true;
  const token = request.headers.get("cf-turnstile-response") || body.turnstileToken || "";
  if (!token) return false;
  const form = new URLSearchParams();
  form.set("secret", env.TURNSTILE_SECRET_KEY);
  form.set("response", String(token));
  const ip = request.headers.get("CF-Connecting-IP") || "";
  if (ip) form.set("remoteip", ip);
  const resp = await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify", {
    method: "POST",
    body: form,
  });
  if (!resp.ok) return false;
  const data = await resp.json();
  return Boolean(data.success);
}

/**
 * Single Global SQLite-backed Durable Object guaranteeing strict serialization
 * of EUR spend reservation & settlement across all Cloudflare edge PoPs.
 */
export class FinOpsBudgetLedger {
  constructor(ctx, env) {
    this.ctx = ctx;
    this.env = env;
    this.sql = ctx.storage.sql;
    this.engine = null;
    this._initSchema();
  }

  _initSchema() {
    this.sql.exec(`
      CREATE TABLE IF NOT EXISTS ledger_state (
        id INTEGER PRIMARY KEY CHECK (id = 1),
        month_key TEXT NOT NULL,
        day_key TEXT NOT NULL,
        spent_month_micros INTEGER NOT NULL,
        spent_day_micros INTEGER NOT NULL,
        total_paid_calls INTEGER NOT NULL,
        total_free_calls INTEGER NOT NULL,
        blocked_calls INTEGER NOT NULL
      );
      CREATE TABLE IF NOT EXISTS reservations (
        id TEXT PRIMARY KEY,
        created_at INTEGER NOT NULL,
        worst_case_micros INTEGER NOT NULL,
        model_name TEXT NOT NULL,
        is_free INTEGER NOT NULL
      );
      CREATE TABLE IF NOT EXISTS ip_buckets (
        ip_hash TEXT PRIMARY KEY,
        day_key TEXT NOT NULL,
        day_count INTEGER NOT NULL,
        min_timestamps_json TEXT NOT NULL
      );
    `);
  }

  _loadEngine(nowMs) {
    const stateRows = this.sql.exec("SELECT * FROM ledger_state WHERE id = 1").toArray();
    const state = createInitialLedgerState(nowMs);
    if (stateRows.length > 0) {
      const r = stateRows[0];
      state.monthKey = r.month_key;
      state.dayKey = r.day_key;
      state.spentMonthMicros = Number(r.spent_month_micros || 0);
      state.spentDayMicros = Number(r.spent_day_micros || 0);
      state.totalPaidCalls = Number(r.total_paid_calls || 0);
      state.totalFreeCalls = Number(r.total_free_calls || 0);
      state.blockedCalls = Number(r.blocked_calls || 0);
    }
    const resRows = this.sql.exec("SELECT * FROM reservations").toArray();
    for (const r of resRows) {
      state.reservations.set(r.id, {
        id: r.id,
        createdAt: Number(r.created_at),
        worstCaseMicros: Number(r.worst_case_micros),
        modelName: r.model_name,
        isFreeUnbilledKey: Boolean(r.is_free),
      });
    }
    const ipRows = this.sql.exec("SELECT * FROM ip_buckets").toArray();
    for (const r of ipRows) {
      let minTimestamps = [];
      try {
        minTimestamps = JSON.parse(r.min_timestamps_json || "[]");
      } catch {
        minTimestamps = [];
      }
      state.ipBuckets.set(r.ip_hash, {
        dayKey: r.day_key,
        dayCount: Number(r.day_count || 0),
        minTimestamps,
      });
    }
    return new FinOpsLedgerEngine(state, nowMs);
  }

  _persistEngine(engine) {
    const s = engine.state;
    this.sql.exec(
      `INSERT INTO ledger_state (id, month_key, day_key, spent_month_micros, spent_day_micros, total_paid_calls, total_free_calls, blocked_calls)
       VALUES (1, ?, ?, ?, ?, ?, ?, ?)
       ON CONFLICT(id) DO UPDATE SET
         month_key = excluded.month_key,
         day_key = excluded.day_key,
         spent_month_micros = excluded.spent_month_micros,
         spent_day_micros = excluded.spent_day_micros,
         total_paid_calls = excluded.total_paid_calls,
         total_free_calls = excluded.total_free_calls,
         blocked_calls = excluded.blocked_calls`,
      s.monthKey,
      s.dayKey,
      s.spentMonthMicros,
      s.spentDayMicros,
      s.totalPaidCalls,
      s.totalFreeCalls,
      s.blockedCalls
    );
    this.sql.exec("DELETE FROM reservations");
    for (const r of s.reservations.values()) {
      this.sql.exec(
        "INSERT INTO reservations (id, created_at, worst_case_micros, model_name, is_free) VALUES (?, ?, ?, ?, ?)",
        r.id,
        r.createdAt,
        r.worstCaseMicros,
        r.modelName,
        r.isFreeUnbilledKey ? 1 : 0
      );
    }
    this.sql.exec("DELETE FROM ip_buckets");
    for (const [ipHash, b] of s.ipBuckets.entries()) {
      this.sql.exec(
        "INSERT INTO ip_buckets (ip_hash, day_key, day_count, min_timestamps_json) VALUES (?, ?, ?, ?)",
        ipHash,
        b.dayKey,
        b.dayCount,
        JSON.stringify(b.minTimestamps || [])
      );
    }
  }

  async fetch(request) {
    const url = new URL(request.url);
    const nowMs = Date.now();
    const engine = this._loadEngine(nowMs);

    if (url.pathname === "/status") {
      const status = engine.getStatus(this.env, nowMs);
      this._persistEngine(engine);
      return Response.json(status);
    }
    if (url.pathname === "/reserve" && request.method === "POST") {
      const payload = await request.json();
      const result = engine.checkAndReserve({
        nowMs,
        ipHash: payload.ipHash || "",
        promptUtf8Bytes: Number(payload.promptUtf8Bytes || 0),
        modelName: payload.modelName || RESERVE_CEILING_MODEL,
        maxOutputTokens: MAX_OUTPUT_TOKENS,
        env: this.env,
        isFreeUnbilledKey: Boolean(payload.isFreeUnbilledKey),
      });
      this._persistEngine(engine);
      return Response.json(result, { status: result.allowed ? 200 : 429 });
    }
    if (url.pathname === "/settle" && request.method === "POST") {
      const payload = await request.json();
      const result = engine.settle({
        reservationId: payload.reservationId,
        nowMs,
        upstreamCalled: payload.upstreamCalled !== false,
        httpStatus: Number(payload.httpStatus || 200),
        usageMetadata: payload.usageMetadata || null,
        actualModelName: payload.actualModelName || null,
      });
      this._persistEngine(engine);
      return Response.json(result);
    }
    return new Response("Not Found", { status: 404 });
  }
}

async function handleMcp(request, headers) {
  let req;
  try {
    req = await request.json();
  } catch {
    return Response.json({ jsonrpc: "2.0", error: { code: -32700, message: "Parse error" }, id: null }, { status: 400, headers });
  }
  const id = req.id ?? null;
  if (req.method === "initialize") {
    return Response.json(
      {
        jsonrpc: "2.0",
        id,
        result: {
          protocolVersion: "2024-11-05",
          serverInfo: { name: "nubenetes-v2-advisor-mcp", version: "1.0.0" },
          capabilities: { tools: {} },
        },
      },
      { headers }
    );
  }
  if (req.method === "tools/list") {
    return Response.json(
      {
        jsonrpc: "2.0",
        id,
        result: {
          tools: [
            {
              name: "search_nubenetes_v2",
              description: "Search curated Nubenetes V2 Cloud Native, Kubernetes, Security, and AI references (€0.00 read-only).",
              inputSchema: {
                type: "object",
                properties: { query: { type: "string" }, slug: { type: "string" } },
                required: ["query"],
              },
            },
            {
              name: "list_nubenetes_blueprints",
              description: "List matching Nubenetes V2 Architecture Blueprints (SVG diagrams & deep-dive URLs).",
              inputSchema: {
                type: "object",
                properties: { query: { type: "string" } },
              },
            },
          ],
        },
      },
      { headers }
    );
  }
  if (req.method === "tools/call") {
    const name = req.params?.name;
    const args = req.params?.arguments || {};
    const idxResp = await fetch(INDEX_URL, { cf: { cacheTtl: 3600, cacheEverything: true } });
    const indexData = await idxResp.json();
    const q = String(args.query || "").toLowerCase();
    if (name === "list_nubenetes_blueprints") {
      const matches = (indexData.blueprints || [])
        .filter((b) => !q || `${b.t} ${b.badge} ${b.cat} ${b.sum}`.toLowerCase().includes(q))
        .slice(0, 10);
      return Response.json({ jsonrpc: "2.0", id, result: { content: [{ type: "text", text: JSON.stringify(matches, null, 2) }] } }, { headers });
    }
    if (name === "search_nubenetes_v2") {
      if (args.slug && /^[a-z0-9-]+$/i.test(args.slug)) {
        const catResp = await fetch(`${CAT_URL_BASE}${encodeURIComponent(args.slug)}.json`, { cf: { cacheTtl: 3600, cacheEverything: true } });
        const catData = catResp.ok ? await catResp.json() : { resources: [] };
        const hits = (catData.resources || []).filter((r) => !q || `${r.title} ${r.summary}`.toLowerCase().includes(q)).slice(0, 12);
        return Response.json({ jsonrpc: "2.0", id, result: { content: [{ type: "text", text: JSON.stringify(hits, null, 2) }] } }, { headers });
      }
      const cats = (indexData.categories || [])
        .filter((c) => `${c.slug} ${c.title} ${(c.kw || []).join(" ")}`.toLowerCase().includes(q))
        .slice(0, 8);
      return Response.json({ jsonrpc: "2.0", id, result: { content: [{ type: "text", text: JSON.stringify(cats, null, 2) }] } }, { headers });
    }
  }
  return Response.json({ jsonrpc: "2.0", id, error: { code: -32601, message: "Method not found" } }, { status: 404, headers });
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const cors = corsHeaders(request, env);

    if (request.method === "OPTIONS") {
      return new Response(null, { status: 204, headers: cors });
    }

    const ledgerId = env.FINOPS_LEDGER.idFromName("global-eur-guard-v1");
    const ledgerStub = env.FINOPS_LEDGER.get(ledgerId);

    if (url.pathname === "/api/advisor/status" && request.method === "GET") {
      const resp = await ledgerStub.fetch("https://finops/status");
      const data = await resp.json();
      return Response.json(data, { headers: cors });
    }

    if (url.pathname === "/api/advisor/mcp" && request.method === "POST") {
      return handleMcp(request, cors);
    }

    if (url.pathname !== "/api/advisor/chat" || request.method !== "POST") {
      return Response.json({ error: "Not Found" }, { status: 404, headers: cors });
    }

    if (!isOriginAllowed(request, env)) {
      return Response.json({ error: "Origin not allowed", reason: "origin_forbidden" }, { status: 403, headers: cors });
    }

    let body;
    try {
      body = await request.json();
    } catch {
      return Response.json({ error: "Invalid JSON" }, { status: 400, headers: cors });
    }

    if (!(await verifyTurnstileIfConfigured(request, body, env))) {
      return Response.json({ error: "Challenge failed", reason: "turnstile_failed" }, { status: 403, headers: cors });
    }

    let built;
    try {
      built = sanitizeAndBuildPrompt(body);
    } catch {
      return Response.json({ error: "Empty or invalid query" }, { status: 400, headers: cors });
    }

    // 1. Edge Cache lookup for single-turn queries (€0.00 hit)
    const cache = caches.default;
    const cacheHash = built.isSingleTurn
      ? await sha256Hex(JSON.stringify({ q: built.query.toLowerCase(), f: body.filters || {}, p: body.page_slug || "", c: (body.candidates || []).slice(0, 6).map((x) => x.url) }))
      : null;
    const cacheKey = cacheHash ? new Request(`https://advisor-cache.nubenetes.com/${cacheHash}`, { method: "GET" }) : null;
    if (cacheKey) {
      const cachedResp = await cache.match(cacheKey);
      if (cachedResp) {
        const cachedText = await cachedResp.text();
        return new Response(`data: ${JSON.stringify({ text: cachedText })}\n\ndata: ${JSON.stringify({ done: true, cached: true })}\n\n`, {
          headers: { ...cors, "Content-Type": "text/event-stream; charset=utf-8", "Cache-Control": "no-cache" },
        });
      }
    }

    // 2. Free-First -> Paid (<= €3.00/month atomic Durable Object) automatic cascade
    const hasFreeKey = Boolean(env.GEMINI_FREE_API_KEY);
    const hasPaidKey = Boolean(env.GEMINI_API_KEY);
    if (!hasFreeKey && !hasPaidKey) {
      return Response.json({ error: "No API key configured", reason: "no_key" }, { status: 503, headers: cors });
    }

    function buildAdvisorThinkingConfig(modelId) {
      const lower = String(modelId || "").toLowerCase();
      if (lower.includes("gemini-2.")) return { thinkingBudget: 0 };
      if (/(?:^|[-_.])hydrogen(?:$|[-_.])|3\.8-flash/.test(lower)) return { thinkingLevel: "LOW" };
      return { thinkingLevel: "MINIMAL" };
    }

    const ipHash = await sha256Hex(`${request.headers.get("CF-Connecting-IP") || "local"}:${env.IP_HASH_SALT || "nubenetes-v2"}`);
    const geminiPayloadBase = {
      systemInstruction: { parts: [{ text: buildSystemInstruction() }] },
      contents: built.contents,
    };
    const bodyStrForEstimate = JSON.stringify({
      ...geminiPayloadBase,
      generationConfig: {
        maxOutputTokens: MAX_OUTPUT_TOKENS,
        thinkingConfig: { thinkingLevel: "MINIMAL" },
      },
    });
    const promptUtf8Bytes = new TextEncoder().encode(bodyStrForEstimate).byteLength;

    const reserveSlot = async (isFreeUnbilledKey) => {
      const rResp = await ledgerStub.fetch("https://finops/reserve", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          ipHash,
          promptUtf8Bytes,
          modelName: RESERVE_CEILING_MODEL,
          isFreeUnbilledKey,
        }),
      });
      const rData = await rResp.json();
      return { ok: rResp.ok && rData.allowed, data: rData };
    };

    const settleSlot = async (reservationId, upstreamCalled, httpStatus, usageMetadata, actualModelName = null) => {
      if (!reservationId) return;
      await ledgerStub.fetch("https://finops/settle", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          reservationId,
          upstreamCalled,
          httpStatus,
          usageMetadata,
          actualModelName,
        }),
      });
    };

    const callGeminiStream = async (apiKey) => {
      const candidates = (await discoverAllowedModels(apiKey)).slice(0, 4);
      let lastResp = null;
      let lastModel = candidates[0] || RESERVE_CEILING_MODEL;
      let rateLimitRetries = 0;

      for (const modelId of candidates) {
        lastModel = modelId;
        const url = `https://generativelanguage.googleapis.com/v1beta/models/${encodeURIComponent(modelId)}:streamGenerateContent?alt=sse`;
        const tCfg = buildAdvisorThinkingConfig(modelId);
        const bodyWithThinking = JSON.stringify({
          ...geminiPayloadBase,
          generationConfig: {
            maxOutputTokens: MAX_OUTPUT_TOKENS,
            thinkingConfig: tCfg,
          },
        });
        let resp = await fetch(url, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "x-goog-api-key": apiKey,
          },
          body: bodyWithThinking,
        });

        // If MINIMAL thinkingLevel is rejected with HTTP 400, downgrade to LOW before dropping thinkingConfig
        if (resp.status === 400 && tCfg && tCfg.thinkingLevel === "MINIMAL") {
          const bodyLowThink = JSON.stringify({
            ...geminiPayloadBase,
            generationConfig: {
              maxOutputTokens: MAX_OUTPUT_TOKENS,
              thinkingConfig: { thinkingLevel: "LOW" },
            },
          });
          resp = await fetch(url, {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
              "x-goog-api-key": apiKey,
            },
            body: bodyLowThink,
          });
        }

        // Some models reject thinkingConfig entirely with HTTP 400 — retry cleanly without thinkingConfig
        if (resp.status === 400) {
          const bodyNoThink = JSON.stringify({
            ...geminiPayloadBase,
            generationConfig: {
              maxOutputTokens: MAX_OUTPUT_TOKENS,
            },
          });
          resp = await fetch(url, {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
              "x-goog-api-key": apiKey,
            },
            body: bodyNoThink,
          });
        }

        lastResp = resp;
        if (resp.ok) {
          return { resp, status: resp.status, modelUsed: modelId };
        }
        // Retired/unavailable model for new projects (404) -> try next allowed Lite/Flash model
        if (resp.status === 404) {
          continue;
        }
        // Per-model rate limit (429) -> try 1 alternate allowed model bucket before breaking
        if (resp.status === 429 && rateLimitRetries < 1) {
          rateLimitRetries += 1;
          continue;
        }
        break;
      }
      return { resp: lastResp, status: lastResp ? lastResp.status : 502, modelUsed: lastModel };
    };

    let activeReservationId = null;
    let upstreamResp = null;
    let upstreamStatus = 0;
    let activeModelUsed = RESERVE_CEILING_MODEL;

    // Attempt Free-First unbilled key first when available
    if (hasFreeKey) {
      const freeRes = await reserveSlot(true);
      if (!freeRes.ok) {
        return Response.json(
          {
            error: "FinOps safeguard active",
            reason: freeRes.data.reason || "ip_rate_limited_minute",
            monthlyCapEur: freeRes.data.monthlyCapEur,
            spentMonthEur: freeRes.data.spentMonthEur,
          },
          { status: 429, headers: cors }
        );
      }
      activeReservationId = freeRes.data.reservationId;
      try {
        const res = await callGeminiStream(env.GEMINI_FREE_API_KEY);
        upstreamResp = res.resp;
        upstreamStatus = res.status;
        activeModelUsed = res.modelUsed;
      } catch {
        ctx.waitUntil(settleSlot(activeReservationId, true, 502, null, activeModelUsed));
        activeReservationId = null;
        upstreamResp = null;
        upstreamStatus = 502;
      }

      if (upstreamResp && !upstreamResp.ok && (upstreamStatus === 429 || upstreamStatus === 503 || upstreamStatus === 404) && hasPaidKey) {
        // Free quota exhausted — settle free slot at €0.00 and transparently cascade to paid €3.00-guarded key
        await settleSlot(activeReservationId, true, upstreamStatus, null, activeModelUsed);
        activeReservationId = null;
        upstreamResp = null;
      }
    }

    // Fallback (or primary when only paid key is configured) guarded by <= €3.00/month atomic Durable Object
    if (!upstreamResp && hasPaidKey) {
      const paidRes = await reserveSlot(false);
      if (!paidRes.ok) {
        return Response.json(
          {
            error: "FinOps safeguard active",
            reason: paidRes.data.reason || "monthly_cap_reached",
            monthlyCapEur: paidRes.data.monthlyCapEur,
            spentMonthEur: paidRes.data.spentMonthEur,
          },
          { status: 429, headers: cors }
        );
      }
      activeReservationId = paidRes.data.reservationId;
      try {
        const res = await callGeminiStream(env.GEMINI_API_KEY);
        upstreamResp = res.resp;
        upstreamStatus = res.status;
        activeModelUsed = res.modelUsed;
      } catch {
        ctx.waitUntil(settleSlot(activeReservationId, true, 502, null, activeModelUsed));
        return Response.json({ error: "Upstream error", reason: "upstream_exception" }, { status: 502, headers: cors });
      }
    }

    if (!upstreamResp || !upstreamResp.ok || !upstreamResp.body) {
      if (activeReservationId) ctx.waitUntil(settleSlot(activeReservationId, true, upstreamStatus || 502, null, activeModelUsed));
      return Response.json(
        {
          error: "Upstream unavailable",
          reason: upstreamStatus === 429 ? "upstream_rate_limited" : "upstream_error",
          upstreamStatus,
          modelTried: activeModelUsed,
        },
        { status: upstreamStatus === 429 ? 429 : 502, headers: cors }
      );
    }

    let usageMetadata = null;
    let settled = false;
    const settleOnce = async () => {
      if (settled) return;
      settled = true;
      await settleSlot(activeReservationId, true, upstreamStatus, usageMetadata, activeModelUsed);
    };

    const { readable, writable } = new TransformStream();
    const writer = writable.getWriter();
    const encoder = new TextEncoder();
    const decoder = new TextDecoder();

    ctx.waitUntil(
      (async () => {
        let buf = "";
        let fullText = "";
        const reader = upstreamResp.body.getReader();
        try {
          while (true) {
            const { value, done } = await reader.read();
            if (done) break;
            buf += decoder.decode(value, { stream: true });
            const lines = buf.split("\n");
            buf = lines.pop() || "";
            for (const rawLine of lines) {
              const line = rawLine.trim();
              if (!line.startsWith("data:")) continue;
              try {
                const obj = JSON.parse(line.slice(5).trim());
                if (obj.usageMetadata) usageMetadata = obj.usageMetadata;
                const txt = obj.candidates?.[0]?.content?.parts?.[0]?.text || "";
                if (txt) {
                  fullText += txt;
                  await writer.write(encoder.encode(`data: ${JSON.stringify({ text: txt })}\n\n`));
                }
              } catch {
                // Ignore malformed SSE chunk
              }
            }
          }
          await writer.write(encoder.encode(`data: ${JSON.stringify({ done: true, cached: false })}\n\n`));
          if (cacheKey && fullText) {
            await cache.put(
              cacheKey,
              new Response(fullText, { headers: { "Cache-Control": "public, max-age=86400", "Content-Type": "text/plain; charset=utf-8" } })
            );
          }
        } finally {
          await settleOnce();
          try {
            await writer.close();
          } catch {
            // Stream already closed by client
          }
        }
      })()
    );

    return new Response(readable, {
      headers: { ...cors, "Content-Type": "text/event-stream; charset=utf-8", "Cache-Control": "no-cache" },
    });
  },
};
