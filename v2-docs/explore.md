---
type: resource-explorer
okf_version: "0.3"
name: "Global Resource Explorer"
trust: verified
description: "Interactive cross-portal search, query DSL, Smart Lenses, and multi-dimensional filtering across 12,161 curated Cloud Native resources, 133 architecture blueprints, and 84 video tracks."
search:
  boost: 3
---

# Global Resource Explorer

!!! info "Slice All 12,161 Curated Links, 133 Blueprints & 84 Video Tracks at €0.00"
    Filter the entire Nubenetes universe in milliseconds by **any time window** (not just `Fresh (2025–2027)`), **GitHub push activity**, **added date**, **SPDX license risk**, **CNCF maturity**, **stars**, **domain**, or **structured query operators** — and export results straight to **Markdown (for ADRs/RFCs)**, **CSV**, or **JSON**.

<div id="nb-explore-app" class="nb-explore" markdown="0">
  <div class="nb-exp-scope-bar" role="toolbar" focusgroup="toolbar wrap" aria-label="Explorer scope">
    <button type="button" class="v2-seg-btn" data-exp-scope="all" aria-pressed="true">All <span class="v2-pill-count" id="nb-exp-cnt-all">12,378</span></button>
    <button type="button" class="v2-seg-btn" data-exp-scope="resources" aria-pressed="false">Curated Links <span class="v2-pill-count" id="nb-exp-cnt-res">12,161</span></button>
    <button type="button" class="v2-seg-btn" data-exp-scope="blueprints" aria-pressed="false">Blueprints <span class="v2-pill-count" id="nb-exp-cnt-bp">133</span></button>
    <button type="button" class="v2-seg-btn" data-exp-scope="videos" aria-pressed="false">Videos <span class="v2-pill-count" id="nb-exp-cnt-vid">84</span></button>
  </div>

  <div class="nb-exp-lenses" role="toolbar" focusgroup="toolbar wrap" aria-label="Use-case Smart Lenses">
    <span class="nb-exp-label">Smart Lenses:</span>
    <button type="button" class="nb-exp-lens" data-exp-lens="fresh" aria-pressed="false" title="Published or pushed in 2025–2027">🚀 Fresh (2025–2027)</button>
    <button type="button" class="nb-exp-lens" data-exp-lens="enterprise" aria-pressed="false" title="De Facto / Enterprise Stable + CNCF or permissive FOSS, excluding archived & legacy">🏛️ Enterprise Ready</button>
    <button type="button" class="nb-exp-lens" data-exp-lens="rising" aria-pressed="false" title="Emerging GitHub projects with recent code commits">⚡ Rising OSS</button>
    <button type="button" class="nb-exp-lens" data-exp-lens="sovereign" aria-pressed="false" title="EU Sovereign Cloud, DORA, NIS2, and European cloud providers">🇪🇺 EU Sovereign &amp; DORA</button>
    <button type="button" class="nb-exp-lens" data-exp-lens="license-risk" aria-pressed="false" title="BSL, SSPL, AGPL, ELv2, and restrictive license audit">⚖️ License Risk Audit</button>
    <button type="button" class="nb-exp-lens" data-exp-lens="deep-dives" aria-pressed="false" title="5-star essentials, guides, case studies, and architecture blueprints">🎓 Architect Deep Dives</button>
    <button type="button" class="nb-exp-lens" data-exp-lens="classics" aria-pressed="false" title="Foundational references from 2021 or earlier">📚 Timeless Classics</button>
  </div>

  <div class="nb-exp-horizons" role="toolbar" focusgroup="toolbar wrap" aria-label="Quick time horizons">
    <span class="nb-exp-label">Time Window:</span>
    <button type="button" class="v2-years-preset" data-exp-horizon="all" aria-pressed="true">All Years</button>
    <button type="button" class="v2-years-preset" data-exp-horizon="0y" aria-pressed="false">This Year (2027)</button>
    <button type="button" class="v2-years-preset" data-exp-horizon="1y" aria-pressed="false" title="2026–2027">Last 1y</button>
    <button type="button" class="v2-years-preset" data-exp-horizon="2y" aria-pressed="false" title="2025–2027">Last 2y</button>
    <button type="button" class="v2-years-preset" data-exp-horizon="3y" aria-pressed="false" title="2024–2027">Last 3y</button>
    <button type="button" class="v2-years-preset" data-exp-horizon="4y" aria-pressed="false" title="2023–2027">Last 4y</button>
    <button type="button" class="v2-years-preset" data-exp-horizon="5y" aria-pressed="false" title="2022–2027">Last 5y</button>
    <button type="button" class="v2-years-preset" data-exp-horizon="classic" aria-pressed="false">&le; 2021</button>
    <button type="button" class="v2-years-preset" data-exp-horizon="undated" aria-pressed="false">Only Undated</button>
    <span class="nb-exp-sep" aria-hidden="true">|</span>
    <span class="nb-exp-label">Basis:</span>
    <button type="button" class="v2-years-mode" data-exp-ymode="eff" aria-pressed="true">Effective (Pub/Push)</button>
    <button type="button" class="v2-years-mode" data-exp-ymode="pub" aria-pressed="false">Published Only</button>
    <button type="button" class="v2-years-mode" data-exp-ymode="push" aria-pressed="false">Code Push Only</button>
  </div>

  <div class="nb-exp-search-row">
    <div class="v2-search-wrapper nb-exp-search-wrap">
      <label for="nb-exp-search" class="visually-hidden">Search across all Nubenetes resources with optional operators</label>
      <input id="nb-exp-search" type="search" class="v2-search-input" placeholder="Search 12,161 links… Try: kubernetes last:3y license:permissive stars:>=5k -bsl" autocomplete="off" />
      <kbd class="v2-shortcut-hint" aria-hidden="true">/</kbd>
      <button type="button" id="nb-exp-clear" class="v2-search-clear" hidden aria-label="Clear search">&times;</button>
      <button type="button" class="v2-dsl-help-btn" popovertarget="nb-exp-dsl-pop" aria-label="Open query syntax guide" title="Power query syntax (last:, year:, pub:, pushed:, stars:, license:, cncf:, -exclude)">?</button>
    </div>
    <div id="nb-exp-dsl-pop" class="v2-dsl-popover" popover>
      <div class="v2-dsl-popover__head"><strong>Query Operators</strong><span>Click to append</span></div>
      <div class="v2-dsl-popover__chips">
        <button type="button" class="v2-dsl-chip" data-dsl-insert="last:1y">last:1y</button>
        <button type="button" class="v2-dsl-chip" data-dsl-insert="last:3y">last:3y</button>
        <button type="button" class="v2-dsl-chip" data-dsl-insert="last:4y">last:4y</button>
        <button type="button" class="v2-dsl-chip" data-dsl-insert="year:2025..2027">year:2025..2027</button>
        <button type="button" class="v2-dsl-chip" data-dsl-insert="year:2021-2024">year:2021-2024</button>
        <button type="button" class="v2-dsl-chip" data-dsl-insert="pub:2020-2022">pub:2020-2022</button>
        <button type="button" class="v2-dsl-chip" data-dsl-insert="year:<=2021">year:&lt;=2021</button>
        <button type="button" class="v2-dsl-chip" data-dsl-insert="pushed:12m">pushed:12m</button>
        <button type="button" class="v2-dsl-chip" data-dsl-insert="added:90d">added:90d</button>
        <button type="button" class="v2-dsl-chip" data-dsl-insert="stars:>=10k">stars:&gt;=10k</button>
        <button type="button" class="v2-dsl-chip" data-dsl-insert="impact:5">impact:5</button>
        <button type="button" class="v2-dsl-chip" data-dsl-insert="license:permissive">license:permissive</button>
        <button type="button" class="v2-dsl-chip" data-dsl-insert="license:restrictive">license:restrictive</button>
        <button type="button" class="v2-dsl-chip" data-dsl-insert="cncf:graduated">cncf:graduated</button>
        <button type="button" class="v2-dsl-chip" data-dsl-insert="archived:false">archived:false</button>
        <button type="button" class="v2-dsl-chip" data-dsl-insert="type:docs">type:docs</button>
        <button type="button" class="v2-dsl-chip" data-dsl-insert="lang:es">lang:es</button>
        <button type="button" class="v2-dsl-chip" data-dsl-insert="-bsl">-bsl</button>
      </div>
      <p class="v2-dsl-popover__note">Supports <code>last:Ny</code>, ranges <code>2021-2024</code> / <code>2021..2024</code> / <code>2023..</code>, phrases <code>"service mesh"</code>, and exclusions <code>-legacy</code> or <code>-license:agpl</code>.</p>
    </div>
  </div>

  <div class="nb-exp-controls-grid">
    <div class="nb-exp-field">
      <label for="nb-exp-dim" class="v2-sort-label">Dimension</label>
      <select id="nb-exp-dim" class="v2-sort-select"><option value="all">All Dimensions</option></select>
    </div>
    <div class="nb-exp-field">
      <label for="nb-exp-cat" class="v2-sort-label">Category Hub</label>
      <select id="nb-exp-cat" class="v2-sort-select"><option value="all">All 171 Category Hubs</option></select>
    </div>
    <div class="nb-exp-field nb-exp-year-range">
      <span class="v2-sort-label">Year Range</span>
      <div class="nb-exp-year-inputs">
        <input id="nb-exp-y1" type="number" min="2000" max="2035" placeholder="From" aria-label="Minimum year" class="nb-exp-num" />
        <span aria-hidden="true">–</span>
        <input id="nb-exp-y2" type="number" min="2000" max="2035" placeholder="To" aria-label="Maximum year" class="nb-exp-num" />
      </div>
    </div>
    <div class="nb-exp-field">
      <label for="nb-exp-sort" class="v2-sort-label">Sort By</label>
      <select id="nb-exp-sort" class="v2-sort-select">
        <option value="impact" selected>Relevance / Impact</option>
        <option value="newest">Newest Published</option>
        <option value="pushed">Recently Pushed (Code)</option>
        <option value="added">Recently Added to Nubenetes</option>
        <option value="stars">GitHub Stars</option>
      </select>
    </div>
  </div>

  <div class="nb-exp-facets" role="toolbar" focusgroup="toolbar wrap" aria-label="Multi-dimensional filters">
    <button type="button" class="v2-pill" data-exp-f="DE_FACTO" aria-pressed="false"><span class="v2-pill-label">De Facto</span></button>
    <button type="button" class="v2-pill" data-exp-f="STABLE" aria-pressed="false"><span class="v2-pill-label">Enterprise Stable</span></button>
    <button type="button" class="v2-pill" data-exp-f="EMERGING" aria-pressed="false"><span class="v2-pill-label">Emerging</span></button>
    <button type="button" class="v2-pill" data-exp-f="CNCF" aria-pressed="false"><span class="v2-pill-label">CNCF</span></button>
    <button type="button" class="v2-pill" data-exp-f="PERMISSIVE" aria-pressed="false"><span class="v2-pill-label">Permissive FOSS</span></button>
    <button type="button" class="v2-pill" data-exp-f="RESTRICTIVE" aria-pressed="false"><span class="v2-pill-label">Restrictive License</span></button>
    <button type="button" class="v2-pill" data-exp-f="ACTIVE_PUSH" aria-pressed="false"><span class="v2-pill-label">🟢 Active Push (12m)</span></button>
    <button type="button" class="v2-pill" data-exp-f="NO_ARCHIVED" aria-pressed="false"><span class="v2-pill-label">Exclude Archived/Legacy</span></button>
    <button type="button" class="v2-pill" data-exp-f="GITHUB" aria-pressed="false"><span class="v2-pill-label">GitHub</span></button>
    <button type="button" class="v2-pill" data-exp-f="DOCS" aria-pressed="false"><span class="v2-pill-label">Official Docs</span></button>
    <button type="button" class="v2-pill" data-exp-f="GUIDE" aria-pressed="false"><span class="v2-pill-label">Guide</span></button>
    <button type="button" class="v2-pill" data-exp-f="CASE_STUDY" aria-pressed="false"><span class="v2-pill-label">Case Study</span></button>
    <button type="button" class="v2-pill" data-exp-f="STARS_5" aria-pressed="false"><span class="v2-pill-label">5★ Essential</span></button>
    <button type="button" class="v2-pill" data-exp-f="GH_1K" aria-pressed="false"><span class="v2-pill-label">1k+ ⭐</span></button>
    <button type="button" class="v2-pill" data-exp-f="SPANISH" aria-pressed="false"><span class="v2-pill-label">Spanish</span></button>
    <button type="button" class="v2-pill" data-exp-f="INCLUDE_PUSH" aria-pressed="true" title="Treat active GitHub push year as matching the Year Range filter"><span class="v2-pill-label">Match Active Push</span></button>
    <button type="button" class="v2-pill" data-exp-f="INCLUDE_UNDATED" aria-pressed="false" title="Include resources with no known publication year inside Year Range queries"><span class="v2-pill-label">Include Undated</span></button>
  </div>

  <div class="nb-exp-status-bar">
    <p id="nb-exp-status" class="v2-stats-summary" role="status" aria-live="polite">Loading global index…</p>
    <div id="connect-mcp" class="nb-exp-actions">
      <button type="button" id="nb-exp-mcp-btn" class="v2-reset-btn nb-exp-mcp-trigger" command="show-modal" commandfor="nb-mcp-dialog">🔌 Connect MCP</button>
      <button type="button" id="nb-exp-share" class="v2-reset-btn">Share View</button>
      <button type="button" id="nb-exp-copy-md" class="v2-reset-btn">Copy Markdown</button>
      <button type="button" id="nb-exp-dl-csv" class="v2-reset-btn">Export CSV</button>
      <button type="button" id="nb-exp-dl-json" class="v2-reset-btn">Export JSON</button>
      <button type="button" id="nb-exp-reset" class="v2-reset-btn" hidden>Reset all</button>
    </div>
  </div>

  <div id="nb-exp-results" class="nb-exp-results"></div>
  <div class="nb-exp-more-wrap">
    <button type="button" id="nb-exp-more" class="nb-exp-more-btn" hidden>Load more results</button>
  </div>

  <dialog id="nb-mcp-dialog" class="nb-mcp-dialog" closedby="any" aria-labelledby="nb-mcp-dialog-title" data-mcp-url="https://mcp.nubenetes.com/mcp">
    <div class="nb-mcp-dialog__head">
      <div>
        <h1 id="nb-mcp-dialog-title" class="nb-mcp-dialog__title">Connect Nubenetes Public MCP Server</h1>
        <p class="nb-mcp-dialog__sub">Zero-auth Streamable HTTP · €0.00 cost · 5 read-only tools · 3 resources · 2 prompts</p>
      </div>
      <button type="button" class="nb-mcp-dialog__close" command="close" commandfor="nb-mcp-dialog" aria-label="Close MCP connection dialog">&times;</button>
    </div>
    <div class="nb-mcp-endpoint-bar">
      <code id="nb-mcp-url-code" class="nb-mcp-endpoint-url">https://mcp.nubenetes.com/mcp</code>
      <span class="nb-copy-wrap">
        <button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-url-code" aria-label="Copy MCP endpoint URL">Copy URL</button>
        <span class="nb-copy-tip" role="status"></span>
      </span>
      <button type="button" id="nb-mcp-ping-btn" class="nb-mcp-ping-btn">⚡ Test Live Server</button>
    </div>
    <p id="nb-mcp-ping-out" class="nb-mcp-ping-out" role="status" aria-live="polite"></p>
    <div class="nb-mcp-tabs">
      <div class="nb-mcp-tablist" role="tablist" focusgroup="tablist nomemory" aria-label="MCP client configuration">
        <button type="button" role="tab" id="nb-mcp-tab-claude" aria-selected="true" focusgroupstart>Claude Code &amp; Desktop</button>
        <button type="button" role="tab" id="nb-mcp-tab-cursor" aria-selected="false">Cursor &amp; Windsurf</button>
        <button type="button" role="tab" id="nb-mcp-tab-vscode" aria-selected="false">VS Code / Copilot</button>
        <button type="button" role="tab" id="nb-mcp-tab-agy" aria-selected="false">Antigravity &amp; Gemini CLI</button>
        <button type="button" role="tab" id="nb-mcp-tab-curl" aria-selected="false">cURL &amp; Local Python</button>
      </div>
      <div role="tabpanel" aria-labelledby="nb-mcp-tab-claude">
        <div class="nb-mcp-panel-inner">
          <div class="nb-mcp-snippet-row">
            <span class="nb-mcp-snippet-label">Claude Code CLI (1 command)</span>
            <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-snip-claude-cli" aria-label="Copy Claude Code command">Copy</button><span class="nb-copy-tip" role="status"></span></span>
          </div>
          <pre class="nb-mcp-pre"><code id="nb-mcp-snip-claude-cli">claude mcp add --transport http nubenetes https://mcp.nubenetes.com/mcp</code></pre>
          <div class="nb-mcp-snippet-row">
            <span class="nb-mcp-snippet-label">OpenAI Codex CLI (1 command)</span>
            <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-snip-codex-cli" aria-label="Copy OpenAI Codex command">Copy</button><span class="nb-copy-tip" role="status"></span></span>
          </div>
          <pre class="nb-mcp-pre"><code id="nb-mcp-snip-codex-cli">codex mcp add nubenetes --url https://mcp.nubenetes.com/mcp</code></pre>
          <div class="nb-mcp-snippet-row">
            <span class="nb-mcp-snippet-label">claude_desktop_config.json / .mcp.json</span>
            <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-snip-claude-json" aria-label="Copy Claude JSON config">Copy</button><span class="nb-copy-tip" role="status"></span></span>
          </div>
          <pre class="nb-mcp-pre"><code id="nb-mcp-snip-claude-json">{
  "mcpServers": {
    "nubenetes": {
      "type": "http",
      "url": "https://mcp.nubenetes.com/mcp"
    }
  }
}</code></pre>
        </div>
      </div>
      <div role="tabpanel" aria-labelledby="nb-mcp-tab-cursor" hidden="until-found">
        <div class="nb-mcp-panel-inner">
          <div class="nb-mcp-snippet-row">
            <span class="nb-mcp-snippet-label">~/.cursor/mcp.json or Windsurf mcp_config.json</span>
            <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-snip-cursor" aria-label="Copy Cursor JSON config">Copy</button><span class="nb-copy-tip" role="status"></span></span>
          </div>
          <pre class="nb-mcp-pre"><code id="nb-mcp-snip-cursor">{
  "mcpServers": {
    "nubenetes": {
      "url": "https://mcp.nubenetes.com/mcp"
    }
  }
}</code></pre>
        </div>
      </div>
      <div role="tabpanel" aria-labelledby="nb-mcp-tab-vscode" hidden="until-found">
        <div class="nb-mcp-panel-inner">
          <div class="nb-mcp-snippet-row">
            <span class="nb-mcp-snippet-label">.vscode/mcp.json</span>
            <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-snip-vscode" aria-label="Copy VS Code JSON config">Copy</button><span class="nb-copy-tip" role="status"></span></span>
          </div>
          <pre class="nb-mcp-pre"><code id="nb-mcp-snip-vscode">{
  "servers": {
    "nubenetes": {
      "type": "http",
      "url": "https://mcp.nubenetes.com/mcp"
    }
  }
}</code></pre>
        </div>
      </div>
      <div role="tabpanel" aria-labelledby="nb-mcp-tab-agy" hidden="until-found">
        <div class="nb-mcp-panel-inner">
          <div class="nb-mcp-snippet-row">
            <span class="nb-mcp-snippet-label">Google Antigravity CLI (1 command)</span>
            <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-snip-agy-cli" aria-label="Copy Antigravity CLI command">Copy</button><span class="nb-copy-tip" role="status"></span></span>
          </div>
          <pre class="nb-mcp-pre"><code id="nb-mcp-snip-agy-cli">agy mcp add nubenetes https://mcp.nubenetes.com/mcp</code></pre>
          <div class="nb-mcp-snippet-row">
            <span class="nb-mcp-snippet-label">Antigravity ~/.gemini/config/mcp_config.json</span>
            <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-snip-agy-json" aria-label="Copy Antigravity JSON config">Copy</button><span class="nb-copy-tip" role="status"></span></span>
          </div>
          <pre class="nb-mcp-pre"><code id="nb-mcp-snip-agy-json">{
  "mcpServers": {
    "nubenetes": {
      "serverUrl": "https://mcp.nubenetes.com/mcp"
    }
  }
}</code></pre>
          <div class="nb-mcp-snippet-row">
            <span class="nb-mcp-snippet-label">Gemini CLI ~/.gemini/settings.json</span>
            <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-snip-gemini" aria-label="Copy Gemini CLI JSON config">Copy</button><span class="nb-copy-tip" role="status"></span></span>
          </div>
          <pre class="nb-mcp-pre"><code id="nb-mcp-snip-gemini">{
  "mcpServers": {
    "nubenetes": {
      "httpUrl": "https://mcp.nubenetes.com/mcp"
    }
  }
}</code></pre>
        </div>
      </div>
      <div role="tabpanel" aria-labelledby="nb-mcp-tab-curl" hidden="until-found">
        <div class="nb-mcp-panel-inner">
          <div class="nb-mcp-snippet-row">
            <span class="nb-mcp-snippet-label">Direct HTTP JSON-RPC 2.0 &amp; Local Python Stdio</span>
            <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-snip-curl" aria-label="Copy cURL and Python commands">Copy</button><span class="nb-copy-tip" role="status"></span></span>
          </div>
          <pre class="nb-mcp-pre"><code id="nb-mcp-snip-curl">curl -sS -X POST "https://mcp.nubenetes.com/mcp" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'&#10;&#10;# Optional local Python stdlib CLI / stdio server
python3 -m src.nubenetes_mcp search --query "cilium ebpf" --min-year 2025 --license permissive --limit 10
python3 -m src.nubenetes_mcp --mcp</code></pre>
        </div>
      </div>
    </div>
    <p class="nb-mcp-dialog__foot"><a href="/mcp/"><strong>📖 Full English Setup &amp; Prompt Guide (/mcp/) &rarr;</strong></a> · Manifest: <a href="/.well-known/mcp.json" target="_blank" rel="noopener noreferrer"><code>/.well-known/mcp.json</code></a> · 5 read-only tools.</p>
  </dialog>
</div>

??? info "Query Nubenetes From Your IDE or AI Agent (Public Remote MCP & Local CLI)"
    - **Public Remote Streamable HTTP MCP (zero install, zero auth, €0.00):** `https://mcp.nubenetes.com/mcp` (manifest: [`/.well-known/mcp.json`](https://nubenetes.com/.well-known/mcp.json)). Click **🔌 Connect MCP** above for ready-to-paste snippets.
    - **Local Python stdlib MCP stdio server & CLI:**

    ```bash
    # CLI search example (any year range, license tier, CNCF maturity, or stars)
    python3 -m src.nubenetes_mcp search --query "cilium ebpf" --min-year 2025 --license permissive --limit 10

    # Start read-only MCP stdio server for Antigravity / Claude Code / Cursor / VS Code
    python3 -m src.nubenetes_mcp --mcp
    ```
