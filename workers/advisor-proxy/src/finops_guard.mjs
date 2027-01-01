// Nubenetes V2 AI Architect Advisor — Atomic Micro-Euro FinOps Guard Engine
// Pure dependency-free ESM state machine shared by the Cloudflare Durable Object
// (`FinOpsBudgetLedger`) and Node.js unit/torture tests.
//
// Design guarantees:
// 1. Integer micro-euros (1 EUR = 1,000,000 micro-EUR) — zero float drift.
// 2. Hard immutable ceiling: ABSOLUTE_MAX_MONTHLY_MICROS = 3_000_000 (€3.00/month).
//    Even a misconfigured env var > 3.00 is hard-clamped to 3.00; invalid/negative
//    env vars fail closed to 0.
// 3. Two-phase pre-call worst-case reservation with conservative rates
//    (€0.15/1M in, €0.60/1M out — >25% above repo rates & >50% above USD spot).
// 4. Crash-fail-closed settlement: expired or missing usageMetadata settles at
//    100% of worstCaseMicros, guaranteeing zero unbilled blind spots.
// 5. Daily smooth-pacing sub-cap (default €0.15/day, bounded by remaining monthly),
//    max 10 global in-flight slots, strict model allowlist, and per-IP rate limits.

export const MICROS_PER_EUR = 1_000_000;
export const ABSOLUTE_MAX_MONTHLY_MICROS = 3_000_000; // €3.00 hard immutable ceiling
export const DEFAULT_MONTHLY_CAP_MICROS = 3_000_000;
export const DEFAULT_DAILY_CAP_MICROS = 150_000; // €0.15/day smooth pacing
export const MAX_DAILY_CAP_MICROS = 500_000; // €0.50/day max burst even if configured
export const MAX_CONCURRENT_IN_FLIGHT = 10;
export const RESERVATION_TTL_MS = 90_000;
export const MAX_OUTPUT_TOKENS = 850;
export const PHANTOM_THINKING_BUFFER_TOKENS = 512;
export const INPUT_TOKEN_SAFETY_BUFFER = 512;
export const IP_RATE_LIMIT_PER_MIN = 6;
export const IP_RATE_LIMIT_PER_DAY = 35;

export const ALLOWED_MODELS = Object.freeze({
  "gemini-flash-lite-latest": Object.freeze({
    inMicrosPer1k: 350, // €0.35 / 1M input tokens (conservative Gen-3.5/4+ Lite cap)
    outMicrosPer1k: 2500, // €2.50 / 1M output tokens (incl. thinking)
  }),
  "gemini-3.5-flash-lite": Object.freeze({
    inMicrosPer1k: 350,
    outMicrosPer1k: 2500,
  }),
  "gemini-2.5-flash-lite": Object.freeze({
    inMicrosPer1k: 250, // €0.25 / 1M input tokens (conservative legacy Gen-2.5 Lite cap)
    outMicrosPer1k: 1000, // €1.00 / 1M output tokens (incl. thinking)
  }),
  "gemini-helium": Object.freeze({
    inMicrosPer1k: 1500, // €1.50 / 1M input tokens (conservative Fast/Helium/Hydrogen cap)
    outMicrosPer1k: 7500, // €7.50 / 1M output tokens (incl. thinking)
  }),
  "gemini-flash-latest": Object.freeze({
    inMicrosPer1k: 1500,
    outMicrosPer1k: 7500,
  }),
});

const LEGACY_25_LITE_RATES = Object.freeze({ inMicrosPer1k: 250, outMicrosPer1k: 1000 });
const MODERN_LITE_RATES = Object.freeze({ inMicrosPer1k: 350, outMicrosPer1k: 2500 });
const FAST_RATES = Object.freeze({ inMicrosPer1k: 1500, outMicrosPer1k: 7500 });
const FORBIDDEN_MODEL_SUBSTRINGS = [
  "pro", "ultra", "carbon", "argon", "neon", "omni", "image", "imagen",
  "veo", "tts", "audio", "transcribe", "embedding", "aqa", "robotics",
  "computer-use", "deep-research", "banana", "lyria", "learnlm",
];

/**
 * Resolve conservative micro-EUR rates for an allowed Gemini Lite/Flash model.
 * Strictly rejects Frontier/Pro/non-text/unknown models with MODEL_FORBIDDEN.
 */
export function resolveModelRates(modelName) {
  const name = String(modelName || "").trim().toLowerCase().replace(/^models\//, "");
  if (!name || !name.startsWith("gemini-")) {
    const err = new Error(`Model not allowed: ${modelName}`);
    err.code = "MODEL_FORBIDDEN";
    throw err;
  }
  const tokens = name.split(/[^a-z0-9]+/).filter(Boolean);
  for (const bad of FORBIDDEN_MODEL_SUBSTRINGS) {
    if (name.includes(bad) || tokens.includes(bad)) {
      const err = new Error(`Model not allowed: ${modelName}`);
      err.code = "MODEL_FORBIDDEN";
      throw err;
    }
  }
  if (tokens.includes("lite") || tokens.includes("nano") || tokens.includes("micro")) {
    return name.includes("gemini-2.") ? LEGACY_25_LITE_RATES : MODERN_LITE_RATES;
  }
  if (tokens.includes("flash") || tokens.includes("helium") || tokens.includes("hydrogen")) {
    return FAST_RATES;
  }
  const err = new Error(`Model not allowed: ${modelName}`);
  err.code = "MODEL_FORBIDDEN";
  throw err;
}

export function utcMonthKey(nowMs) {
  return new Date(nowMs).toISOString().slice(0, 7); // YYYY-MM
}

export function utcDayKey(nowMs) {
  return new Date(nowMs).toISOString().slice(0, 10); // YYYY-MM-DD
}

/**
 * Parse a decimal EUR string into integer micro-euros, clamped to hardCeilingMicros.
 * Invalid, non-finite, or non-positive values fail closed to 0.
 */
export function parseCapMicros(rawEurStr, defaultMicros, hardCeilingMicros) {
  if (rawEurStr === undefined || rawEurStr === null || String(rawEurStr).trim() === "") {
    return Math.min(Math.max(0, Math.trunc(defaultMicros)), hardCeilingMicros);
  }
  const s = String(rawEurStr).trim();
  if (!/^\d+(?:\.\d{1,6})?$/.test(s)) {
    return 0;
  }
  const val = Number(s);
  if (!Number.isFinite(val) || val <= 0) {
    return 0;
  }
  const micros = Math.round(val * MICROS_PER_EUR);
  if (!Number.isFinite(micros) || micros <= 0) {
    return 0;
  }
  return Math.min(micros, hardCeilingMicros);
}

export function resolveCaps(env = {}) {
  const monthlyCapMicros = parseCapMicros(
    env.MAX_MONTHLY_EUR,
    DEFAULT_MONTHLY_CAP_MICROS,
    ABSOLUTE_MAX_MONTHLY_MICROS
  );
  const dailyCapMicros = Math.min(
    parseCapMicros(env.MAX_DAILY_EUR, DEFAULT_DAILY_CAP_MICROS, MAX_DAILY_CAP_MICROS),
    monthlyCapMicros
  );
  return { monthlyCapMicros, dailyCapMicros };
}

export function estimateWorstCaseMicros(promptUtf8Bytes, modelName, maxOutputTokens = MAX_OUTPUT_TOKENS) {
  const rates = resolveModelRates(modelName);
  const safeBytes = Math.max(0, Math.ceil(Number(promptUtf8Bytes) || 0));
  const safeMaxOut = Math.min(MAX_OUTPUT_TOKENS, Math.max(1, Math.ceil(Number(maxOutputTokens) || MAX_OUTPUT_TOKENS)));
  const worstInTokens = Math.ceil(safeBytes / 2.2) + INPUT_TOKEN_SAFETY_BUFFER;
  const worstOutTokens = safeMaxOut + PHANTOM_THINKING_BUFFER_TOKENS;
  const rawMicros = Math.ceil((worstInTokens * rates.inMicrosPer1k + worstOutTokens * rates.outMicrosPer1k) / 1000);
  return Math.max(100, rawMicros);
}

export function computeActualUsageMicros(usageMetadata, modelName, worstCaseMicros) {
  let rates;
  try {
    rates = resolveModelRates(modelName);
  } catch {
    return Math.max(100, Math.ceil(Number(worstCaseMicros) || 0));
  }
  if (!usageMetadata || typeof usageMetadata !== "object") {
    return Math.max(100, Math.ceil(Number(worstCaseMicros) || 0));
  }
  const promptTokens = Math.max(0, Math.trunc(Number(usageMetadata.promptTokenCount || 0) || 0));
  const toolPromptTokens = Math.max(0, Math.trunc(Number(usageMetadata.toolUsePromptTokenCount || 0) || 0));
  const candidatesTokens = Math.max(0, Math.trunc(Number(usageMetadata.candidatesTokenCount || 0) || 0));
  const thoughtTokens = Math.max(0, Math.trunc(Number(usageMetadata.thoughtsTokenCount || 0) || 0));
  const totalTokens = Math.max(0, Math.trunc(Number(usageMetadata.totalTokenCount || 0) || 0));

  const billableIn = promptTokens + toolPromptTokens;
  const accounted = billableIn + candidatesTokens + thoughtTokens;
  const unaccountedOut = Math.max(0, totalTokens - accounted);
  const billableOut = candidatesTokens + thoughtTokens + unaccountedOut;

  if (billableIn === 0 && billableOut === 0) {
    return Math.max(100, Math.ceil(Number(worstCaseMicros) || 0));
  }
  const actualMicros = Math.ceil((billableIn * rates.inMicrosPer1k + billableOut * rates.outMicrosPer1k) / 1000);
  return Math.max(50, actualMicros);
}

export function createInitialLedgerState(nowMs = Date.now()) {
  return {
    monthKey: utcMonthKey(nowMs),
    dayKey: utcDayKey(nowMs),
    spentMonthMicros: 0,
    spentDayMicros: 0,
    totalPaidCalls: 0,
    totalFreeCalls: 0,
    blockedCalls: 0,
    reservations: new Map(), // id -> { id, createdAt, worstCaseMicros, modelName, isFreeUnbilledKey }
    ipBuckets: new Map(), // ipHash -> { dayKey, dayCount, minTimestamps: number[] }
  };
}

export class FinOpsLedgerEngine {
  constructor(state = null, nowMs = Date.now()) {
    this.state = state || createInitialLedgerState(nowMs);
    this._seq = 0;
  }

  sweepExpiredReservations(nowMs) {
    let sweptCount = 0;
    let sweptMicros = 0;
    for (const [id, res] of this.state.reservations.entries()) {
      if (nowMs - res.createdAt >= RESERVATION_TTL_MS) {
        this.state.reservations.delete(id);
        if (!res.isFreeUnbilledKey) {
          this.state.spentMonthMicros += res.worstCaseMicros;
          this.state.spentDayMicros += res.worstCaseMicros;
          sweptMicros += res.worstCaseMicros;
        }
        sweptCount += 1;
      }
    }
    return { sweptCount, sweptMicros };
  }

  rolloverCalendars(nowMs) {
    this.sweepExpiredReservations(nowMs);
    const curMonth = utcMonthKey(nowMs);
    const curDay = utcDayKey(nowMs);
    if (this.state.monthKey !== curMonth) {
      // Settle any still-in-flight paid reservations into the outgoing month before resetting
      for (const [, res] of this.state.reservations.entries()) {
        if (!res.isFreeUnbilledKey) {
          this.state.spentMonthMicros += res.worstCaseMicros;
        }
      }
      this.state.monthKey = curMonth;
      this.state.spentMonthMicros = 0;
      this.state.totalPaidCalls = 0;
      this.state.totalFreeCalls = 0;
      this.state.blockedCalls = 0;
    }
    if (this.state.dayKey !== curDay) {
      this.state.dayKey = curDay;
      this.state.spentDayMicros = 0;
      this.state.ipBuckets.clear();
    }
  }

  totalInFlightMicros() {
    let sum = 0;
    for (const res of this.state.reservations.values()) {
      if (!res.isFreeUnbilledKey) {
        sum += res.worstCaseMicros;
      }
    }
    return sum;
  }

  _checkAndRecordIp(ipHash, nowMs) {
    if (!ipHash) return { allowed: true };
    const dayKey = utcDayKey(nowMs);
    let bucket = this.state.ipBuckets.get(ipHash);
    if (!bucket || bucket.dayKey !== dayKey) {
      bucket = { dayKey, dayCount: 0, minTimestamps: [] };
      this.state.ipBuckets.set(ipHash, bucket);
    }
    const cutoff = nowMs - 60_000;
    bucket.minTimestamps = bucket.minTimestamps.filter((ts) => ts > cutoff);
    if (bucket.minTimestamps.length >= IP_RATE_LIMIT_PER_MIN) {
      return { allowed: false, reason: "ip_rate_limited_minute" };
    }
    if (bucket.dayCount >= IP_RATE_LIMIT_PER_DAY) {
      return { allowed: false, reason: "ip_rate_limited_day" };
    }
    bucket.minTimestamps.push(nowMs);
    bucket.dayCount += 1;
    return { allowed: true };
  }

  checkAndReserve({
    nowMs = Date.now(),
    ipHash = "",
    promptUtf8Bytes = 0,
    modelName = "gemini-2.5-flash-lite",
    maxOutputTokens = MAX_OUTPUT_TOKENS,
    env = {},
    isFreeUnbilledKey = false,
  }) {
    this.rolloverCalendars(nowMs);

    const { monthlyCapMicros, dailyCapMicros } = resolveCaps(env);
    // Validate model strictly before any rate-limit mutation or reservation
    resolveModelRates(modelName);
    const worstCaseMicros = isFreeUnbilledKey
      ? 0
      : estimateWorstCaseMicros(promptUtf8Bytes, modelName, maxOutputTokens);

    const ipCheck = this._checkAndRecordIp(ipHash, nowMs);
    if (!ipCheck.allowed) {
      this.state.blockedCalls += 1;
      return {
        allowed: false,
        reason: ipCheck.reason,
        monthlyCapEur: monthlyCapMicros / MICROS_PER_EUR,
        spentMonthEur: this.state.spentMonthMicros / MICROS_PER_EUR,
        dailyCapEur: dailyCapMicros / MICROS_PER_EUR,
        spentDayEur: this.state.spentDayMicros / MICROS_PER_EUR,
      };
    }

    if (this.state.reservations.size >= MAX_CONCURRENT_IN_FLIGHT) {
      this.state.blockedCalls += 1;
      return {
        allowed: false,
        reason: "concurrency_limit_reached",
        monthlyCapEur: monthlyCapMicros / MICROS_PER_EUR,
        spentMonthEur: this.state.spentMonthMicros / MICROS_PER_EUR,
      };
    }

    if (!isFreeUnbilledKey) {
      const inFlight = this.totalInFlightMicros();
      if (this.state.spentMonthMicros + inFlight + worstCaseMicros > monthlyCapMicros) {
        this.state.blockedCalls += 1;
        return {
          allowed: false,
          reason: "monthly_cap_reached",
          monthlyCapEur: monthlyCapMicros / MICROS_PER_EUR,
          spentMonthEur: this.state.spentMonthMicros / MICROS_PER_EUR,
          inFlightEur: inFlight / MICROS_PER_EUR,
          dailyCapEur: dailyCapMicros / MICROS_PER_EUR,
          spentDayEur: this.state.spentDayMicros / MICROS_PER_EUR,
        };
      }
      if (this.state.spentDayMicros + inFlight + worstCaseMicros > dailyCapMicros) {
        this.state.blockedCalls += 1;
        return {
          allowed: false,
          reason: "daily_cap_reached",
          monthlyCapEur: monthlyCapMicros / MICROS_PER_EUR,
          spentMonthEur: this.state.spentMonthMicros / MICROS_PER_EUR,
          inFlightEur: inFlight / MICROS_PER_EUR,
          dailyCapEur: dailyCapMicros / MICROS_PER_EUR,
          spentDayEur: this.state.spentDayMicros / MICROS_PER_EUR,
        };
      }
    }

    this._seq += 1;
    const reservationId = `res_${nowMs}_${this._seq}`;
    this.state.reservations.set(reservationId, {
      id: reservationId,
      createdAt: nowMs,
      worstCaseMicros,
      modelName,
      isFreeUnbilledKey: Boolean(isFreeUnbilledKey),
    });

    return {
      allowed: true,
      reservationId,
      worstCaseMicros,
      isFreeUnbilledKey: Boolean(isFreeUnbilledKey),
      monthlyCapMicros,
      dailyCapMicros,
    };
  }

  settle({
    reservationId,
    nowMs = Date.now(),
    upstreamCalled = true,
    httpStatus = 200,
    usageMetadata = null,
    actualModelName = null,
  }) {
    const res = this.state.reservations.get(reservationId);
    if (!res) {
      return { settled: false, chargedMicros: 0 };
    }
    this.state.reservations.delete(reservationId);

    if (res.isFreeUnbilledKey) {
      if (upstreamCalled && httpStatus >= 200 && httpStatus < 300) {
        this.state.totalFreeCalls += 1;
      }
      return { settled: true, chargedMicros: 0, spentMonthMicros: this.state.spentMonthMicros };
    }

    const noChargeStatuses = [400, 401, 403, 429];
    let chargedMicros = 0;
    const modelForBilling = actualModelName || res.modelName;
    if (!upstreamCalled || (!usageMetadata && noChargeStatuses.includes(Number(httpStatus)))) {
      chargedMicros = 0;
    } else {
      chargedMicros = computeActualUsageMicros(usageMetadata, modelForBilling, res.worstCaseMicros);
      this.state.totalPaidCalls += 1;
    }

    // Only add to current day/month counters if still within matching keys;
    // rolloverCalendars already settled prior-month reservations if calendar rolled.
    if (this.state.monthKey === utcMonthKey(nowMs)) {
      this.state.spentMonthMicros += chargedMicros;
    }
    if (this.state.dayKey === utcDayKey(nowMs)) {
      this.state.spentDayMicros += chargedMicros;
    }

    return {
      settled: true,
      chargedMicros,
      spentMonthMicros: this.state.spentMonthMicros,
      spentDayMicros: this.state.spentDayMicros,
    };
  }

  getStatus(env = {}, nowMs = Date.now()) {
    this.rolloverCalendars(nowMs);
    const { monthlyCapMicros, dailyCapMicros } = resolveCaps(env);
    const inFlightMicros = this.totalInFlightMicros();
    const remainingMonthMicros = Math.max(0, monthlyCapMicros - this.state.spentMonthMicros - inFlightMicros);
    const remainingDayMicros = Math.max(0, dailyCapMicros - this.state.spentDayMicros - inFlightMicros);
    return {
      ok: true,
      month: this.state.monthKey,
      day: this.state.dayKey,
      currency: "EUR",
      max_monthly_eur: Number((monthlyCapMicros / MICROS_PER_EUR).toFixed(2)),
      spent_month_eur: Number((this.state.spentMonthMicros / MICROS_PER_EUR).toFixed(6)),
      in_flight_eur: Number((inFlightMicros / MICROS_PER_EUR).toFixed(6)),
      remaining_month_eur: Number((remainingMonthMicros / MICROS_PER_EUR).toFixed(6)),
      max_daily_eur: Number((dailyCapMicros / MICROS_PER_EUR).toFixed(2)),
      spent_day_eur: Number((this.state.spentDayMicros / MICROS_PER_EUR).toFixed(6)),
      remaining_day_eur: Number((remainingDayMicros / MICROS_PER_EUR).toFixed(6)),
      total_paid_calls: this.state.totalPaidCalls,
      total_free_calls: this.state.totalFreeCalls,
      blocked_calls: this.state.blockedCalls,
      circuit_open: remainingMonthMicros < 100 || remainingDayMicros < 100,
    };
  }
}
