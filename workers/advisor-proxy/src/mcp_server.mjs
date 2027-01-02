// Nubenetes V2 — Public Remote Streamable HTTP MCP Server (€0.00, Zero Secrets)
// Zero npm dependencies, zero LLM tokens, zero Durable Object calls.
// Reads static JSON indexes from https://nubenetes.com/api/ with edge + isolate caching
// and automatically falls back to /api/index.json + /api/blueprints.json when
// /api/explore-index.json is unavailable.

const SITE_BASE = "https://nubenetes.com";
const API_BASE = `${SITE_BASE}/api`;
const EXPLORE_URL = `${API_BASE}/explore-index.json`;
const INDEX_URL = `${API_BASE}/index.json`;
const BLUEPRINTS_URL = `${API_BASE}/blueprints.json`;
const LLMS_TXT_URL = `${SITE_BASE}/llms.txt`;
const DEFAULT_MCP_PUBLIC_URL = "https://mcp.nubenetes.com/mcp";

const SUPPORTED_PROTOCOLS = ["2025-06-18", "2025-03-26", "2024-11-05"];
const DEFAULT_PROTOCOL = "2025-03-26";
const SERVER_NAME = "nubenetes-mcp";
const SERVER_VERSION = "2.0.0";

const CODE_TO_LIC_KIND = ["", "permissive", "restrictive", "copyleft", "other"];
const CODE_TO_CNCF = ["", "graduated", "incubating", "sandbox", "archived"];

const FLAG_GITHUB = 1;
const FLAG_VIDEO = 2;
const FLAG_OFFICIAL_DOCS = 4;
const FLAG_ARCHIVED = 8;
const FLAG_LEGACY = 16;
const FLAG_ARCHITECT_LEVEL = 32;
const FLAG_GUIDE = 64;
const FLAG_CASE_STUDY = 128;
const FLAG_SPANISH = 256;
const FLAG_SOVEREIGN_EU = 512;

const RESTRICTIVE_LIC_RE = /\b(bsl|busl|sspl|agpl|elastic|elv2|fsl|commons clause|polyform|source[- ]available|proprietary|commercial|custom)\b/i;
const COPYLEFT_LIC_RE = /\b(gpl|lgpl|mpl|epl|eupl|cddl|cpl)\b/i;
const PERMISSIVE_LIC_RE = /\b(mit|apache|bsd|isc|unlicense|cc0|zlib|0bsd|mpl-2\.0)\b/i;
const GH_ROOT_RE = /^https?:\/\/(?:www\.)?github\.com\/([^/]+)\/([^/#?]+)(?:\/(.*))?$/i;

const EXPLORE_MEM_TTL_MS = 15 * 60 * 1000;
const FALLBACK_MEM_TTL_MS = 2 * 60 * 1000;

const MAX_BODY_BYTES = 32_768;
const MAX_BATCH_SIZE = 10;
const MAX_AUDIT_TOOLS = 25;
const MAX_TOOL_NAME_LEN = 120;
const MAX_QUERY_LEN = 400;
const MAX_DSL_TOKENS = 16;
const MAX_MCP_REQ_PER_MIN = 120;
const MAX_IP_BUCKETS = 2048;
const MAX_CAT_CACHE_ENTRIES = 200;

let _catalogCache = null; // { expiresAt, data }
let _last404RetryBucket = 0;
const _catMemCache = new Map(); // slug -> { expiresAt, data }
const _ipRateMap = new Map(); // ip:minuteBucket -> count

export function mcpCorsHeaders() {
  return {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET, POST, DELETE, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type, Accept, Authorization, Mcp-Session-Id, MCP-Protocol-Version, Last-Event-ID",
    "Access-Control-Expose-Headers": "Mcp-Session-Id, MCP-Protocol-Version",
    "Access-Control-Max-Age": "86400",
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Content-Security-Policy": "default-src 'none'; frame-ancestors 'none'",
  };
}

function checkMcpIpRateLimit(request, maxPerMin = MAX_MCP_REQ_PER_MIN) {
  const ip = String(request.headers.get("CF-Connecting-IP") || request.headers.get("X-Test-Client-IP") || "").trim();
  if (!ip) return { allowed: true };
  const minuteBucket = Math.floor(Date.now() / 60_000);
  if (_ipRateMap.size > MAX_IP_BUCKETS) {
    for (const key of _ipRateMap.keys()) {
      const b = Number(key.slice(key.lastIndexOf(":") + 1));
      if (!Number.isFinite(b) || b < minuteBucket) _ipRateMap.delete(key);
    }
    if (_ipRateMap.size > MAX_IP_BUCKETS) {
      _ipRateMap.clear();
    }
  }
  const bucketKey = `${ip}:${minuteBucket}`;
  const count = (_ipRateMap.get(bucketKey) || 0) + 1;
  _ipRateMap.set(bucketKey, count);
  return { allowed: count <= maxPerMin };
}

export function isMcpPathname(pathname) {
  const p = String(pathname || "");
  return (
    p === "/mcp" ||
    p === "/mcp/" ||
    p === "/api/advisor/mcp" ||
    p === "/api/advisor/mcp/" ||
    p === "/.well-known/mcp.json"
  );
}

function classifyLicenseFallback(rawLic) {
  const s = String(rawLic || "").trim();
  if (!s || /^(n\/a|none|noassertion|null|unknown|other)$/i.test(s)) {
    return { license: "", license_kind: "" };
  }
  if (RESTRICTIVE_LIC_RE.test(s)) return { license: s, license_kind: "restrictive" };
  if (COPYLEFT_LIC_RE.test(s) && !/mpl-2\.0/i.test(s)) return { license: s, license_kind: "copyleft" };
  if (PERMISSIVE_LIC_RE.test(s)) return { license: s, license_kind: "permissive" };
  return { license: s, license_kind: "other" };
}

function extractPushYM(raw) {
  const s = String(raw || "").trim();
  const m = s.match(/^(\d{4}-\d{2})/);
  return m ? m[1] : "";
}

function extractYearInt(raw) {
  const n = parseInt(String(raw || "").slice(0, 4), 10);
  return Number.isFinite(n) && n >= 1990 && n <= 2100 ? n : 0;
}

function stripPrivate(item) {
  const out = {};
  for (const [k, v] of Object.entries(item)) {
    if (!k.startsWith("_")) out[k] = v;
  }
  return out;
}

function normalizeBlueprintRow(b) {
  if (Array.isArray(b)) {
    return {
      title: String(b[0] || ""),
      url: String(b[1] || "").startsWith("http") ? String(b[1]) : `${SITE_BASE}${b[1] || "/blueprints/"}`,
      svg_url: String(b[2] || "").startsWith("http") ? String(b[2]) : (b[2] ? `${SITE_BASE}${b[2]}` : ""),
      category_slug: String(b[3] || ""),
      category_title: String(b[4] || ""),
      track_number: Number(b[5] || 0),
      track_title: String(b[6] || ""),
      clouds: Array.isArray(b[7]) ? b[7] : [],
      roles: Array.isArray(b[8]) ? b[8] : [],
      badge: "",
      summary: String(b[9] || ""),
    };
  }
  return {
    title: String(b.title || b.t || ""),
    url: String(b.deep_dive_url || b.url || "").startsWith("http")
      ? String(b.deep_dive_url || b.url)
      : `${SITE_BASE}${b.deep_dive_url || b.url || "/blueprints/"}`,
    svg_url: String(b.primary_svg || b.svg_url || "").startsWith("http")
      ? String(b.primary_svg || b.svg_url)
      : (b.primary_svg ? `${SITE_BASE}${b.primary_svg}` : ""),
    category_slug: String(b.category_slug || b.cat || ""),
    category_title: String(b.category_title || ""),
    track_number: Number(b.track_number || 0),
    track_title: String(b.track_title || ""),
    clouds: Array.isArray(b.clouds) ? b.clouds : [],
    roles: Array.isArray(b.roles) ? b.roles : [],
    badge: String(b.badge || ""),
    summary: String(b.summary || b.sum || ""),
  };
}

function unpackExplorePayload(raw) {
  const dims = Array.isArray(raw.dimensions) ? raw.dimensions : [];
  const cats = Array.isArray(raw.categories) ? raw.categories : [];
  const lics = Array.isArray(raw.licenses) ? raw.licenses : [""];
  const tags = Array.isArray(raw.tags) ? raw.tags : [];
  const bpRows = Array.isArray(raw.blueprints) ? raw.blueprints : [];
  const bpCountBySlug = new Map();
  const blueprints = bpRows.map((b) => {
    const nb = normalizeBlueprintRow(b);
    if (nb.category_slug) {
      bpCountBySlug.set(nb.category_slug, (bpCountBySlug.get(nb.category_slug) || 0) + 1);
    }
    return nb;
  });

  const categories = cats.map((c) => {
    const slug = String(c[0] || "");
    const title = String(c[1] || slug);
    const dim = String(dims[c[2]] || "");
    return {
      slug,
      title,
      dimension: dim,
      url: `${SITE_BASE}/${slug}/`,
      resource_count: 0,
      fresh_count: 0,
      blueprint_count: bpCountBySlug.get(slug) || 0,
    };
  });

  const catIdxMap = new Map();
  categories.forEach((c) => catIdxMap.set(c.slug, c));

  const meta = raw.meta || {};
  const curYear = Number(meta.current_year) || new Date().getUTCFullYear();
  const freshMinYear = Number(meta.fresh_min_year) || curYear - 2;

  const resources = (raw.resources || []).map((row) => {
    const cat = categories[row[2]] || { slug: "", title: "", dimension: "" };
    const pubY = Number(row[3] || 0);
    const pushedYM = String(row[4] || "");
    const pushY = extractYearInt(pushedYM);
    const addedYM = String(row[5] || "");
    const flags = Number(row[11] || 0);
    const lic = String(lics[row[8]] || "");
    const licKind = CODE_TO_LIC_KIND[row[9]] || "";
    const cncf = CODE_TO_CNCF[row[10]] || "";
    const itemTags = (Array.isArray(row[12]) ? row[12] : []).map((ti) => tags[ti] || "").filter(Boolean);
    const title = String(row[0] || "");
    const summary = String(row[13] || "");
    const effY = Math.max(pubY, pushY);

    if (cat.slug && catIdxMap.has(cat.slug)) {
      const catRec = catIdxMap.get(cat.slug);
      catRec.resource_count += 1;
      if (effY >= freshMinYear) catRec.fresh_count += 1;
    }

    return {
      title,
      url: String(row[1] || ""),
      category: cat.slug,
      category_title: cat.title,
      dimension: cat.dimension,
      published_year: pubY || null,
      pushed_at: pushedYM || null,
      added_at: addedYM || null,
      effective_year: effY || null,
      impact_stars: Number(row[6] || 0),
      gh_stars: Number(row[7]) >= 0 ? Number(row[7]) : null,
      license: lic || null,
      license_kind: licKind || null,
      cncf_status: cncf || null,
      archived: Boolean(flags & FLAG_ARCHIVED),
      legacy: Boolean(flags & FLAG_LEGACY),
      is_github: Boolean(flags & FLAG_GITHUB),
      is_official_docs: Boolean(flags & FLAG_OFFICIAL_DOCS),
      is_sovereign_eu: Boolean(flags & FLAG_SOVEREIGN_EU),
      is_video: Boolean(flags & FLAG_VIDEO),
      is_spanish: Boolean(flags & FLAG_SPANISH),
      tags: itemTags,
      summary,
      _hay: `${title} ${summary} ${cat.slug} ${cat.title} ${cat.dimension} ${lic} ${cncf} ${itemTags.join(" ")}`.toLowerCase(),
    };
  });

  return {
    source: "explore-index",
    meta: {
      current_year: curYear,
      fresh_min_year: freshMinYear,
      fresh_max_year: Number(meta.fresh_max_year) || curYear,
      resource_count: resources.length,
      blueprint_count: blueprints.length,
      video_count: Array.isArray(raw.videos) ? raw.videos.length : 0,
      category_count: categories.length,
    },
    dimensions: dims,
    categories,
    resources,
    blueprints,
    raw_blueprints_payload: {
      okf_version: raw.okf_version || "0.3",
      count: blueprints.length,
      blueprints,
    },
  };
}

function normalizeCategoryResourceItem(item, catSlug, catTitle, dim, curYear) {
  const title = String(item.title || "");
  const url = String(item.url || "");
  const pubY = extractYearInt(item.year);
  const pushedYM = extractPushYM(item.pushed_at || item.gh_pushed);
  const pushY = extractYearInt(pushedYM);
  const effY = Math.max(pubY, pushY);
  const rawLic = item.gh_license || item.license || "";
  const { license, license_kind } = item.license_kind
    ? { license: String(rawLic || ""), license_kind: String(item.license_kind || "") }
    : classifyLicenseFallback(rawLic);
  const tags = Array.isArray(item.tags) ? item.tags.map((t) => String(t)) : [];
  const summary = String(item.summary || "");
  const cncf = String(item.cncf_status || "").toLowerCase();
  const lowUrl = url.toLowerCase();
  const archived =
    Boolean(item.gh_archived || item.archived) ||
    cncf === "archived" ||
    tags.some((t) => t.toUpperCase() === "[ARCHIVED]");
  const legacy = tags.some((t) => t.toUpperCase() === "[LEGACY]") || (effY > 0 && effY <= curYear - 6 && cncf !== "graduated" && cncf !== "incubating");

  return {
    title,
    url,
    category: catSlug,
    category_title: catTitle,
    dimension: dim,
    published_year: pubY || null,
    pushed_at: pushedYM || null,
    added_at: item.added_at ? String(item.added_at) : null,
    effective_year: effY || null,
    impact_stars: Number(item.stars || 0),
    gh_stars: item.gh_stars !== null && item.gh_stars !== undefined && Number.isFinite(Number(item.gh_stars)) ? Number(item.gh_stars) : null,
    license: license || null,
    license_kind: license_kind || null,
    cncf_status: cncf || null,
    archived,
    legacy,
    is_github: lowUrl.includes("github.com/"),
    is_official_docs: /(kubernetes\.io|learn\.microsoft\.com|cloud\.google\.com|docs\.aws\.amazon\.com|cncf\.io|opentelemetry\.io|cilium\.io|istio\.io)/i.test(lowUrl),
    is_sovereign_eu: tags.some((t) => t.toUpperCase() === "[SOVEREIGN-EU]"),
    is_video: lowUrl.includes("youtube.com/") || lowUrl.includes("youtu.be/"),
    is_spanish: tags.some((t) => t.toUpperCase() === "[SPANISH CONTENT]"),
    tags,
    summary,
    _hay: `${title} ${summary} ${catSlug} ${catTitle} ${dim} ${license} ${cncf} ${tags.join(" ")}`.toLowerCase(),
  };
}

function synthesizeFallbackCatalog(indexData, blueprintsData) {
  const curYear = new Date().getUTCFullYear();
  const freshMinYear = curYear - 2;
  const dims = Array.isArray(indexData.dimensions) ? indexData.dimensions : [];
  const bpsRaw = Array.isArray(blueprintsData?.blueprints) ? blueprintsData.blueprints : [];
  const blueprints = bpsRaw.map(normalizeBlueprintRow);
  const bpCountBySlug = new Map();
  blueprints.forEach((b) => {
    if (b.category_slug) bpCountBySlug.set(b.category_slug, (bpCountBySlug.get(b.category_slug) || 0) + 1);
  });

  const seenUrls = new Set();
  const resources = [];
  const categories = (indexData.categories || []).map((c) => {
    const slug = String(c.slug || "");
    const title = String(c.title || slug);
    const dim = String(c.dimension || "");
    for (const tr of c.top_resources || []) {
      const u = String(tr.url || "").trim().toLowerCase().replace(/\/+$/, "");
      if (!u || seenUrls.has(u)) continue;
      seenUrls.add(u);
      resources.push(normalizeCategoryResourceItem(tr, slug, title, dim, curYear));
    }
    return {
      slug,
      title,
      dimension: dim,
      url: c.url || `${SITE_BASE}/${slug}/`,
      resource_count: Number(c.resource_count || 0),
      fresh_count: Number(c.fresh_count ?? c.fresh_2025_2026_count ?? 0),
      blueprint_count: bpCountBySlug.get(slug) || 0,
    };
  });

  return {
    source: "api-index-fallback",
    meta: {
      current_year: curYear,
      fresh_min_year: freshMinYear,
      fresh_max_year: curYear,
      resource_count: Number(indexData.stats?.v2_total_resources || resources.length),
      blueprint_count: blueprints.length,
      video_count: 0,
      category_count: categories.length,
    },
    dimensions: dims,
    categories,
    resources,
    blueprints,
    raw_blueprints_payload: {
      okf_version: blueprintsData?.okf_version || "0.3",
      count: blueprints.length,
      blueprints,
    },
  };
}

async function fetchJsonSafe(url, fetchImpl, cacheTtl = 3600) {
  const resp = await fetchImpl(url, {
    cf: {
      cacheTtlByStatus: { "200-299": cacheTtl, "404": 15, "500-599": 0 },
      cacheEverything: true,
    },
  });
  if (!resp || !resp.ok) return { ok: false, status: resp ? resp.status : 0, data: null };
  return { ok: true, status: resp.status, data: await resp.json() };
}

export async function loadCatalogData(fetchImpl = fetch) {
  const now = Date.now();
  if (_catalogCache && _catalogCache.expiresAt > now) {
    return _catalogCache.data;
  }

  try {
    let exp = await fetchJsonSafe(EXPLORE_URL, fetchImpl, 3600);
    // Bypass any stale edge-cached 404 entry at most once per 60s bucket per isolate
    const retryBucket = Math.floor(now / 60_000);
    if (!exp.ok && exp.status === 404 && retryBucket !== _last404RetryBucket) {
      _last404RetryBucket = retryBucket;
      exp = await fetchJsonSafe(`${EXPLORE_URL}?t=${retryBucket}`, fetchImpl, 60);
    }
    if (exp.ok && exp.data && Array.isArray(exp.data.resources)) {
      const unpacked = unpackExplorePayload(exp.data);
      _catalogCache = { expiresAt: now + EXPLORE_MEM_TTL_MS, data: unpacked };
      return unpacked;
    }
  } catch {
    // Fall through to index.json + blueprints.json fallback
  }

  const [idxRes, bpRes] = await Promise.all([
    fetchJsonSafe(INDEX_URL, fetchImpl, 900),
    fetchJsonSafe(BLUEPRINTS_URL, fetchImpl, 900),
  ]);
  if (!idxRes.ok || !idxRes.data) {
    throw new Error("Unable to fetch Nubenetes static API indexes.");
  }
  const synthesized = synthesizeFallbackCatalog(idxRes.data, bpRes.ok ? bpRes.data : { blueprints: [] });
  _catalogCache = { expiresAt: now + FALLBACK_MEM_TTL_MS, data: synthesized };
  return synthesized;
}

async function loadCategoryJson(slug, fetchImpl = fetch) {
  const clean = String(slug || "").trim().replace(/^\/+|\/+$/g, "");
  if (!/^[a-z0-9_-]+$/i.test(clean)) return null;
  const now = Date.now();
  const hit = _catMemCache.get(clean);
  if (hit && hit.expiresAt > now) return hit.data;
  const res = await fetchJsonSafe(`${API_BASE}/categories/${encodeURIComponent(clean)}.json`, fetchImpl, 3600);
  if (!res.ok || !res.data) return null;
  if (_catMemCache.size >= MAX_CAT_CACHE_ENTRIES) {
    const oldestKey = _catMemCache.keys().next().value;
    if (oldestKey !== undefined) _catMemCache.delete(oldestKey);
  }
  _catMemCache.set(clean, { expiresAt: now + EXPLORE_MEM_TTL_MS, data: res.data });
  return res.data;
}

export function resetMcpCachesForTest() {
  _catalogCache = null;
  _last404RetryBucket = 0;
  _catMemCache.clear();
  _ipRateMap.clear();
}

function parseSimpleDsl(rawQuery) {
  const terms = [];
  const excluded = [];
  const ops = [];
  const clipped = String(rawQuery || "").slice(0, MAX_QUERY_LEN);
  const re = /(-)?(?:([a-z]+):(?:"([^"]+)"|(\S+))|"([^"]+)"|(\S+))/gi;
  const knownOps = new Set(["year", "y", "last", "pub", "published", "license", "lic", "cncf", "pushed", "stars", "impact", "archived", "type", "lang"]);
  let m;
  while ((m = re.exec(clipped)) !== null) {
    const neg = Boolean(m[1]);
    const ok = m[2];
    const ov = m[3] || m[4];
    const ph = m[5];
    const wd = m[6];
    if (ok && ov && knownOps.has(ok.toLowerCase())) {
      if (ops.length < MAX_DSL_TOKENS) {
        ops.push({ key: ok.toLowerCase(), val: ov.toLowerCase(), neg });
      }
    } else {
      const tok = String(ph || wd || "").trim().toLowerCase();
      if (tok) {
        if (neg && excluded.length < MAX_DSL_TOKENS) excluded.push(tok);
        else if (!neg && terms.length < MAX_DSL_TOKENS) terms.push(tok);
      }
    }
  }
  return { terms, excluded, ops };
}

function parseCompactNumber(raw) {
  const m = String(raw || "").trim().match(/^(\d+(?:\.\d+)?)([km])?$/i);
  if (!m) return null;
  let n = parseFloat(m[1]);
  if (m[2]?.toLowerCase() === "k") n *= 1000;
  if (m[2]?.toLowerCase() === "m") n *= 1_000_000;
  return Math.round(n);
}

function monthAgoIso(months, nowDate = new Date()) {
  const d = new Date(Date.UTC(nowDate.getUTCFullYear(), nowDate.getUTCMonth() - months, 1));
  return `${d.getUTCFullYear()}-${String(d.getUTCMonth() + 1).padStart(2, "0")}`;
}

export async function searchResources(args = {}, fetchImpl = fetch) {
  const data = await loadCatalogData(fetchImpl);
  const curYear = Number(data.meta?.current_year) || new Date().getUTCFullYear();
  let items = data.resources;

  const catArg = String(args.category || "").trim().toLowerCase();
  if (data.source !== "explore-index" && catArg && /^[a-z0-9_-]+$/.test(catArg)) {
    const catData = await loadCategoryJson(catArg, fetchImpl);
    if (catData && Array.isArray(catData.resources)) {
      items = catData.resources.map((it) =>
        normalizeCategoryResourceItem(it, catArg, String(catData.title || catArg), String(catData.dimension || ""), curYear)
      );
    }
  }

  const { terms, excluded, ops } = parseSimpleDsl(args.query || "");
  let minYear = args.min_year !== undefined && args.min_year !== null ? Number(args.min_year) : null;
  let maxYear = args.max_year !== undefined && args.max_year !== null ? Number(args.max_year) : null;
  let yearMode = String(args.year_mode || "effective").trim().toLowerCase();
  let activePushSince = String(args.active_push_since || "").trim();
  const addedSince = String(args.added_since || "").trim();
  let minGhStars = args.min_gh_stars !== undefined && args.min_gh_stars !== null ? Number(args.min_gh_stars) : null;
  let minImpact = args.min_impact !== undefined && args.min_impact !== null ? Number(args.min_impact) : null;
  let licTarget = String(args.license_kind || "any").trim().toLowerCase();
  let cncfTarget = String(args.cncf_status || "any").trim().toLowerCase();
  const dimTarget = String(args.dimension || "").trim().toLowerCase();
  let excludeArchived = args.exclude_archived !== undefined ? Boolean(args.exclude_archived) : true;
  let requireDocs = false;
  let requireSpanish = false;

  if (args.last_years !== undefined && args.last_years !== null) {
    const nYrs = Math.max(0, parseInt(args.last_years, 10) || 0);
    if (minYear === null) minYear = curYear - nYrs;
    if (maxYear === null) maxYear = curYear;
  }

  for (const op of ops) {
    const { key, val, neg } = op;
    if ((key === "year" || key === "y" || key === "last" || key === "pub" || key === "published") && !neg) {
      if (key === "pub" || key === "published") yearMode = "published";
      if (val === "this" || val === "current" || val === "0y") {
        if (minYear === null) minYear = curYear;
        if (maxYear === null) maxYear = curYear;
      } else if (/^\d{1,2}y$/.test(val)) {
        const nYrs = parseInt(val.slice(0, -1), 10);
        if (minYear === null) minYear = curYear - nYrs;
        if (maxYear === null) maxYear = curYear;
      } else if (val.includes("..")) {
        const [a, b] = val.split("..", 2);
        if (/^\d{4}$/.test(a) && minYear === null) minYear = parseInt(a, 10);
        if (/^\d{4}$/.test(b) && maxYear === null) maxYear = parseInt(b, 10);
      } else if (/^\d{4}[-–]\d{4}$/.test(val)) {
        const [a, b] = val.split(/[-–]/, 2).map((x) => parseInt(x, 10));
        if (minYear === null) minYear = Math.min(a, b);
        if (maxYear === null) maxYear = Math.max(a, b);
      } else if (val.startsWith(">=") && /^\d{4}$/.test(val.slice(2)) && minYear === null) {
        minYear = parseInt(val.slice(2), 10);
      } else if (val.startsWith("<=") && /^\d{4}$/.test(val.slice(2)) && maxYear === null) {
        maxYear = parseInt(val.slice(2), 10);
      } else if (/^\d{4}$/.test(val) && minYear === null && maxYear === null) {
        minYear = parseInt(val, 10);
        maxYear = minYear;
      }
    } else if (key === "pushed" && !neg && !activePushSince) {
      const pm = val.match(/^(\d{1,3})m$/);
      if (pm) activePushSince = monthAgoIso(parseInt(pm[1], 10));
      else if (/^\d{4}-\d{2}/.test(val)) activePushSince = val.slice(0, 7);
    } else if (key === "stars" && !neg && minGhStars === null) {
      const rawN = val.replace(/^>=?/, "");
      const parsed = parseCompactNumber(rawN);
      if (parsed !== null) minGhStars = parsed;
    } else if (key === "impact" && !neg && minImpact === null) {
      const parsed = parseInt(val.replace(/^>=?/, ""), 10);
      if (Number.isFinite(parsed)) minImpact = parsed;
    } else if ((key === "license" || key === "lic") && !neg && licTarget === "any") {
      licTarget = val;
    } else if ((key === "license" || key === "lic") && neg) {
      excluded.push(val);
    } else if (key === "cncf" && !neg && cncfTarget === "any") {
      cncfTarget = val;
    } else if (key === "archived" && !neg) {
      excludeArchived = val === "false" || val === "0" || val === "no";
    } else if (key === "type" && !neg && (val === "docs" || val === "official")) {
      requireDocs = true;
    } else if (key === "lang" && !neg && val === "es") {
      requireSpanish = true;
    }
  }

  const sortBy = String(args.sort_by || "impact").trim().toLowerCase();
  const limit = Math.max(1, Math.min(100, parseInt(args.limit || 15, 10) || 15));

  const matches = [];
  for (const it of items) {
    if (excludeArchived && it.archived) continue;
    if (requireDocs && !it.is_official_docs) continue;
    if (requireSpanish && !it.is_spanish) continue;
    if (dimTarget && !String(it.dimension || "").toLowerCase().includes(dimTarget)) continue;
    if (catArg && it.category.toLowerCase() !== catArg && !it.category.toLowerCase().includes(catArg)) continue;
    if (licTarget && licTarget !== "any") {
      if (licTarget === "permissive" || licTarget === "restrictive" || licTarget === "copyleft") {
        if (it.license_kind !== licTarget) continue;
      } else if (!it.license || !it.license.toLowerCase().includes(licTarget)) {
        continue;
      }
    }
    if (cncfTarget && cncfTarget !== "any") {
      if (cncfTarget === "true" || cncfTarget === "yes") {
        if (!it.cncf_status) continue;
      } else if (it.cncf_status !== cncfTarget) {
        continue;
      }
    }
    if (minYear !== null || maxYear !== null) {
      let ey = 0;
      if (yearMode === "published") ey = it.published_year || 0;
      else if (yearMode === "pushed") ey = extractYearInt(it.pushed_at);
      else ey = it.effective_year || 0;
      if (minYear !== null && ey < minYear) continue;
      if (maxYear !== null && (!ey || ey > maxYear)) continue;
    }
    if (activePushSince && (!it.pushed_at || it.pushed_at < activePushSince)) continue;
    if (addedSince && (!it.added_at || it.added_at < addedSince)) continue;
    if (minGhStars !== null && (it.gh_stars === null || it.gh_stars < minGhStars)) continue;
    if (minImpact !== null && it.impact_stars < minImpact) continue;
    if (terms.some((t) => !it._hay.includes(t))) continue;
    if (excluded.some((ex) => it._hay.includes(ex))) continue;
    matches.push(it);
  }

  matches.sort((a, b) => {
    if (sortBy === "newest") {
      return ((b.published_year || 0) - (a.published_year || 0)) || ((b.effective_year || 0) - (a.effective_year || 0)) || (b.impact_stars - a.impact_stars);
    }
    if (sortBy === "pushed") {
      return String(b.pushed_at || "").localeCompare(String(a.pushed_at || "")) || ((b.gh_stars ?? -1) - (a.gh_stars ?? -1)) || (b.impact_stars - a.impact_stars);
    }
    if (sortBy === "added") {
      return String(b.added_at || "").localeCompare(String(a.added_at || "")) || ((b.effective_year || 0) - (a.effective_year || 0));
    }
    if (sortBy === "stars") {
      return ((b.gh_stars ?? -1) - (a.gh_stars ?? -1)) || (b.impact_stars - a.impact_stars) || ((b.effective_year || 0) - (a.effective_year || 0));
    }
    return (b.impact_stars - a.impact_stars) || ((b.gh_stars ?? -1) - (a.gh_stars ?? -1)) || ((b.effective_year || 0) - (a.effective_year || 0));
  });

  return {
    source: data.source,
    total_matches: matches.length,
    returned: Math.min(matches.length, limit),
    sort_by: sortBy,
    year_mode: yearMode,
    results: matches.slice(0, limit).map(stripPrivate),
  };
}

export async function searchBlueprints(args = {}, fetchImpl = fetch) {
  const data = await loadCatalogData(fetchImpl);
  const qToks = String(args.query || "").slice(0, MAX_QUERY_LEN).toLowerCase().split(/\s+/).filter(Boolean).slice(0, MAX_DSL_TOKENS);
  const trackFilter = args.track !== undefined && args.track !== null ? parseInt(args.track, 10) : null;
  const catLow = String(args.category || "").trim().toLowerCase();
  const cloudLow = String(args.cloud || "").trim().toLowerCase();
  const roleLow = String(args.role || "").trim().toLowerCase();
  const sortBy = String(args.sort_by || "track").trim().toLowerCase();
  const limit = Math.max(1, Math.min(100, parseInt(args.limit || 15, 10) || 15));

  const hits = data.blueprints.filter((bp) => {
    if (trackFilter !== null && Number.isFinite(trackFilter) && bp.track_number !== trackFilter) return false;
    if (catLow && bp.category_slug.toLowerCase() !== catLow) return false;
    if (cloudLow && !bp.clouds.some((c) => String(c).toLowerCase().includes(cloudLow))) return false;
    if (roleLow && !bp.roles.some((r) => String(r).toLowerCase().includes(roleLow))) return false;
    if (qToks.length) {
      const blob = `${bp.title} ${bp.summary} ${bp.track_title} ${bp.category_title} ${bp.badge}`.toLowerCase();
      if (qToks.some((t) => !blob.includes(t))) return false;
    }
    return true;
  });

  if (sortBy === "title") {
    hits.sort((a, b) => a.title.localeCompare(b.title));
  } else if (sortBy === "recent") {
    hits.reverse();
  }

  return {
    source: data.source,
    total_matches: hits.length,
    returned: Math.min(hits.length, limit),
    results: hits.slice(0, limit),
  };
}

export async function getCategoryHub(args = {}, fetchImpl = fetch) {
  const cleanSlug = String(args.slug || "").trim().replace(/^\/+|\/+$/g, "");
  if (!/^[a-z0-9_-]+$/i.test(cleanSlug)) {
    throw new Error(`Invalid category slug: ${cleanSlug}`);
  }
  const [catData, bpRes] = await Promise.all([
    loadCategoryJson(cleanSlug, fetchImpl),
    searchBlueprints({ category: cleanSlug, limit: 25 }, fetchImpl),
  ]);
  if (!catData) {
    throw new Error(`Category hub not found: ${cleanSlug}`);
  }
  return {
    slug: cleanSlug,
    title: catData.title,
    dimension: catData.dimension,
    url: catData.url || `${SITE_BASE}/${cleanSlug}/`,
    resource_count: catData.resource_count,
    fresh_count: catData.fresh_count ?? catData.fresh_2025_2026_count ?? 0,
    top_tags: catData.top_tags || [],
    blueprints: bpRes.results,
    top_resources: (catData.resources || []).slice(0, 15),
  };
}

export async function listCategories(args = {}, fetchImpl = fetch) {
  const data = await loadCatalogData(fetchImpl);
  const dimLow = String(args.dimension || "").slice(0, MAX_TOOL_NAME_LEN).trim().toLowerCase();
  const qLow = String(args.query || "").slice(0, MAX_QUERY_LEN).trim().toLowerCase();
  const limit = Math.max(1, Math.min(300, parseInt(args.limit || 200, 10) || 200));

  const matches = data.categories.filter((c) => {
    if (dimLow && !c.dimension.toLowerCase().includes(dimLow)) return false;
    if (qLow && !`${c.slug} ${c.title} ${c.dimension}`.toLowerCase().includes(qLow)) return false;
    return true;
  });

  return {
    source: data.source,
    total_categories: matches.length,
    returned: Math.min(matches.length, limit),
    dimensions: data.dimensions,
    categories: matches.slice(0, limit),
  };
}

function escapeRegExp(s) {
  return String(s).replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

function compareTuples(a, b) {
  for (let i = 0; i < a.length; i += 1) {
    if (a[i] !== b[i]) return a[i] - b[i];
  }
  return 0;
}

const KNOWN_GOV_PROJECTS = [
  { aliases: ["terraform", "hashicorp/terraform"], title: "Terraform", canonical_url: "https://github.com/hashicorp/terraform", category: "terraform", license: "BSL-1.1", license_kind: "restrictive", cncf_status: null, permissive_alternatives: ["OpenTofu", "Pulumi", "Crossplane"] },
  { aliases: ["vault", "hashicorp/vault"], title: "HashiCorp Vault", canonical_url: "https://github.com/hashicorp/vault", category: "securityascode", license: "BSL-1.1", license_kind: "restrictive", cncf_status: null, permissive_alternatives: ["OpenBao", "External Secrets Operator"] },
  { aliases: ["consul", "hashicorp/consul"], title: "HashiCorp Consul", canonical_url: "https://github.com/hashicorp/consul", category: "servicemesh", license: "BSL-1.1", license_kind: "restrictive", cncf_status: null, permissive_alternatives: ["Cilium", "Istio", "etcd"] },
  { aliases: ["nomad", "hashicorp/nomad"], title: "HashiCorp Nomad", canonical_url: "https://github.com/hashicorp/nomad", category: "kubernetes-alternatives", license: "BSL-1.1", license_kind: "restrictive", cncf_status: null, permissive_alternatives: ["Kubernetes", "k3s"] },
  { aliases: ["packer", "hashicorp/packer"], title: "HashiCorp Packer", canonical_url: "https://github.com/hashicorp/packer", category: "iac", license: "BSL-1.1", license_kind: "restrictive", cncf_status: null, permissive_alternatives: ["mkosi", "bootc"] },
  { aliases: ["boundary", "hashicorp/boundary"], title: "HashiCorp Boundary", canonical_url: "https://github.com/hashicorp/boundary", category: "securityascode", license: "BSL-1.1", license_kind: "restrictive", cncf_status: null, permissive_alternatives: ["NetBird", "Tailscale"] },
  { aliases: ["redis", "redis/redis"], title: "Redis", canonical_url: "https://github.com/redis/redis", category: "caching", license: "AGPL-3.0 / RSALv2 / SSPLv1", license_kind: "restrictive", cncf_status: null, permissive_alternatives: ["Valkey", "Dragonfly"] },
  { aliases: ["mongodb", "mongo", "mongodb/mongo"], title: "MongoDB", canonical_url: "https://github.com/mongodb/mongo", category: "nosql", license: "SSPL-1.0", license_kind: "restrictive", cncf_status: null, permissive_alternatives: ["FerretDB", "PostgreSQL"] },
  { aliases: ["elasticsearch", "elastic/elasticsearch"], title: "Elasticsearch", canonical_url: "https://github.com/elastic/elasticsearch", category: "monitoring", license: "ELv2 / SSPL-1.0 / AGPL-3.0", license_kind: "restrictive", cncf_status: null, permissive_alternatives: ["OpenSearch", "VictoriaLogs"] },
  { aliases: ["kibana", "elastic/kibana"], title: "Kibana", canonical_url: "https://github.com/elastic/kibana", category: "monitoring", license: "ELv2 / SSPL-1.0 / AGPL-3.0", license_kind: "restrictive", cncf_status: null, permissive_alternatives: ["OpenSearch Dashboards", "Perses"] },
  { aliases: ["minio", "minio/minio"], title: "MinIO", canonical_url: "https://github.com/minio/minio", category: "kubernetes-storage", license: "AGPL-3.0", license_kind: "restrictive", cncf_status: null, permissive_alternatives: ["Rook-Ceph", "SeaweedFS", "Garage"] },
  { aliases: ["grafana", "grafana/grafana"], title: "Grafana", canonical_url: "https://github.com/grafana/grafana", category: "grafana", license: "AGPL-3.0", license_kind: "restrictive", cncf_status: null, permissive_alternatives: ["Perses"] },
  { aliases: ["loki", "grafana/loki"], title: "Grafana Loki", canonical_url: "https://github.com/grafana/loki", category: "grafana", license: "AGPL-3.0", license_kind: "restrictive", cncf_status: null, permissive_alternatives: ["VictoriaLogs", "OpenSearch"] },
  { aliases: ["tempo", "grafana/tempo"], title: "Grafana Tempo", canonical_url: "https://github.com/grafana/tempo", category: "grafana", license: "AGPL-3.0", license_kind: "restrictive", cncf_status: null, permissive_alternatives: ["Jaeger", "OpenTelemetry"] },
  { aliases: ["mimir", "grafana/mimir"], title: "Grafana Mimir", canonical_url: "https://github.com/grafana/mimir", category: "grafana", license: "AGPL-3.0", license_kind: "restrictive", cncf_status: null, permissive_alternatives: ["Thanos", "VictoriaMetrics"] },
  { aliases: ["cilium", "cilium/cilium"], title: "Cilium", canonical_url: "https://github.com/cilium/cilium", category: "kubernetes-networking", license: "Apache-2.0", license_kind: "permissive", cncf_status: "graduated", permissive_alternatives: [] },
  { aliases: ["argocd", "argo-cd", "argoproj/argo-cd"], title: "Argo CD", canonical_url: "https://github.com/argoproj/argo-cd", category: "argo", license: "Apache-2.0", license_kind: "permissive", cncf_status: "graduated", permissive_alternatives: [] },
  { aliases: ["prometheus", "prometheus/prometheus"], title: "Prometheus", canonical_url: "https://github.com/prometheus/prometheus", category: "prometheus", license: "Apache-2.0", license_kind: "permissive", cncf_status: "graduated", permissive_alternatives: [] },
  { aliases: ["kubernetes", "k8s", "kubernetes/kubernetes"], title: "Kubernetes", canonical_url: "https://github.com/kubernetes/kubernetes", category: "kubernetes", license: "Apache-2.0", license_kind: "permissive", cncf_status: "graduated", permissive_alternatives: [] },
  { aliases: ["istio", "istio/istio"], title: "Istio", canonical_url: "https://github.com/istio/istio", category: "istio", license: "Apache-2.0", license_kind: "permissive", cncf_status: "graduated", permissive_alternatives: [] },
  { aliases: ["envoy", "envoyproxy/envoy"], title: "Envoy", canonical_url: "https://github.com/envoyproxy/envoy", category: "servicemesh", license: "Apache-2.0", license_kind: "permissive", cncf_status: "graduated", permissive_alternatives: [] },
  { aliases: ["helm", "helm/helm"], title: "Helm", canonical_url: "https://github.com/helm/helm", category: "helm", license: "Apache-2.0", license_kind: "permissive", cncf_status: "graduated", permissive_alternatives: [] },
  { aliases: ["flux", "flux2", "fluxcd/flux2"], title: "Flux", canonical_url: "https://github.com/fluxcd/flux2", category: "flux", license: "Apache-2.0", license_kind: "permissive", cncf_status: "graduated", permissive_alternatives: [] },
  { aliases: ["kubevirt", "kubevirt/kubevirt"], title: "KubeVirt", canonical_url: "https://github.com/kubevirt/kubevirt", category: "vmware-exit-virtualization", license: "Apache-2.0", license_kind: "permissive", cncf_status: "graduated", permissive_alternatives: [] },
  { aliases: ["opentelemetry", "otel"], title: "OpenTelemetry", canonical_url: "https://github.com/open-telemetry", category: "monitoring", license: "Apache-2.0", license_kind: "permissive", cncf_status: "incubating", permissive_alternatives: [] },
  { aliases: ["opentofu", "opentofu/opentofu"], title: "OpenTofu", canonical_url: "https://github.com/opentofu/opentofu", category: "iac", license: "MPL-2.0", license_kind: "permissive", cncf_status: "sandbox", permissive_alternatives: [] },
  { aliases: ["valkey", "valkey-io/valkey"], title: "Valkey", canonical_url: "https://github.com/valkey-io/valkey", category: "caching", license: "BSD-3-Clause", license_kind: "permissive", cncf_status: null, permissive_alternatives: [] },
  { aliases: ["openbao", "openbao/openbao"], title: "OpenBao", canonical_url: "https://github.com/openbao/openbao", category: "securityascode", license: "MPL-2.0", license_kind: "permissive", cncf_status: null, permissive_alternatives: [] },
  { aliases: ["crossplane", "crossplane/crossplane"], title: "Crossplane", canonical_url: "https://github.com/crossplane/crossplane", category: "crossplane", license: "Apache-2.0", license_kind: "permissive", cncf_status: "graduated", permissive_alternatives: [] },
  { aliases: ["kyverno", "kyverno/kyverno"], title: "Kyverno", canonical_url: "https://github.com/kyverno/kyverno", category: "securityascode", license: "Apache-2.0", license_kind: "permissive", cncf_status: "graduated", permissive_alternatives: [] },
  { aliases: ["falco", "falcosecurity/falco"], title: "Falco", canonical_url: "https://github.com/falcosecurity/falco", category: "kubernetes-security", license: "Apache-2.0", license_kind: "permissive", cncf_status: "graduated", permissive_alternatives: [] },
  { aliases: ["keda", "kedacore/keda"], title: "KEDA", canonical_url: "https://github.com/kedacore/keda", category: "kubernetes-autoscaling", license: "Apache-2.0", license_kind: "permissive", cncf_status: "graduated", permissive_alternatives: [] },
  { aliases: ["cert-manager", "cert-manager/cert-manager"], title: "cert-manager", canonical_url: "https://github.com/cert-manager/cert-manager", category: "kubernetes-security", license: "Apache-2.0", license_kind: "permissive", cncf_status: "graduated", permissive_alternatives: [] },
  { aliases: ["harbor", "goharbor/harbor"], title: "Harbor", canonical_url: "https://github.com/goharbor/harbor", category: "registries", license: "Apache-2.0", license_kind: "permissive", cncf_status: "graduated", permissive_alternatives: [] },
  { aliases: ["backstage", "backstage/backstage"], title: "Backstage", canonical_url: "https://github.com/backstage/backstage", category: "developerportals", license: "Apache-2.0", license_kind: "permissive", cncf_status: "incubating", permissive_alternatives: [] },
  { aliases: ["dapr", "dapr/dapr"], title: "Dapr", canonical_url: "https://github.com/dapr/dapr", category: "servicemesh", license: "Apache-2.0", license_kind: "permissive", cncf_status: "graduated", permissive_alternatives: [] },
];

const KNOWN_PROJECT_GOVERNANCE = Object.create(null);
for (const entry of KNOWN_GOV_PROJECTS) {
  for (const alias of entry.aliases) {
    KNOWN_PROJECT_GOVERNANCE[alias] = entry;
  }
}

export async function auditStackGovernance(args = {}, fetchImpl = fetch) {
  const tools = Array.isArray(args.tools) ? args.tools : [];
  if (tools.length > MAX_AUDIT_TOOLS) {
    const err = new Error(`Maximum ${MAX_AUDIT_TOOLS} tools per audit_stack_governance call`);
    err.code = -32602;
    throw err;
  }
  const data = await loadCatalogData(fetchImpl);
  const items = data.resources;
  const report = [];

  for (const rawTool of tools) {
    const needle = String(rawTool || "").slice(0, MAX_TOOL_NAME_LEN).trim().toLowerCase();
    if (!needle) continue;
    const gov = KNOWN_PROJECT_GOVERNANCE[needle] || KNOWN_PROJECT_GOVERNANCE[needle.replace(/_/g, "-")] || null;
    const govPrefix = gov ? gov.canonical_url.toLowerCase() : "";
    const isPathQuery = needle.includes("/");
    const wbRe = isPathQuery ? null : new RegExp(`\\b${escapeRegExp(needle)}\\b`, "i");
    const prefixRe = isPathQuery ? null : new RegExp(`^${escapeRegExp(needle)}(?:\\s*[:\\-–—(]|$)`, "i");
    const prepRe = isPathQuery ? null : new RegExp(`\\b(?:for|with|on|in|using)\\s+${escapeRegExp(needle)}\\b`, "i");

    const scored = [];
    const matchesGovUrl = (u) => Boolean(govPrefix && (u === govPrefix || u.startsWith(`${govPrefix}/`) || u.startsWith(`${govPrefix}?`) || u.startsWith(`${govPrefix}#`)));
    for (const it of items) {
      const urlLow = it.url.toLowerCase().replace(/\/+$/, "");
      if (matchesGovUrl(urlLow)) {
        const m = urlLow.match(GH_ROOT_RE);
        const isRoot = Boolean(m && !(m[3] || "").replace(/^\/+|\/+$/g, ""));
        scored.push({ key: [-1, isRoot ? -1 : 0, -it.impact_stars, -(it.gh_stars ?? -1)], it });
        continue;
      }
      if (isPathQuery) {
        if (!urlLow.includes(needle)) continue;
        const m = urlLow.match(GH_ROOT_RE);
        const isRoot = Boolean(m && !(m[3] || "").replace(/^\/+|\/+$/g, ""));
        scored.push({ key: [isRoot ? 0 : 1, isRoot ? -1 : 0, -it.impact_stars, -(it.gh_stars ?? -1)], it });
        continue;
      }

      const cleanTitle = it.title.replace(/[🌟⭐]/g, "").trim().toLowerCase();
      const m = urlLow.match(GH_ROOT_RE);
      const owner = m ? m[1].toLowerCase() : "";
      const repo = m ? m[2].toLowerCase().replace(/\.git$/, "") : "";
      const rest = m ? (m[3] || "").replace(/^\/+|\/+$/g, "") : "";
      const isRoot = Boolean(m && !rest);

      const titleHit = wbRe.test(cleanTitle);
      const urlHit = wbRe.test(urlLow);
      const repoNormEq = isRoot && repo.replace(/-/g, "") === needle.replace(/-/g, "");
      if (!titleHit && !urlHit && !repoNormEq) continue;

      let tier = 4;
      if (repo === needle && owner === needle) tier = 0;
      else if (repoNormEq) tier = 1;
      else if (cleanTitle === needle || prefixRe.test(cleanTitle)) tier = 2;
      else if (titleHit && !prepRe.test(cleanTitle)) tier = 3;

      scored.push({ key: [tier, isRoot ? -1 : 0, -it.impact_stars, -(it.gh_stars ?? -1)], it });
    }

    if (!scored.length && !gov) {
      report.push({ query: rawTool, status: "not_found" });
      continue;
    }

    scored.sort((a, b) => compareTuples(a.key, b.key));
    const best = scored.length ? scored[0].it : null;
    const bestUrlClean = best ? best.url.toLowerCase().replace(/\/+$/, "") : "";
    const matchedCanonical = Boolean(best && matchesGovUrl(bestUrlClean));

    let matchedTitle;
    let url;
    let category;
    let license;
    let licenseKind;
    let cncfStatus;
    let archived;
    let legacy;
    let pushedAt;
    let ghStars;

    if (gov && !matchedCanonical) {
      matchedTitle = gov.title;
      url = gov.canonical_url;
      category = gov.category;
      license = gov.license;
      licenseKind = gov.license_kind;
      cncfStatus = gov.cncf_status;
      archived = false;
      legacy = false;
      pushedAt = null;
      ghStars = null;
    } else if (gov && matchedCanonical) {
      matchedTitle = best.title;
      url = /\/(releases|pull|issues|discussions)\//i.test(best.url) ? gov.canonical_url : best.url;
      category = best.category;
      license = best.license || gov.license;
      licenseKind = best.license_kind || gov.license_kind;
      cncfStatus = best.cncf_status || gov.cncf_status;
      archived = best.archived;
      legacy = best.legacy;
      pushedAt = best.pushed_at;
      ghStars = best.gh_stars;
    } else {
      matchedTitle = best.title;
      url = best.url;
      category = best.category;
      license = best.license;
      licenseKind = best.license_kind;
      cncfStatus = best.cncf_status;
      archived = best.archived;
      legacy = best.legacy;
      pushedAt = best.pushed_at;
      ghStars = best.gh_stars;
    }

    const risks = [];
    if (archived) risks.push("archived_upstream");
    if (licenseKind === "restrictive") risks.push("restrictive_license");
    if (legacy) risks.push("legacy_or_stale");
    const entry = {
      query: rawTool,
      status: risks.length ? "flagged" : "ok",
      risks,
      matched_title: matchedTitle,
      url,
      category,
      license,
      license_kind: licenseKind,
      cncf_status: cncfStatus,
      archived,
      pushed_at: pushedAt,
      gh_stars: ghStars,
    };
    if (gov && gov.permissive_alternatives && gov.permissive_alternatives.length) {
      entry.permissive_alternatives = gov.permissive_alternatives;
    }
    report.push(entry);
  }

  return { source: data.source, audited: report.length, results: report };
}

const RO_ANNOTATIONS = (title) => ({
  title,
  readOnlyHint: true,
  destructiveHint: false,
  idempotentHint: true,
  openWorldHint: false,
});

export const MCP_TOOLS = [
  {
    name: "search_resources",
    description:
      "Search Nubenetes V2 curated Cloud Native, Kubernetes, AI/MCP, Sovereign Cloud, and DevOps resources with arbitrary year ranges, rolling horizons (last_years), GitHub push recency, SPDX license filters, CNCF maturity, stars, and Query DSL operators.",
    annotations: RO_ANNOTATIONS("Search Curated Resources"),
    inputSchema: {
      type: "object",
      properties: {
        query: { type: "string", maxLength: 400, description: "Free text and/or DSL operators (e.g. 'cilium last:3y license:permissive -bsl', 'year:2021-2024', 'pub:2020-2022')" },
        min_year: { type: "integer" },
        max_year: { type: "integer" },
        last_years: { type: "integer", description: "Shortcut rolling horizon in years (e.g. 1, 2, 3, 4)" },
        year_mode: { type: "string", enum: ["effective", "published", "pushed"], default: "effective" },
        active_push_since: { type: "string", description: "YYYY-MM cutoff for GitHub push activity" },
        added_since: { type: "string", description: "YYYY-MM or YYYY-MM-DD cutoff for discovery date" },
        min_gh_stars: { type: "integer" },
        min_impact: { type: "integer", minimum: 1, maximum: 5 },
        license_kind: { type: "string", enum: ["any", "permissive", "restrictive", "copyleft"] },
        cncf_status: { type: "string", enum: ["any", "graduated", "incubating", "sandbox"] },
        dimension: { type: "string" },
        category: { type: "string" },
        exclude_archived: { type: "boolean", default: true },
        sort_by: { type: "string", enum: ["impact", "newest", "pushed", "added", "stars"], default: "impact" },
        limit: { type: "integer", default: 15, maximum: 100 },
      },
    },
  },
  {
    name: "search_blueprints",
    description: "Search Nubenetes original dark-slate vector SVG Architecture Blueprints by topic, track (1-8), category hub, cloud, or role.",
    annotations: RO_ANNOTATIONS("Search Architecture Blueprints"),
    inputSchema: {
      type: "object",
      properties: {
        query: { type: "string", maxLength: 400 },
        track: { type: "integer", minimum: 1, maximum: 8 },
        category: { type: "string" },
        cloud: { type: "string" },
        role: { type: "string" },
        sort_by: { type: "string", enum: ["track", "recent", "title"], default: "track" },
        limit: { type: "integer", default: 15, maximum: 100 },
      },
    },
  },
  {
    name: "get_category_hub",
    description: "Fetch full metadata, blueprints, and top ranked resources for a Nubenetes V2 category slug.",
    annotations: RO_ANNOTATIONS("Get Category Hub"),
    inputSchema: {
      type: "object",
      properties: {
        slug: { type: "string", description: "Category slug, e.g. 'kubernetes', 'ai-agents-mcp', 'finops'" },
      },
      required: ["slug"],
    },
  },
  {
    name: "audit_stack_governance",
    description: "Audit a list of infrastructure or AI tools against Nubenetes metadata for restrictive licenses (BSL/SSPL/AGPL), archived GitHub repos, stale push dates, and CNCF maturity.",
    annotations: RO_ANNOTATIONS("Audit Stack Governance"),
    inputSchema: {
      type: "object",
      properties: {
        tools: { type: "array", maxItems: 25, items: { type: "string", maxLength: 120 } },
      },
      required: ["tools"],
    },
  },
  {
    name: "list_categories",
    description: "List Nubenetes V2 dimensions and category hubs with resource, freshness, and blueprint counts.",
    annotations: RO_ANNOTATIONS("List Category Hubs"),
    inputSchema: {
      type: "object",
      properties: {
        dimension: { type: "string", maxLength: 120 },
        query: { type: "string", maxLength: 400 },
        limit: { type: "integer", default: 200, maximum: 300 },
      },
    },
  },
];

export const MCP_RESOURCES = [
  {
    uri: "nubenetes://portal/overview",
    name: "Portal Overview & Stats",
    description: "Nubenetes V2 catalog metadata, dimensions, Fresh rolling window, and public API endpoints.",
    mimeType: "application/json",
  },
  {
    uri: "nubenetes://portal/blueprints",
    name: "Architecture Blueprints Catalog",
    description: "Structured catalog of all original Nubenetes SVG Architecture Blueprints.",
    mimeType: "application/json",
  },
  {
    uri: "nubenetes://portal/llms.txt",
    name: "Curated Flagship Index (llms.txt)",
    description: "Nubenetes V2 flagship Markdown index for AI coding agents.",
    mimeType: "text/markdown",
  },
];

export const MCP_PROMPTS = [
  {
    name: "recommend-cloud-native-stack",
    description: "Recommend a verified Cloud Native / AI architecture using Nubenetes V2 tools, licenses, and SVG blueprints.",
    arguments: [
      { name: "use_case", description: "Target architecture or problem statement", required: true },
      { name: "last_years", description: "Optional rolling year horizon (e.g. 1, 2, 3, 4)", required: false },
      { name: "license_policy", description: "Optional license requirement (permissive, any)", required: false },
    ],
  },
  {
    name: "audit-bill-of-materials",
    description: "Audit a comma-separated list of tools for BSL/SSPL/AGPL license shifts, archived GitHub repos, and CNCF maturity.",
    arguments: [
      { name: "tools", description: "Comma-separated tool names, e.g. cilium,terraform,redis,argocd", required: true },
    ],
  },
];

export function buildDiscoveryManifest(mcpUrl = DEFAULT_MCP_PUBLIC_URL) {
  return {
    schema_version: "1.0",
    name: SERVER_NAME,
    version: SERVER_VERSION,
    description:
      "Public, zero-auth, read-only Nubenetes V2 Streamable HTTP MCP server (€0.00 runtime cost) for Cloud Native, Kubernetes, AI/MCP, Sovereign Cloud, SPDX license auditing, and original SVG Architecture Blueprints.",
    homepage: `${SITE_BASE}/mcp/`,
    documentation: `${SITE_BASE}/llms.txt`,
    transport: "streamable-http",
    url: mcpUrl,
    auth: { type: "none" },
    cost: "free",
    protocol_versions: SUPPORTED_PROTOCOLS,
    capabilities: {
      tools: MCP_TOOLS.map((t) => t.name),
      resources: MCP_RESOURCES.map((r) => r.uri),
      prompts: MCP_PROMPTS.map((p) => p.name),
    },
    endpoints: {
      mcp: mcpUrl,
      legacy_alias: `${mcpUrl.replace(/\/mcp$/, "")}/api/advisor/mcp`,
      explore_index: EXPLORE_URL,
      api_index: INDEX_URL,
      blueprints: BLUEPRINTS_URL,
      llms_txt: LLMS_TXT_URL,
    },
  };
}

export async function handleMcpRpcMessage(msg, fetchImpl = fetch) {
  if (!msg || typeof msg !== "object" || Array.isArray(msg)) {
    return { jsonrpc: "2.0", id: null, error: { code: -32600, message: "Invalid Request" } };
  }

  const method = String(msg.method || "");
  const isNotification = msg.id === undefined || method.startsWith("notifications/");
  if (isNotification) return null;

  const id = msg.id ?? null;
  const params = msg.params && typeof msg.params === "object" ? msg.params : {};

  if (method === "ping") {
    return { jsonrpc: "2.0", id, result: {} };
  }

  if (method === "initialize") {
    const requested = String(params.protocolVersion || "");
    const negotiated = SUPPORTED_PROTOCOLS.includes(requested) ? requested : DEFAULT_PROTOCOL;
    return {
      jsonrpc: "2.0",
      id,
      result: {
        protocolVersion: negotiated,
        serverInfo: { name: SERVER_NAME, version: SERVER_VERSION },
        capabilities: {
          tools: { listChanged: false },
          resources: { listChanged: false },
          prompts: { listChanged: false },
        },
        instructions:
          "Read-only Nubenetes V2 MCP server (€0.00, no auth). Use search_resources (supports last_years, min_year/max_year, year_mode effective|published|pushed, and DSL like 'last:3y year:2021-2024 license:permissive cncf:graduated -bsl'), search_blueprints, get_category_hub, audit_stack_governance, and list_categories.",
      },
    };
  }

  if (method === "tools/list") {
    return { jsonrpc: "2.0", id, result: { tools: MCP_TOOLS } };
  }

  if (method === "tools/call") {
    const name = String(params.name || "");
    const args = params.arguments && typeof params.arguments === "object" ? params.arguments : {};
    try {
      let payload;
      if (name === "search_resources") {
        payload = await searchResources(args, fetchImpl);
      } else if (name === "search_blueprints") {
        payload = await searchBlueprints(args, fetchImpl);
      } else if (name === "get_category_hub") {
        payload = await getCategoryHub(args, fetchImpl);
      } else if (name === "audit_stack_governance") {
        payload = await auditStackGovernance(args, fetchImpl);
      } else if (name === "list_categories") {
        payload = await listCategories(args, fetchImpl);
      } else if (name === "search_nubenetes_v2") {
        payload = await searchResources({ query: args.query || "", category: args.slug || "", limit: args.limit || 12 }, fetchImpl);
      } else if (name === "list_nubenetes_blueprints") {
        payload = await searchBlueprints({ query: args.query || "", limit: args.limit || 10 }, fetchImpl);
      } else {
        return { jsonrpc: "2.0", id, error: { code: -32601, message: `Unknown tool: ${name}` } };
      }
      return {
        jsonrpc: "2.0",
        id,
        result: {
          content: [{ type: "text", text: JSON.stringify(payload, null, 2) }],
          isError: false,
        },
      };
    } catch (exc) {
      if (exc?.code === -32602) {
        return { jsonrpc: "2.0", id, error: { code: -32602, message: String(exc.message) } };
      }
      return {
        jsonrpc: "2.0",
        id,
        result: {
          content: [{ type: "text", text: `Error: ${exc?.message || String(exc)}` }],
          isError: true,
        },
      };
    }
  }

  if (method === "resources/list") {
    return { jsonrpc: "2.0", id, result: { resources: MCP_RESOURCES } };
  }

  if (method === "resources/read") {
    const uri = String(params.uri || "");
    try {
      if (uri === "nubenetes://portal/overview") {
        const data = await loadCatalogData(fetchImpl);
        return {
          jsonrpc: "2.0",
          id,
          result: {
            contents: [
              {
                uri,
                mimeType: "application/json",
                text: JSON.stringify({
                  source: data.source,
                  meta: data.meta,
                  dimensions: data.dimensions,
                  endpoints: buildDiscoveryManifest().endpoints,
                }, null, 2),
              },
            ],
          },
        };
      }
      if (uri === "nubenetes://portal/blueprints") {
        const data = await loadCatalogData(fetchImpl);
        return {
          jsonrpc: "2.0",
          id,
          result: {
            contents: [{ uri, mimeType: "application/json", text: JSON.stringify(data.raw_blueprints_payload, null, 2) }],
          },
        };
      }
      if (uri === "nubenetes://portal/llms.txt") {
        const resp = await fetchImpl(LLMS_TXT_URL, { cf: { cacheTtl: 3600, cacheEverything: true } });
        if (!resp.ok) throw new Error(`HTTP ${resp.status} fetching llms.txt`);
        const text = await resp.text();
        return {
          jsonrpc: "2.0",
          id,
          result: { contents: [{ uri, mimeType: "text/markdown", text }] },
        };
      }
      return { jsonrpc: "2.0", id, error: { code: -32002, message: `Resource not found: ${uri}` } };
    } catch (exc) {
      return { jsonrpc: "2.0", id, error: { code: -32603, message: String(exc?.message || exc) } };
    }
  }

  if (method === "prompts/list") {
    return { jsonrpc: "2.0", id, result: { prompts: MCP_PROMPTS } };
  }

  if (method === "prompts/get") {
    const name = String(params.name || "");
    const pArgs = params.arguments && typeof params.arguments === "object" ? params.arguments : {};
    if (name === "recommend-cloud-native-stack") {
      const useCase = String(pArgs.use_case || "Kubernetes production platform").slice(0, MAX_QUERY_LEN).trim();
      const lastY = pArgs.last_years ? ` within the last ${String(pArgs.last_years).slice(0, 8)} year(s)` : "";
      const lic = pArgs.license_policy ? ` prioritizing ${String(pArgs.license_policy).slice(0, 40)} licenses` : "";
      return {
        jsonrpc: "2.0",
        id,
        result: {
          description: "Recommend a verified Nubenetes V2 Cloud Native stack",
          messages: [
            {
              role: "user",
              content: {
                type: "text",
                text: `Use the Nubenetes MCP tools (search_resources and search_blueprints) to design a production-ready architecture for: "${useCase}"${lastY}${lic}. Cite exact URLs, GitHub stars, licenses, CNCF maturity, and matching SVG blueprint links.`,
              },
            },
          ],
        },
      };
    }
    if (name === "audit-bill-of-materials") {
      const toolsStr = String(pArgs.tools || "cilium,terraform,redis,argocd").slice(0, MAX_QUERY_LEN).trim();
      return {
        jsonrpc: "2.0",
        id,
        result: {
          description: "Audit infrastructure tools for license and archival risk",
          messages: [
            {
              role: "user",
              content: {
                type: "text",
                text: `Call audit_stack_governance with tools=[${toolsStr.split(",").map((s) => JSON.stringify(s.trim())).filter((s) => s !== '""').join(", ")}]. Summarize any archived_upstream, restrictive_license (BSL/SSPL/AGPL), or legacy_or_stale flags and suggest permissive CNCF alternatives via search_resources.`,
              },
            },
          ],
        },
      };
    }
    return { jsonrpc: "2.0", id, error: { code: -32602, message: `Unknown prompt: ${name}` } };
  }

  return { jsonrpc: "2.0", id, error: { code: -32601, message: `Method not found: ${method}` } };
}

export async function handleMcpHttpRequest(request, { fetchImpl = fetch, maxReqPerMin = MAX_MCP_REQ_PER_MIN } = {}) {
  const url = new URL(request.url);
  const cors = mcpCorsHeaders();
  const publicMcpUrl = `${url.origin}/mcp`;

  if (request.method === "OPTIONS") {
    return new Response(null, { status: 204, headers: cors });
  }

  const rl = checkMcpIpRateLimit(request, maxReqPerMin);
  if (!rl.allowed) {
    return Response.json(
      {
        jsonrpc: "2.0",
        id: null,
        error: { code: -32005, message: `Rate limit exceeded (max ${maxReqPerMin} requests/minute per IP)` },
      },
      { status: 429, headers: { ...cors, "Retry-After": "60" } }
    );
  }

  if (url.pathname === "/.well-known/mcp.json") {
    if (request.method !== "GET" && request.method !== "HEAD") {
      return new Response("Method Not Allowed", { status: 405, headers: { ...cors, Allow: "GET, HEAD, OPTIONS" } });
    }
    return Response.json(buildDiscoveryManifest(publicMcpUrl), {
      headers: { ...cors, "Cache-Control": "public, max-age=3600" },
    });
  }

  if (request.method === "DELETE") {
    return new Response(null, { status: 204, headers: cors });
  }

  if (request.method === "GET") {
    const accept = String(request.headers.get("Accept") || "").toLowerCase();
    if (accept.includes("text/event-stream")) {
      return new Response("Method Not Allowed", {
        status: 405,
        headers: { ...cors, Allow: "POST, DELETE, OPTIONS" },
      });
    }
    return Response.json(
      {
        status: "ok",
        ...buildDiscoveryManifest(publicMcpUrl),
      },
      { headers: { ...cors, "Cache-Control": "public, max-age=600" } }
    );
  }

  if (request.method !== "POST") {
    return new Response("Method Not Allowed", {
      status: 405,
      headers: { ...cors, Allow: "GET, POST, DELETE, OPTIONS" },
    });
  }

  const contentType = String(request.headers.get("Content-Type") || "").toLowerCase();
  if (!contentType.includes("application/json")) {
    return Response.json(
      { jsonrpc: "2.0", error: { code: -32700, message: "Content-Type must be application/json" }, id: null },
      { status: 415, headers: cors }
    );
  }

  const declaredLen = Number(request.headers.get("Content-Length") || 0);
  if (Number.isFinite(declaredLen) && declaredLen > MAX_BODY_BYTES) {
    return Response.json(
      { jsonrpc: "2.0", error: { code: -32600, message: "Payload too large (max 32 KB)" }, id: null },
      { status: 413, headers: cors }
    );
  }

  let body;
  try {
    const rawText = await request.text();
    if (new TextEncoder().encode(rawText).byteLength > MAX_BODY_BYTES) {
      return Response.json(
        { jsonrpc: "2.0", error: { code: -32600, message: "Payload too large (max 32 KB)" }, id: null },
        { status: 413, headers: cors }
      );
    }
    body = JSON.parse(rawText);
  } catch {
    return Response.json(
      { jsonrpc: "2.0", error: { code: -32700, message: "Parse error" }, id: null },
      { status: 400, headers: cors }
    );
  }

  if (Array.isArray(body)) {
    if (body.length === 0) {
      return Response.json(
        { jsonrpc: "2.0", error: { code: -32600, message: "Empty batch" }, id: null },
        { status: 400, headers: cors }
      );
    }
    if (body.length > MAX_BATCH_SIZE) {
      return Response.json(
        { jsonrpc: "2.0", error: { code: -32600, message: `Batch size exceeds limit (max ${MAX_BATCH_SIZE})` }, id: null },
        { status: 400, headers: cors }
      );
    }
    const responses = (await Promise.all(body.map((item) => handleMcpRpcMessage(item, fetchImpl)))).filter((r) => r !== null);
    if (responses.length === 0) {
      return new Response(null, { status: 202, headers: cors });
    }
    return Response.json(responses, { headers: { ...cors, "MCP-Protocol-Version": DEFAULT_PROTOCOL } });
  }

  const single = await handleMcpRpcMessage(body, fetchImpl);
  if (single === null) {
    return new Response(null, { status: 202, headers: cors });
  }
  const protoHeader = single?.result?.protocolVersion || request.headers.get("MCP-Protocol-Version") || DEFAULT_PROTOCOL;
  return Response.json(single, {
    headers: { ...cors, "MCP-Protocol-Version": String(protoHeader) },
  });
}
