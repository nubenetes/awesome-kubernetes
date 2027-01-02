---
type: portal-guide
okf_version: "0.3"
name: "Connect Your AI to Nubenetes (Public MCP Server)"
trust: verified
freshness: active
description: "Step-by-step English guide to connect Claude, ChatGPT, Claude Code, OpenAI Codex, Cursor, VS Code, and Gemini CLI to Nubenetes's free public Streamable HTTP MCP server (https://mcp.nubenetes.com/mcp)."
search:
  boost: 3
---

# Connect Your AI to Nubenetes

<div id="nb-mcp-guide-page" class="nb-mcp-guide" markdown="0">
  <div class="nb-mcp-guide__hero">
    <p class="nb-mcp-guide__lead">Connect <strong>Claude, ChatGPT, Claude Code, OpenAI Codex, Cursor, VS Code, Gemini CLI</strong>, or any MCP-compatible assistant and ask in your own words (in English, Spanish, or any language). It is <strong>100% free (€0.00)</strong>, requires <strong>no Nubenetes account or API key</strong>, and is <strong>strictly read-only</strong> across <strong>12,161+ curated resources</strong>, <strong>133 original vector SVG Architecture Blueprints</strong>, and <strong>171 Category Hubs</strong>.</p>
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

Paste this prompt directly into your AI assistant. Coding agents (**Claude Code**, **Codex**, **Cursor**, **Gemini CLI**, **Antigravity**) can configure the server themselves; chat apps (**Claude**, **ChatGPT**) will tell you the exact buttons to click. Prefer to do it manually? Follow the step-by-step cards below.

<div class="nb-mcp-guide__card" markdown="0">
  <div class="nb-mcp-snippet-row">
    <span class="nb-mcp-snippet-label">Self-connecting setup prompt</span>
    <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-magic-prompt">Copy Prompt</button><span class="nb-copy-tip" role="status"></span></span>
  </div>
  <pre class="nb-mcp-pre nb-mcp-guide__prompt"><code id="nb-mcp-magic-prompt">Connect to Nubenetes, the curated Cloud Native, Kubernetes, and Enterprise AI architecture portal, so I can ask you about its verified tools, SPDX licenses, and SVG architecture blueprints.&#10;&#10;It is a public remote MCP server:
- Name: nubenetes
- URL: https://mcp.nubenetes.com/mcp
- Type: HTTP (Streamable HTTP), read-only, no account, API key, or password&#10;&#10;If you can add MCP servers yourself, configure it across my projects and tell me whether I need to restart anything. If you cannot, walk me step by step through adding it in this app (full instructions: https://nubenetes.com/mcp/).&#10;&#10;Whenever you answer using Nubenetes data, cite the direct resource URLs, publication or push years, SPDX licenses, and Nubenetes Architecture Blueprint links.</code></pre>
</div>

## Connect in Web AI Assistants

<div class="nb-mcp-guide__grid" markdown="0">
  <article class="nb-mcp-guide__card">
    <h3>In Claude (Claude Web and Desktop)</h3>
    <ol class="nb-mcp-guide__steps">
      <li>Open <a href="https://claude.ai/customize/connectors" target="_blank" rel="noopener noreferrer">claude.ai/customize/connectors</a> (or <strong>Settings → Connectors</strong> in Claude Desktop), click <strong>+ Add</strong>, and select <strong>Add custom connector</strong>.</li>
      <li>Paste the server URL:<div class="nb-mcp-guide__inline-url"><code id="nb-mcp-claude-web-url">https://mcp.nubenetes.com/mcp</code><span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-claude-web-url" aria-label="Copy URL for Claude">Copy</button><span class="nb-copy-tip" role="status"></span></span></div>Then click <strong>Continue</strong>, select <strong>No sign-in</strong>, and finish with <strong>Add</strong>.</li>
      <li>In any chat, click <strong>+</strong>, open <strong>Connectors</strong>, and switch <strong>nubenetes</strong> on.</li>
    </ol>
    <p class="nb-mcp-guide__note">Free Claude accounts allow one custom connector. On Team or Enterprise plans, your workspace administrator enables custom connectors.</p>
  </article>
  <article class="nb-mcp-guide__card">
    <h3>In ChatGPT (Web and Desktop)</h3>
    <ol class="nb-mcp-guide__steps">
      <li>Open <a href="https://chatgpt.com/" target="_blank" rel="noopener noreferrer">chatgpt.com</a>, go to <strong>Settings → Connectors</strong> (or custom MCP server / Developer Mode plugin creation), and click <strong>+</strong> / <strong>Create</strong>.</li>
      <li>Name it <code>nubenetes</code>, paste the Server URL:<div class="nb-mcp-guide__inline-url"><code id="nb-mcp-chatgpt-url">https://mcp.nubenetes.com/mcp</code><span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-chatgpt-url" aria-label="Copy URL for ChatGPT">Copy</button><span class="nb-copy-tip" role="status"></span></span></div>Choose <strong>No authentication</strong>, accept the confirmation prompt, and save.</li>
      <li>Enable <strong>nubenetes</strong> from the chat tools menu (or mention <code>@nubenetes</code>) and ask your question.</li>
    </ol>
    <p class="nb-mcp-guide__note">Availability of custom MCP servers depends on your OpenAI plan and workspace policy.</p>
  </article>
</div>

## Connect in Coding Agents and IDEs

<div class="nb-mcp-guide__grid" markdown="0">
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
    <h3>Cursor</h3>
    <div class="nb-mcp-snippet-row">
      <span class="nb-mcp-snippet-label"><code>~/.cursor/mcp.json</code> or <code>.cursor/mcp.json</code></span>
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
    <h3>Gemini CLI and Antigravity</h3>
    <div class="nb-mcp-snippet-row">
      <span class="nb-mcp-snippet-label"><code>~/.gemini/settings.json</code> / <code>mcp_config.json</code></span>
      <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-g-gemini">Copy JSON</button><span class="nb-copy-tip" role="status"></span></span>
    </div>
    <pre class="nb-mcp-pre"><code id="nb-mcp-g-gemini">{
  "mcpServers": {
    "nubenetes": {
      "httpUrl": "https://mcp.nubenetes.com/mcp"
    }
  }
}</code></pre>
  </article>
  <article class="nb-mcp-guide__card">
    <h3>Other Clients, cURL, and Offline Mode</h3>
    <p class="nb-mcp-guide__note">In Windsurf, Zed, Cline, Goose, LibreChat, or Open WebUI, add a remote <strong>HTTP (Streamable HTTP)</strong> MCP server with <strong>No Auth</strong> pointing to <code>https://mcp.nubenetes.com/mcp</code>. Discovery manifest: <a href="/.well-known/mcp.json" target="_blank" rel="noopener noreferrer"><code>/.well-known/mcp.json</code></a>.</p>
    <div class="nb-mcp-snippet-row">
      <span class="nb-mcp-snippet-label">Direct JSON-RPC or local Python stdio</span>
      <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-g-curl">Copy Snippet</button><span class="nb-copy-tip" role="status"></span></span>
    </div>
    <pre class="nb-mcp-pre"><code id="nb-mcp-g-curl">curl -sS -X POST "https://mcp.nubenetes.com/mcp" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'&#10;&#10;# Optional offline local Python stdlib MCP stdio server
python3 -m src.nubenetes_mcp search --query "cilium ebpf" --min-year 2025 --license permissive --limit 10
python3 -m src.nubenetes_mcp --mcp</code></pre>
  </article>
</div>

## What You Can Ask Nubenetes

<div class="nb-mcp-guide__qlist" markdown="0">
  <article class="nb-mcp-guide__qcard">
    <span class="nb-mcp-guide__qtag">Last 2 Years · Permissive FOSS</span>
    <p id="nb-mcp-q1" class="nb-mcp-guide__qtext">Using Nubenetes, recommend CNCF Graduated or Incubating Kubernetes networking and eBPF tools updated in the last 2 years under Apache-2.0 or MIT, plus matching SVG architecture blueprints.</p>
    <div class="nb-mcp-snippet-row"><span></span><span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-q1">Copy Question</button><span class="nb-copy-tip" role="status"></span></span></div>
  </article>
  <article class="nb-mcp-guide__qcard">
    <span class="nb-mcp-guide__qtag">Custom Year Range (2021–2023 vs 2025–2027)</span>
    <p id="nb-mcp-q2" class="nb-mcp-guide__qtext">Compare Kubernetes autoscaling tools published between 2021-2023 against 2025-2027 releases in Nubenetes, and link the HPA, KEDA, and Karpenter architecture blueprints.</p>
    <div class="nb-mcp-snippet-row"><span></span><span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-q2">Copy Question</button><span class="nb-copy-tip" role="status"></span></span></div>
  </article>
  <article class="nb-mcp-guide__qcard">
    <span class="nb-mcp-guide__qtag">License and Abandonment Audit</span>
    <p id="nb-mcp-q3" class="nb-mcp-guide__qtext">Run audit_stack_governance on terraform, vault, redis, cilium, argocd, prometheus, grafana, opentelemetry. Flag any BSL, SSPL, or AGPL licenses or archived repositories and suggest permissive FOSS alternatives.</p>
    <div class="nb-mcp-snippet-row"><span></span><span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-q3">Copy Question</button><span class="nb-copy-tip" role="status"></span></span></div>
  </article>
  <article class="nb-mcp-guide__qcard">
    <span class="nb-mcp-guide__qtag">EU Sovereign Cloud and VMware Exit</span>
    <p id="nb-mcp-q4" class="nb-mcp-guide__qtext">We are a European SRE team exiting VMware under DORA. Find sovereign-ready virtualization resources, KubeVirt and OpenShift Virtualization blueprints, and EU cloud providers in Nubenetes.</p>
    <div class="nb-mcp-snippet-row"><span></span><span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-q4">Copy Question</button><span class="nb-copy-tip" role="status"></span></span></div>
  </article>
  <article class="nb-mcp-guide__qcard">
    <span class="nb-mcp-guide__qtag">Enterprise AI Agents and Hybrid RAG</span>
    <p id="nb-mcp-q5" class="nb-mcp-guide__qtext">List fresh enterprise AI agent, MCP security, and hybrid RAG tools from the last 1 year in Nubenetes, along with the key AI Engineering SVG blueprints to review first.</p>
    <div class="nb-mcp-snippet-row"><span></span><span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-q5">Copy Question</button><span class="nb-copy-tip" role="status"></span></span></div>
  </article>
</div>

## Tools, Resources, and Prompts Reference

| Kind | Name | What It Returns |
| :--- | :--- | :--- |
| Tool | `search_resources` | Searches curated resources using `last_years` (`1..5`), `min_year`/`max_year`, `year_mode` (`effective`, `published`, `pushed`), `license_kind`, `cncf_status`, `min_gh_stars`, and Query DSL (`last:3y year:2021-2024 license:permissive -bsl`). |
| Tool | `search_blueprints` | Searches original Nubenetes vector SVG Architecture Blueprints by topic, track, cloud, or role. |
| Tool | `get_category_hub` | Loads a full category hub (metadata, top tags, and curated entries) by slug such as `kubernetes` or `ai-agents-mcp`. |
| Tool | `audit_stack_governance` | Audits up to 25 tools at once for `BSL`/`SSPL`/`AGPL` restrictive licenses, archived GitHub repos, and CNCF maturity. |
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
