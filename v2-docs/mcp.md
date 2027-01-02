---
type: portal-guide
okf_version: "0.3"
name: "Connect Your AI to Nubenetes (Public MCP Server)"
trust: verified
freshness: active
description: "Step-by-step English guide to connect Google Antigravity, Claude, ChatGPT, Cursor, VS Code Copilot, OpenAI Codex, Perplexity, Mistral Le Chat, and Gemini CLI to Nubenetes's free public Streamable HTTP MCP server (https://mcp.nubenetes.com/mcp)."
search:
  boost: 3
---

# Connect Your AI to Nubenetes

<div id="nb-mcp-guide-page" class="nb-mcp-guide" markdown="0">
  <div class="nb-mcp-guide__hero">
    <p class="nb-mcp-guide__lead">Connect <strong>Google Antigravity, Claude, ChatGPT, Cursor, VS Code Copilot, OpenAI Codex, Perplexity, Mistral Le Chat, Gemini CLI</strong>, or any MCP-compatible assistant and ask in your own words (in English, Spanish, or any language). It is <strong>100% free (€0.00)</strong>, requires <strong>no Nubenetes account or API key</strong>, and is <strong>strictly read-only</strong> across <strong>12,161+ curated resources</strong>, <strong>133 original vector SVG Architecture Blueprints</strong>, and <strong>171 Category Hubs</strong>.</p>
    <div class="nb-mcp-guide__caps">
      <span class="nb-mcp-guide__cap-pill">⏱️ Time Windows: 1–5y or Any [Y1–Y2] Range</span>
      <span class="nb-mcp-guide__cap-pill">⚖️ SPDX License &amp; BSL/SSPL/AGPL Audit</span>
      <span class="nb-mcp-guide__cap-pill">📐 133 Vector SVG Blueprints</span>
      <span class="nb-mcp-guide__cap-pill">🔒 €0.00 · Zero Auth · Zero Prompt Logging</span>
    </div>
    <div class="nb-mcp-guide__facts">
      <div class="nb-mcp-guide__fact">
        <span class="nb-mcp-guide__fact-label">Server Name</span>
        <code class="nb-mcp-guide__fact-val">nubenetes</code>
      </div>
      <div class="nb-mcp-guide__fact">
        <span class="nb-mcp-guide__fact-label">Server URL</span>
        <div class="nb-mcp-guide__inline-url"><code id="nb-mcp-page-url" class="nb-mcp-guide__fact-val">https://mcp.nubenetes.com/mcp</code><span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-page-url" aria-label="Copy Nubenetes MCP server URL">Copy</button><span class="nb-copy-tip" role="status"></span></span></div>
      </div>
      <div class="nb-mcp-guide__fact">
        <span class="nb-mcp-guide__fact-label">Protocol</span>
        <span class="nb-mcp-guide__fact-val">HTTP (Streamable HTTP · 2025-06-18)</span>
      </div>
      <div class="nb-mcp-guide__fact">
        <span class="nb-mcp-guide__fact-label">Authentication</span>
        <span class="nb-mcp-guide__fact-val">None (No sign-in or API key)</span>
      </div>
    </div>
    <div class="nb-mcp-guide__actions">
      <button type="button" id="nb-mcp-guide-ping-btn" class="nb-mcp-ping-btn" data-mcp-url="https://mcp.nubenetes.com/mcp">⚡ Test Live MCP Server</button>
      <a href="/.well-known/mcp.json" class="nb-home-mcp-card__manifest" target="_blank" rel="noopener noreferrer">/.well-known/mcp.json</a>
      <a href="/explore/" class="nb-home-mcp-card__manifest">🔎 Open Local Explorer</a>
      <p id="nb-mcp-guide-ping-out" class="nb-mcp-ping-out" role="status" aria-live="polite"></p>
    </div>
  </div>
</div>

## Copy, Paste, and You Are Done

Paste this prompt directly into your AI assistant. Coding agents (**Google Antigravity**, **Claude Code**, **OpenAI Codex**, **Cursor**, **VS Code Copilot**, **Gemini CLI**) can configure the server themselves; chat apps (**Claude**, **ChatGPT**, **Perplexity**, **Mistral Le Chat**) will tell you the exact buttons to click. Prefer to do it manually? Follow the step-by-step UI cards below.

<div class="nb-mcp-guide__card" markdown="0">
  <div class="nb-mcp-snippet-row">
    <span class="nb-mcp-snippet-label">Self-connecting setup prompt</span>
    <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-magic-prompt">Copy Prompt</button><span class="nb-copy-tip" role="status"></span></span>
  </div>
  <pre class="nb-mcp-pre nb-mcp-guide__prompt"><code id="nb-mcp-magic-prompt">Connect to Nubenetes, the curated Cloud Native, Kubernetes, and Enterprise AI architecture portal, so I can ask you about its verified tools, SPDX licenses, and SVG architecture blueprints.&#10;&#10;It is a public remote MCP server:
- Name: nubenetes
- URL: https://mcp.nubenetes.com/mcp
- Type: HTTP (Streamable HTTP), read-only, no account, API key, or password&#10;&#10;If you can add MCP servers yourself (Google Antigravity, Claude Code, OpenAI Codex, Cursor, VS Code Copilot, Gemini CLI), configure it across my projects (note: Antigravity uses 'serverUrl' in mcp_config.json; Gemini CLI uses 'httpUrl' in settings.json) and tell me whether I need to restart anything. If you cannot (Claude, ChatGPT, Perplexity, Mistral Le Chat), walk me step by step through adding it in this app (full guide: https://nubenetes.com/mcp/).&#10;&#10;Whenever you answer using Nubenetes data, cite the direct resource URLs, publication or push years, SPDX licenses, permissive alternatives when flagged, and Nubenetes Architecture Blueprint links.</code></pre>
</div>

## Connect via App and Editor UI

<div class="nb-mcp-guide__grid" markdown="0">
  <article class="nb-mcp-guide__card">
    <h3>Claude (Claude Web and Desktop)</h3>
    <ol class="nb-mcp-guide__steps">
      <li>Open <a href="https://claude.ai/customize/connectors" target="_blank" rel="noopener noreferrer">claude.ai/customize/connectors</a> (or <strong>Settings → Connectors</strong> in Claude Desktop), click <strong>+ Add</strong>, and select <strong>Add custom connector</strong>.</li>
      <li>Paste the server URL:<div class="nb-mcp-guide__inline-url"><code id="nb-mcp-ui-url-claude">https://mcp.nubenetes.com/mcp</code><span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-ui-url-claude" aria-label="Copy URL for Claude">Copy</button><span class="nb-copy-tip" role="status"></span></span></div>Click <strong>Continue</strong>, select <strong>No sign-in</strong>, and finish with <strong>Add</strong>.</li>
      <li>In any chat, click <strong>+</strong>, open <strong>Connectors</strong>, and switch <strong>nubenetes</strong> on.</li>
    </ol>
    <p class="nb-mcp-guide__note">Free Claude accounts allow one custom connector. On Team or Enterprise plans, your workspace admin enables custom connectors.</p>
  </article>
  <article class="nb-mcp-guide__card">
    <h3>ChatGPT (Web and Desktop)</h3>
    <ol class="nb-mcp-guide__steps">
      <li>Open <a href="https://chatgpt.com/" target="_blank" rel="noopener noreferrer">chatgpt.com</a>, go to <strong>Settings → Connectors</strong> (or custom MCP server / Developer Mode plugin creation), and click <strong>+</strong> / <strong>Create</strong>.</li>
      <li>Name it <code>nubenetes</code>, paste the Server URL:<div class="nb-mcp-guide__inline-url"><code id="nb-mcp-ui-url-chatgpt">https://mcp.nubenetes.com/mcp</code><span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-ui-url-chatgpt" aria-label="Copy URL for ChatGPT">Copy</button><span class="nb-copy-tip" role="status"></span></span></div>Choose <strong>No authentication</strong>, accept the confirmation prompt, and save.</li>
      <li>Enable <strong>nubenetes</strong> from the chat tools menu (or mention <code>@nubenetes</code>) and ask your question.</li>
    </ol>
    <p class="nb-mcp-guide__note">Availability of custom MCP servers depends on your OpenAI plan and workspace policy.</p>
  </article>
  <article class="nb-mcp-guide__card">
    <h3>Google Antigravity (App and IDE)</h3>
    <ol class="nb-mcp-guide__steps">
      <li><strong>Antigravity App:</strong> open <strong>Plugins → Installed</strong>, scroll to <strong>MCP Servers</strong>, click <strong>Add MCP Server (+)</strong>, and choose <strong>+ Custom</strong>. (In <strong>Antigravity IDE</strong>: click <strong>…</strong> in the agent panel → <strong>MCP Servers → Manage MCP Servers</strong>.)</li>
      <li>Enter the Server URL:<div class="nb-mcp-guide__inline-url"><code id="nb-mcp-ui-url-agy">https://mcp.nubenetes.com/mcp</code><span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-ui-url-agy" aria-label="Copy URL for Google Antigravity">Copy</button><span class="nb-copy-tip" role="status"></span></span></div>Click <strong>Continue</strong>, confirm name <code>nubenetes</code> (leave OAuth on <strong>Automatic</strong>, no extra headers needed), and click <strong>Add</strong>.</li>
      <li>Inspect or restart it anytime under <strong>MCP Servers</strong> or with <code>/mcp</code> in <code>agy</code> CLI.</li>
    </ol>
    <p class="nb-mcp-guide__note">If <strong>MCP Servers</strong> is hidden in the App, switch <strong>Settings → General → Interface Layout</strong> to <strong>Software Engineering</strong>.</p>
  </article>
  <article class="nb-mcp-guide__card">
    <h3>Cursor (Settings UI)</h3>
    <ol class="nb-mcp-guide__steps">
      <li>Open <strong>Cursor Settings</strong> (<code>Ctrl/Cmd + Shift + J</code>) and navigate to <strong>Tools and Integrations → MCP</strong>.</li>
      <li>Click <strong>Add new MCP server</strong> and register the remote URL in <code>mcp.json</code>:<div class="nb-mcp-guide__inline-url"><code id="nb-mcp-ui-url-cursor">https://mcp.nubenetes.com/mcp</code><span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-ui-url-cursor" aria-label="Copy URL for Cursor">Copy</button><span class="nb-copy-tip" role="status"></span></span></div></li>
      <li>Save the file and confirm <strong>nubenetes</strong> shows a green dot with <strong>5 tools</strong> enabled.</li>
    </ol>
    <p class="nb-mcp-guide__note">Cursor supports both global (<code>~/.cursor/mcp.json</code>) and per-repository (<code>.cursor/mcp.json</code>) configs.</p>
  </article>
  <article class="nb-mcp-guide__card">
    <h3>VS Code and GitHub Copilot (Command Palette UI)</h3>
    <ol class="nb-mcp-guide__steps">
      <li>Press <code>Ctrl/Cmd + Shift + P</code> to open the Command Palette and run <strong>MCP: Add Server</strong>.</li>
      <li>Select <strong>HTTP</strong> (Streamable HTTP) and paste the URL:<div class="nb-mcp-guide__inline-url"><code id="nb-mcp-ui-url-vscode">https://mcp.nubenetes.com/mcp</code><span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-ui-url-vscode" aria-label="Copy URL for VS Code">Copy</button><span class="nb-copy-tip" role="status"></span></span></div>Enter Server ID <code>nubenetes</code> and choose User or Workspace scope.</li>
      <li>Verify active tools with <strong>MCP: List Servers</strong> and query directly inside Copilot Agent mode.</li>
    </ol>
    <p class="nb-mcp-guide__note">No OAuth or API key prompt appears because the Nubenetes MCP server is public and read-only.</p>
  </article>
  <article class="nb-mcp-guide__card">
    <h3>Perplexity and Mistral Le Chat</h3>
    <ol class="nb-mcp-guide__steps">
      <li><strong>Perplexity:</strong> open <strong>Plugins → Add custom → Add MCP connector → Remote</strong>. <strong>Mistral Le Chat:</strong> open <strong>Settings → Connectors → Add custom MCP server</strong>.</li>
      <li>Enter name <code>nubenetes</code>, select <strong>Streamable HTTP</strong> / <strong>No authentication</strong>, and paste:<div class="nb-mcp-guide__inline-url"><code id="nb-mcp-ui-url-perp">https://mcp.nubenetes.com/mcp</code><span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-ui-url-perp" aria-label="Copy URL for Perplexity and Le Chat">Copy</button><span class="nb-copy-tip" role="status"></span></span></div></li>
      <li>Save and toggle <strong>nubenetes</strong> on inside your chat to pull verified links and blueprints.</li>
    </ol>
    <p class="nb-mcp-guide__note">Works identically in any other client supporting remote Streamable HTTP MCP with zero authentication.</p>
  </article>
</div>

## One-Line Terminal Commands and JSON Configs

<div class="nb-mcp-guide__grid" markdown="0">
  <article class="nb-mcp-guide__card">
    <h3>Google Antigravity (agy CLI and mcp_config.json)</h3>
    <div class="nb-mcp-snippet-row">
      <span class="nb-mcp-snippet-label">Run once in terminal (<code>agy</code> CLI)</span>
      <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-g-agy-cli">Copy Command</button><span class="nb-copy-tip" role="status"></span></span>
    </div>
    <pre class="nb-mcp-pre"><code id="nb-mcp-g-agy-cli">agy mcp add nubenetes https://mcp.nubenetes.com/mcp</code></pre>
    <div class="nb-mcp-snippet-row">
      <span class="nb-mcp-snippet-label"><code>~/.gemini/config/mcp_config.json</code> (uses <code>serverUrl</code>)</span>
      <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-g-agy-json">Copy JSON</button><span class="nb-copy-tip" role="status"></span></span>
    </div>
    <pre class="nb-mcp-pre"><code id="nb-mcp-g-agy-json">{
  "mcpServers": {
    "nubenetes": {
      "serverUrl": "https://mcp.nubenetes.com/mcp"
    }
  }
}</code></pre>
    <p class="nb-mcp-guide__note">Antigravity expects <code>serverUrl</code> (or <code>url</code>) — it does not support Gemini CLI's <code>httpUrl</code> key. Repo-scoped path: <code>.agents/mcp_config.json</code>.</p>
  </article>
  <article class="nb-mcp-guide__card">
    <h3>Claude Code</h3>
    <div class="nb-mcp-snippet-row">
      <span class="nb-mcp-snippet-label">Run once in your terminal</span>
      <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-g-claude-cli">Copy Command</button><span class="nb-copy-tip" role="status"></span></span>
    </div>
    <pre class="nb-mcp-pre"><code id="nb-mcp-g-claude-cli">claude mcp add --transport http nubenetes https://mcp.nubenetes.com/mcp</code></pre>
  </article>
  <article class="nb-mcp-guide__card">
    <h3>OpenAI Codex CLI</h3>
    <div class="nb-mcp-snippet-row">
      <span class="nb-mcp-snippet-label">Run once in your terminal</span>
      <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-g-codex-cli">Copy Command</button><span class="nb-copy-tip" role="status"></span></span>
    </div>
    <pre class="nb-mcp-pre"><code id="nb-mcp-g-codex-cli">codex mcp add nubenetes --url https://mcp.nubenetes.com/mcp</code></pre>
  </article>
  <article class="nb-mcp-guide__card">
    <h3>Cursor and Windsurf</h3>
    <div class="nb-mcp-snippet-row">
      <span class="nb-mcp-snippet-label"><code>~/.cursor/mcp.json</code> or Windsurf <code>mcp_config.json</code></span>
      <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-g-cursor">Copy JSON</button><span class="nb-copy-tip" role="status"></span></span>
    </div>
    <pre class="nb-mcp-pre"><code id="nb-mcp-g-cursor">{
  "mcpServers": {
    "nubenetes": {
      "url": "https://mcp.nubenetes.com/mcp"
    }
  }
}</code></pre>
  </article>
  <article class="nb-mcp-guide__card">
    <h3>VS Code and GitHub Copilot</h3>
    <div class="nb-mcp-snippet-row">
      <span class="nb-mcp-snippet-label"><code>.vscode/mcp.json</code></span>
      <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-g-vscode">Copy JSON</button><span class="nb-copy-tip" role="status"></span></span>
    </div>
    <pre class="nb-mcp-pre"><code id="nb-mcp-g-vscode">{
  "servers": {
    "nubenetes": {
      "type": "http",
      "url": "https://mcp.nubenetes.com/mcp"
    }
  }
}</code></pre>
  </article>
  <article class="nb-mcp-guide__card">
    <h3>Gemini CLI, cURL, and Offline Python Stdio</h3>
    <div class="nb-mcp-snippet-row">
      <span class="nb-mcp-snippet-label">Gemini CLI <code>~/.gemini/settings.json</code> (uses <code>httpUrl</code>)</span>
      <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-g-gemini">Copy JSON</button><span class="nb-copy-tip" role="status"></span></span>
    </div>
    <pre class="nb-mcp-pre"><code id="nb-mcp-g-gemini">{
  "mcpServers": {
    "nubenetes": {
      "httpUrl": "https://mcp.nubenetes.com/mcp"
    }
  }
}</code></pre>
    <div class="nb-mcp-snippet-row">
      <span class="nb-mcp-snippet-label">Direct JSON-RPC or offline Python <code>stdio</code></span>
      <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-g-curl">Copy Snippet</button><span class="nb-copy-tip" role="status"></span></span>
    </div>
    <pre class="nb-mcp-pre"><code id="nb-mcp-g-curl">curl -sS -X POST "https://mcp.nubenetes.com/mcp" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'&#10;&#10;# Optional offline local Python stdlib MCP stdio server
python3 -m src.nubenetes_mcp search --query "cilium ebpf" --min-year 2025 --license permissive --limit 10
python3 -m src.nubenetes_mcp --mcp</code></pre>
  </article>
</div>

## Real-World Usage Examples and Sample Outputs

Copy any question into your connected AI assistant, or expand **View sample tool call & output** to see the exact structured JSON returned by `https://mcp.nubenetes.com/mcp`.

<div class="nb-mcp-guide__qlist" markdown="0">
  <article class="nb-mcp-guide__qcard">
    <span class="nb-mcp-guide__qtag">Example 1 · Stack License and Abandonment Audit</span>
    <p id="nb-mcp-q1" class="nb-mcp-guide__qtext">Run audit_stack_governance on terraform, vault, redis, grafana, cilium, argocd, and prometheus. Flag any BSL, SSPL, or AGPL licenses or archived repositories and list permissive FOSS alternatives.</p>
    <div class="nb-mcp-snippet-row"><span></span><span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-q1">Copy Question</button><span class="nb-copy-tip" role="status"></span></span></div>
    <details class="nb-mcp-example-details">
      <summary>View sample tool call &amp; live JSON output</summary>
      <span class="nb-mcp-example-label">Tool call</span>
      <pre class="nb-mcp-pre"><code>{
  "tool": "audit_stack_governance",
  "arguments": {
    "tools": [
      "terraform",
      "vault",
      "redis",
      "grafana",
      "cilium",
      "argocd",
      "prometheus"
    ]
  }
}</code></pre>
      <span class="nb-mcp-example-label">Sample response (enriched with governance overlay)</span>
      <pre class="nb-mcp-pre"><code>{
  "source": "explore-index",
  "audited": 7,
  "results": [
    {
      "query": "terraform",
      "status": "flagged",
      "risks": [
        "restrictive_license"
      ],
      "license": "BSL-1.1",
      "url": "https://github.com/hashicorp/terraform",
      "permissive_alternatives": [
        "OpenTofu",
        "Pulumi",
        "Crossplane"
      ]
    },
    {
      "query": "vault",
      "status": "flagged",
      "risks": [
        "restrictive_license"
      ],
      "license": "BSL-1.1",
      "url": "https://github.com/hashicorp/vault",
      "permissive_alternatives": [
        "OpenBao",
        "External Secrets Operator"
      ]
    },
    {
      "query": "redis",
      "status": "flagged",
      "risks": [
        "restrictive_license"
      ],
      "license": "AGPL-3.0 / RSALv2 / SSPLv1",
      "url": "https://github.com/redis/redis",
      "permissive_alternatives": [
        "Valkey",
        "Dragonfly"
      ]
    },
    {
      "query": "grafana",
      "status": "flagged",
      "risks": [
        "restrictive_license"
      ],
      "license": "AGPL-3.0",
      "url": "https://github.com/grafana/grafana",
      "permissive_alternatives": [
        "Perses"
      ]
    },
    {
      "query": "cilium",
      "status": "ok",
      "risks": [],
      "license": "Apache-2.0",
      "cncf_status": "graduated",
      "url": "https://github.com/cilium/cilium",
      "pushed_at": "2026-12"
    },
    {
      "query": "argocd",
      "status": "ok",
      "risks": [],
      "license": "Apache-2.0",
      "cncf_status": "graduated",
      "url": "https://github.com/argoproj/argo-cd",
      "pushed_at": "2026-12"
    },
    {
      "query": "prometheus",
      "status": "ok",
      "risks": [],
      "license": "Apache-2.0",
      "cncf_status": "graduated",
      "url": "https://github.com/prometheus/prometheus",
      "pushed_at": "2026-10"
    }
  ]
}</code></pre>
    </details>
  </article>
  <article class="nb-mcp-guide__qcard">
    <span class="nb-mcp-guide__qtag">Example 2 · Last 2 Years and Permissive CNCF</span>
    <p id="nb-mcp-q2" class="nb-mcp-guide__qtext">Using Nubenetes, list CNCF Graduated Kubernetes tools updated in the last 2 years under Apache-2.0 or MIT, sorted by GitHub stars, plus links to their category hubs.</p>
    <div class="nb-mcp-snippet-row"><span></span><span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-q2">Copy Question</button><span class="nb-copy-tip" role="status"></span></span></div>
    <details class="nb-mcp-example-details">
      <summary>View sample tool call &amp; live JSON output</summary>
      <span class="nb-mcp-example-label">Tool call</span>
      <pre class="nb-mcp-pre"><code>{
  "tool": "search_resources",
  "arguments": {
    "last_years": 2,
    "license_kind": "permissive",
    "cncf_status": "graduated",
    "sort_by": "stars",
    "limit": 4
  }
}</code></pre>
      <span class="nb-mcp-example-label">Sample response (live catalog data)</span>
      <pre class="nb-mcp-pre"><code>{
  "source": "explore-index",
  "total_matches": 10,
  "returned": 4,
  "sort_by": "stars",
  "year_mode": "effective",
  "results": [
    {
      "title": "Kubernetes",
      "url": "https://github.com/kubernetes/kubernetes",
      "category": "kubernetes",
      "license": "Apache-2.0",
      "cncf_status": "graduated",
      "pushed_at": "2026-11",
      "gh_stars": 129107
    },
    {
      "title": "Prometheus",
      "url": "https://github.com/prometheus/prometheus",
      "category": "prometheus",
      "license": "Apache-2.0",
      "cncf_status": "graduated",
      "pushed_at": "2026-10",
      "gh_stars": 66763
    },
    {
      "title": "Istio",
      "url": "https://github.com/istio/istio",
      "category": "istio",
      "license": "Apache-2.0",
      "cncf_status": "graduated",
      "pushed_at": "2026-11",
      "gh_stars": 38478
    },
    {
      "title": "Helm",
      "url": "https://github.com/helm/helm",
      "category": "helm",
      "license": "Apache-2.0",
      "cncf_status": "graduated",
      "pushed_at": "2026-10",
      "gh_stars": 30385
    }
  ]
}</code></pre>
    </details>
  </article>
  <article class="nb-mcp-guide__qcard">
    <span class="nb-mcp-guide__qtag">Example 3 · Custom Year Range (2021–2023 vs 2025–2027)</span>
    <p id="nb-mcp-q3" class="nb-mcp-guide__qtext">Compare Kubernetes autoscaling tools published between 2021-2023 against 2025-2027 releases in Nubenetes, and link the HPA, KEDA, and Karpenter architecture blueprints.</p>
    <div class="nb-mcp-snippet-row"><span></span><span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-q3">Copy Question</button><span class="nb-copy-tip" role="status"></span></span></div>
    <details class="nb-mcp-example-details">
      <summary>View multi-call workflow</summary>
      <span class="nb-mcp-example-label">Tool calls</span>
      <pre class="nb-mcp-pre"><code>[
  {
    "tool": "search_resources",
    "arguments": {
      "query": "autoscaling pub:2021-2023",
      "limit": 5
    }
  },
  {
    "tool": "search_resources",
    "arguments": {
      "query": "autoscaling",
      "last_years": 2,
      "year_mode": "published",
      "limit": 5
    }
  },
  {
    "tool": "search_blueprints",
    "arguments": {
      "query": "autoscaling",
      "limit": 3
    }
  }
]</code></pre>
      <span class="nb-mcp-example-label">Date basis tip</span>
      <pre class="nb-mcp-pre"><code>{
  "window_a": "pub:2021-2023 (year_mode=published \u2014 original publication date)",
  "window_b": "last_years=2 (2025-2027 fresh releases)",
  "note": "Use year_mode='effective' (default) to include mature repos still actively pushed in 2026."
}</code></pre>
    </details>
  </article>
  <article class="nb-mcp-guide__qcard">
    <span class="nb-mcp-guide__qtag">Example 4 · EU Sovereign Cloud and VMware Exit</span>
    <p id="nb-mcp-q4" class="nb-mcp-guide__qtext">We are a European SRE team exiting VMware under DORA. Find sovereign-ready virtualization resources, KubeVirt and OpenShift Virtualization blueprints, and direct SVG URLs in Nubenetes.</p>
    <div class="nb-mcp-snippet-row"><span></span><span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-q4">Copy Question</button><span class="nb-copy-tip" role="status"></span></span></div>
    <details class="nb-mcp-example-details">
      <summary>View sample tool call &amp; live JSON output</summary>
      <span class="nb-mcp-example-label">Tool call</span>
      <pre class="nb-mcp-pre"><code>{
  "tool": "search_blueprints",
  "arguments": {
    "query": "vmware exit",
    "limit": 2
  }
}</code></pre>
      <span class="nb-mcp-example-label">Sample response (direct SVG URLs included)</span>
      <pre class="nb-mcp-pre"><code>{
  "source": "explore-index",
  "total_matches": 3,
  "returned": 2,
  "results": [
    {
      "title": "Architecture Comparison: KubeVirt vs. KubeSwift for Enterprise VMs, Kubernetes-on-Kubernetes and AI Agent Sandboxes",
      "url": "https://nubenetes.com/kubernetes-on-premise/#architectural-blueprint-kubevirt-vs-kubeswift-enterprise-virtualization-and-ai-agent-microvm-comparison",
      "svg_url": "https://nubenetes.com/images/nubenetes_kubevirt_vs_kubeswift_comparison.svg",
      "clouds": [
        "EU Sovereign &amp; On-Prem",
        "Kubernetes &amp; CNCF"
      ]
    },
    {
      "title": "Enterprise Kubernetes Virtualization and VMware Exit Platforms: OpenShift Virtualization 5 vs. SUSE Harvester (RKE2)",
      "category_slug": "vmware-exit-virtualization",
      "clouds": [
        "EU Sovereign &amp; On-Prem",
        "Kubernetes &amp; CNCF"
      ]
    }
  ]
}</code></pre>
    </details>
  </article>
  <article class="nb-mcp-guide__qcard">
    <span class="nb-mcp-guide__qtag">Example 5 · Enterprise AI Agents and Hybrid RAG</span>
    <p id="nb-mcp-q5" class="nb-mcp-guide__qtext">List fresh enterprise AI agent, MCP security, and hybrid RAG tools from the last 1 year in Nubenetes, along with the key AI Engineering SVG blueprints to review first.</p>
    <div class="nb-mcp-snippet-row"><span></span><span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-q5">Copy Question</button><span class="nb-copy-tip" role="status"></span></span></div>
    <details class="nb-mcp-example-details">
      <summary>View tool call preview</summary>
      <pre class="nb-mcp-pre"><code>[
  {
    "tool": "get_category_hub",
    "arguments": {
      "slug": "ai-agents-mcp"
    }
  },
  {
    "tool": "search_resources",
    "arguments": {
      "query": "mcp security",
      "last_years": 1,
      "limit": 5
    }
  }
]</code></pre>
    </details>
  </article>
  <article class="nb-mcp-guide__qcard">
    <span class="nb-mcp-guide__qtag">Example 6 · Kubernetes v1.38 GPU DRA and eBPF</span>
    <p id="nb-mcp-q6" class="nb-mcp-guide__qtext">Find Nubenetes architecture blueprints covering Kubernetes v1.38 GPU DRA partitioning, Dynamic Pods for AI agents, and eBPF observability with OpenTelemetry.</p>
    <div class="nb-mcp-snippet-row"><span></span><span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-q6">Copy Question</button><span class="nb-copy-tip" role="status"></span></span></div>
    <details class="nb-mcp-example-details">
      <summary>View tool call preview</summary>
      <pre class="nb-mcp-pre"><code>[
  {
    "tool": "search_blueprints",
    "arguments": {
      "query": "1.38",
      "limit": 5
    }
  },
  {
    "tool": "search_blueprints",
    "arguments": {
      "query": "ebpf opentelemetry",
      "limit": 5
    }
  }
]</code></pre>
    </details>
  </article>
</div>

## Power Query DSL Cheat Sheet

The exact same operator grammar works inside MCP `search_resources`, the [Global Resource Explorer (`/explore/`)](/explore/), and all 171 Category Hubs:

| Operator | Example | Effect |
| :--- | :--- | :--- |
| `last:Ny` | `last:1y`, `last:2y`, `last:4y` | Rolling horizon back `N` years from the current portal year. |
| `year:A-B` / `year:A..B` | `year:2021-2024` | Effective year range (max of published or GitHub push year). |
| `pub:A-B` | `pub:2020-2022` | Strictly original publication year range. |
| `pushed:Nm` | `pushed:12m` | GitHub repositories pushed within the last `N` months. |
| `stars:>=N` | `stars:>=10k` | Minimum GitHub star count (`k` suffix supported). |
| `impact:N` | `impact:5` | Minimum Nubenetes architectural impact rating (`1..5`). |
| `license:...` | `license:permissive`, `license:restrictive` | Filter SPDX license class (`-bsl` excludes terms). |
| `cncf:...` | `cncf:graduated`, `cncf:incubating` | Filter CNCF maturity status. |
| `archived:false` | `archived:false` | Hide archived upstream GitHub repositories. |
| `type:docs` / `lang:es` | `type:docs`, `lang:es` | Official vendor/project docs or Spanish-language resources. |

## Tools, Resources, and Prompts Reference

| Kind | Name | What It Returns |
| :--- | :--- | :--- |
| Tool | `search_resources` | Searches curated resources using `last_years` (`1..5`), `min_year`/`max_year`, `year_mode` (`effective`, `published`, `pushed`), `license_kind`, `cncf_status`, `min_gh_stars`, and Query DSL. |
| Tool | `search_blueprints` | Searches original Nubenetes vector SVG Architecture Blueprints by topic, track, cloud, or role. |
| Tool | `get_category_hub` | Loads a full category hub (metadata, top tags, and curated entries) by slug such as `kubernetes` or `ai-agents-mcp`. |
| Tool | `audit_stack_governance` | Audits up to 25 tools at once for `BSL`/`SSPL`/`AGPL`/`ELv2` restrictive licenses (with authoritative governance overlay &amp; permissive alternatives), archived GitHub repos, and CNCF maturity. |
| Tool | `list_categories` | Lists Nubenetes dimensions and Category Hubs with resource counts and slugs. |
| Resource | `nubenetes://portal/overview` | High-level portal summary and counts. |
| Resource | `nubenetes://portal/blueprints` | Structured SVG Architecture Blueprints catalog JSON. |
| Resource | `nubenetes://portal/llms.txt` | Concise `llms.txt` portal orientation guide. |
| Prompt | `recommend-cloud-native-stack` | Guided architecture recommendation prompt template. |
| Prompt | `audit-bill-of-materials` | Guided SPDX license and lifecycle audit prompt template. |

## Before You Rely on an Answer

- **Open the cited link and SVG blueprint:** AI assistants can oversimplify details or miss trade-offs. Always check the linked upstream repository, SPDX license, and Nubenetes blueprint before making production decisions.
- **Mind what you share in your chat:** Conversations are processed by your AI assistant provider under their own privacy terms. Never paste secrets, tokens, or internal credentials. Nubenetes's isolated zero-secret `mcp` Worker receives only the read-only search parameters and stores zero user accounts, cookies, or chat logs.
- **Designed for interactive queries, not bulk scraping:** Fair-use protection limits clients to `120 requests/minute per IP` at `€0.00`. If you need the full dataset offline, download [`/api/explore-index.json`](/api/explore-index.json), [`/api/index.json`](/api/index.json), or [`/llms-full.txt`](/llms-full.txt).
- **Prefer zero external AI?** Filter, inspect, and export everything 100% locally in your browser with the [**Global Resource Explorer (`/explore/`)**](/explore/).
