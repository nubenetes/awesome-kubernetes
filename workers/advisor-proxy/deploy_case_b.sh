#!/usr/bin/env bash
set -euo pipefail
umask 077

# Guided 1-command deployment for Nubenetes V2 AI Architect Advisor (Case B)
# Public-repo safe: ZERO credentials, tokens, Account IDs, or email identities
# stored in this file, saved to disk, or echoed to terminal stdout.
# Chromebook Crostini (`penguin`) friendly:
#   - Uses a deterministic self-healing cache outside the repo (~/.cache/nubenetes/wrangler).
#   - Supports Cloudflare API Token auth so ChromeOS doesn't hit localhost:8976 OAuth callback issues.
#   - Keeps DNS of nubenetes.com untouched and enforces <= EUR 3.00/month atomic Durable Object guard.

WHOAMI_TMP=""
DEPLOY_LOG=""
cleanup_tmp() {
  rm -f "${WHOAMI_TMP:-}" "${DEPLOY_LOG:-}"
}
trap cleanup_tmp EXIT INT TERM

redact_identity() {
  sed -E \
    -e 's/[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}/[REDACTED_EMAIL]/g' \
    -e 's/[0-9a-f]{32}/[REDACTED_ACCOUNT_ID]/g'
}

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"
V2_MKDOCS="${REPO_ROOT}/v2-mkdocs.yml"
WRANGLER_CACHE_DIR="${HOME}/.cache/nubenetes/wrangler"
WRANGLER_BIN="${WRANGLER_CACHE_DIR}/node_modules/.bin/wrangler"

if ! command -v npm >/dev/null 2>&1; then
  echo "Error: npm is required (install Node.js 18+)." >&2
  exit 1
fi

cd "${SCRIPT_DIR}"

echo "============================================================"
echo " Nubenetes V2 AI Architect Advisor — Case B Guided Deploy"
echo " Hard FinOps Safeguard: <= EUR 3.00/month (atomic DO ledger)"
echo " DNS of nubenetes.com is NOT modified."
echo "============================================================"

ensure_wrangler_bin() {
  if command -v wrangler >/dev/null 2>&1 && wrangler --version >/dev/null 2>&1; then
    WRANGLER_BIN="$(command -v wrangler)"
    echo "Using system Wrangler CLI: ${WRANGLER_BIN}"
    return 0
  fi

  if [[ -x "${WRANGLER_BIN}" ]] && "${WRANGLER_BIN}" --version >/dev/null 2>&1; then
    echo "Using cached Wrangler CLI: ${WRANGLER_BIN}"
    return 0
  fi

  echo "Installing Cloudflare Wrangler CLI into ${WRANGLER_CACHE_DIR} (visible progress, ~30-60s)..."
  rm -rf "${WRANGLER_CACHE_DIR}"
  mkdir -p "${WRANGLER_CACHE_DIR}"
  npm install --prefix "${WRANGLER_CACHE_DIR}" --no-audit --no-fund wrangler@latest
  if [[ -x "${WRANGLER_BIN}" ]] && "${WRANGLER_BIN}" --version >/dev/null 2>&1; then
    echo "Cached Wrangler CLI ready: ${WRANGLER_BIN} ($("${WRANGLER_BIN}" --version 2>/dev/null | head -n 1))"
    return 0
  fi

  echo "Error: Wrangler CLI could not run after install." >&2
  exit 1
}

ensure_wrangler_bin

echo ""
echo "Checking Cloudflare session..."
AUTH_OK=0
WHOAMI_TMP="$(mktemp)"
if "${WRANGLER_BIN}" whoami >"${WHOAMI_TMP}" 2>&1; then
  if ! grep -qi "not authenticated" "${WHOAMI_TMP}"; then
    AUTH_OK=1
    echo "Cloudflare session verified (account email and Account ID hidden for privacy)."
  fi
fi
: > "${WHOAMI_TMP}"

if [[ "${AUTH_OK}" -eq 0 ]]; then
  IS_CROSTINI=0
  if [[ "$(hostname 2>/dev/null || true)" == "penguin" || -e /dev/.cros_milestone ]]; then
    IS_CROSTINI=1
  fi

  echo ""
  echo "Not logged in to Cloudflare yet."
  if [[ "${IS_CROSTINI}" -eq 1 ]]; then
    echo "Detected Chromebook Crostini (penguin)."
    echo "On Chromebook, API Token auth avoids browser localhost:8976 callback errors:"
    echo "  1) Open https://dash.cloudflare.com/ -> Continue with Google (Workers Free, NO credit card)."
    echo "     (If brand-new account, open 'Workers & Pages' once so your free *.workers.dev subdomain activates.)"
    echo "  2) Open https://dash.cloudflare.com/profile/api-tokens -> Create Token ->"
    echo "     'Edit Cloudflare Workers' (Use template) -> select your Account + All zones -> Create Token."
    echo "  3) Paste the token below (kept ONLY in this terminal session, never saved to disk or Git)."
    echo ""
    read -r -p "Auth method: [1] Paste Cloudflare API Token (Recommended on Chromebook)  [2] Browser OAuth login: " AUTH_MODE
    AUTH_MODE="${AUTH_MODE:-1}"
  else
    AUTH_MODE="2"
  fi

  if [[ "${AUTH_MODE}" == "1" ]]; then
    read -r -s -p "Paste Cloudflare API Token (hidden input): " CF_TOK
    echo ""
    if [[ -z "${CF_TOK}" ]]; then
      echo "Error: empty API token." >&2
      exit 1
    fi
    export CLOUDFLARE_API_TOKEN="${CF_TOK}"
    unset CF_TOK
    echo "Verifying Cloudflare API token..."
    if ! "${WRANGLER_BIN}" whoami >"${WHOAMI_TMP}" 2>&1 || grep -qi "not authenticated" "${WHOAMI_TMP}"; then
      redact_identity < "${WHOAMI_TMP}" >&2
      exit 1
    fi
    echo "Cloudflare authentication verified (account email and Account ID hidden for privacy)."
    : > "${WHOAMI_TMP}"
  else
    echo "A browser tab will open (or copy the printed URL into Chrome)."
    "${WRANGLER_BIN}" login
    if ! "${WRANGLER_BIN}" whoami >"${WHOAMI_TMP}" 2>&1 || grep -qi "not authenticated" "${WHOAMI_TMP}"; then
      redact_identity < "${WHOAMI_TMP}" >&2
      exit 1
    fi
    echo "Cloudflare authentication verified (account email and Account ID hidden for privacy)."
    : > "${WHOAMI_TMP}"
  fi
fi

# Resolve account ID if Wrangler reports multiple accounts
if [[ -z "${CLOUDFLARE_ACCOUNT_ID:-}" ]]; then
  ACC_OUT="$("${WRANGLER_BIN}" whoami 2>/dev/null || true)"
  ACC_IDS="$(printf '%s\n' "${ACC_OUT}" | grep -Eo '[0-9a-f]{32}' | sort -u || true)"
  ACC_COUNT="$(printf '%s\n' "${ACC_IDS}" | sed '/^$/d' | wc -l | tr -d ' ')"
  if [[ "${ACC_COUNT}" -gt 1 ]]; then
    echo ""
    echo "Multiple Cloudflare accounts detected:"
    printf '%s\n' "${ACC_OUT}" | sed -E 's/[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}/[REDACTED_EMAIL]/g'
    read -r -p "Paste the 32-char Account ID to deploy into: " CF_ACC
    export CLOUDFLARE_ACCOUNT_ID="${CF_ACC}"
    unset CF_ACC
  fi
fi

echo ""
echo "Select Gemini API key setup (stored encrypted in Cloudflare Secrets, never in Git):"
echo "  1) GEMINI_FREE_API_KEY only  (Recommended: unbilled AI Studio key -> EUR 0.00/mo real spend)"
echo "  2) GEMINI_API_KEY only       (PAYG key strictly guarded at <= EUR 3.00/mo by Durable Object)"
echo "  3) Both (Free-First cascade  -> tries Free EUR 0.00 first, falls back to <= EUR 3.00/mo paid)"
echo "  4) Skip secret upload        (keep existing Cloudflare Worker secrets)"
read -r -p "Choice [1/2/3/4]: " KEY_CHOICE

upload_random_ip_salt() {
  local salt=""
  if command -v openssl >/dev/null 2>&1; then
    salt="$(openssl rand -hex 24)"
  else
    salt="$(node -e "console.log(require('crypto').randomBytes(24).toString('hex'))")"
  fi
  printf '%s' "${salt}" | "${WRANGLER_BIN}" secret put IP_HASH_SALT >/dev/null
  echo "Configured private random IP_HASH_SALT secret in Cloudflare."
}

case "${KEY_CHOICE}" in
  1)
    "${WRANGLER_BIN}" secret put GEMINI_FREE_API_KEY
    upload_random_ip_salt
    ;;
  2)
    "${WRANGLER_BIN}" secret put GEMINI_API_KEY
    upload_random_ip_salt
    ;;
  3)
    "${WRANGLER_BIN}" secret put GEMINI_FREE_API_KEY
    "${WRANGLER_BIN}" secret put GEMINI_API_KEY
    upload_random_ip_salt
    ;;
  4)
    echo "Skipping secret upload."
    ;;
  *)
    echo "Invalid choice '${KEY_CHOICE}'." >&2
    exit 1
    ;;
esac

echo ""
echo "Deploying Cloudflare Worker + FinOpsBudgetLedger Durable Object..."
DEPLOY_LOG="$(mktemp)"

# Keep stdin attached directly to the terminal so interactive subdomain prompts work.
"${WRANGLER_BIN}" deploy 2>&1 | tee "${DEPLOY_LOG}"

WORKER_BASE="$(grep -Eo 'https://[A-Za-z0-9._-]+\.workers\.dev' "${DEPLOY_LOG}" | head -n 1 || true)"
if [[ -z "${WORKER_BASE}" ]]; then
  echo ""
  read -r -p "Could not auto-detect *.workers.dev URL. Paste it here (no trailing slash): " WORKER_BASE
  WORKER_BASE="${WORKER_BASE%/}"
fi

CHAT_ENDPOINT="${WORKER_BASE}/api/advisor/chat"
MCP_ENDPOINT="${WORKER_BASE}/mcp"
STATUS_URL="${WORKER_BASE}/api/advisor/status"

echo ""
echo "Verifying FinOps hard guard at ${STATUS_URL}..."
STATUS_JSON=""
for attempt in 1 2 3 4 5 6; do
  if STATUS_JSON="$(curl -fsS "${STATUS_URL}" 2>/dev/null)"; then
    break
  fi
  echo "Waiting for edge route propagation (attempt ${attempt}/6)..."
  sleep 3
done
if [[ -n "${STATUS_JSON}" ]]; then
  echo "Status response: ${STATUS_JSON}"
  if ! printf '%s' "${STATUS_JSON}" | grep -q '"max_monthly_eur":3'; then
    echo "Warning: could not confirm max_monthly_eur == 3 in status response. Check output above." >&2
  fi
else
  echo "Warning: status endpoint did not respond yet (try: curl -s ${STATUS_URL} in a few seconds)." >&2
fi

if [[ -f "${V2_MKDOCS}" ]]; then
  python3 - "${V2_MKDOCS}" "${CHAT_ENDPOINT}" "${MCP_ENDPOINT}" <<'PY'
import re, sys
path, ep, mcp_ep = sys.argv[1], sys.argv[2], sys.argv[3]
txt = open(path, "r", encoding="utf-8").read()
new_txt, n = re.subn(
    r'(advisor:\s*\n\s*endpoint:\s*)"[^"]*"',
    rf'\1"{ep}"',
    txt,
    count=1,
)
if n != 1:
    print(f"Warning: could not auto-update advisor.endpoint in {path}; set it manually to {ep}", file=sys.stderr)
    sys.exit(0)
if "mcp_endpoint:" in new_txt and "advisor-proxy" in new_txt:
    new_txt = re.sub(
        r'(mcp_endpoint:\s*)"[^"]*"',
        rf'\1"{mcp_ep}"',
        new_txt,
        count=1,
    )
with open(path, "w", encoding="utf-8") as fh:
    fh.write(new_txt)
print(f"Updated {path} -> extra.advisor.endpoint = {ep}, mcp_endpoint = {mcp_ep}")
PY
fi

echo ""
echo "Checking Git hygiene (zero local .dev.vars or .wrangler state tracked)..."
if git -C "${REPO_ROOT}" status --porcelain | grep -qE '(\.dev\.vars|\.wrangler/)'; then
  echo "Warning: unexpected local Wrangler file in git status! Review before committing." >&2
else
  echo "Git hygiene OK: zero local secret/state files in working tree."
fi

echo ""
echo "Case B deployment complete!"
echo "Next steps:"
echo "  - Preview locally: mkdocs serve -f v2-mkdocs.yml"
echo "  - Commit & push v2-mkdocs.yml (and your advisor changes) to publish live on nubenetes.com"
echo "  - Public Remote MCP Server (€0.00): ${MCP_ENDPOINT}"
echo "  - Monitor monthly spend anytime: curl -s ${STATUS_URL}"
