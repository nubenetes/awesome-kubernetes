"""Deterministic SVG diagram and Markdown blueprint generator for 'The AI Engineering Big Picture'."""

from __future__ import annotations

import html
import math
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SVG_OUT = REPO_ROOT / "docs" / "images" / "ai-big-picture.svg"

CANVAS_WIDTH = 1164
CANVAS_HEIGHT = 1216
CENTER_Y = 656.0
CARD_BG = "#F6F8FC"

# Left-shifted nested circles (innermost to outermost definition, drawn outermost first).
# Mirrors the concentric geometry of 'The DevOps Big Picture' while introducing a distinct
# WCAG-AA-verified cool AI spectrum from LLM Core -> RAG & Memory -> AI & MCP Agents -> Enterprise AI -> LLMOps & Evals.
LAYERS: list[dict[str, Any]] = [
    {
        "id": "llm_core",
        "name": "LLM Core",
        "quote": ["\u201cIt worked in", "the playground.\u201d"],
        "cx": 254.0,
        "r": 128.0,
        "fill": "#E8E5FA",
        "stroke": "#8B7FD6",
        "divider": "#ADA4E5",
        "pill_bg": "#4338CA",
        "pill_w": 148.0,
        "pill_h": 34.0,
        "sectors": [],
    },
    {
        "id": "rag_memory",
        "name": "RAG & Memory",
        "quote": ["\u201cWhy did RAG retrieve", "the 2021 policy?\u201d"],
        "cx": 331.0,
        "r": 219.0,
        "fill": "#DDF3F5",
        "stroke": "#56B3BE",
        "divider": "#86CBD3",
        "pill_bg": "#0E6470",
        "pill_w": 136.0,
        "pill_h": 34.0,
        "pill_cx": 466.0,
        "sectors": [
            {"lines": ["Chunking &", "Ingestion"], "angle_start": -118.0, "angle_end": -84.0},
            {"lines": ["Hybrid Search", "(BM25 + Vec)"], "angle_start": -84.0, "angle_end": -50.0},
            {"lines": ["Vector DBs", "& pgvector"], "angle_start": -50.0, "angle_end": -18.0},
            {"lines": ["Reranking"], "angle_start": 22.0, "angle_end": 54.0},
            {"lines": ["GraphRAG &", "PageIndex"], "angle_start": 54.0, "angle_end": 86.0},
            {"lines": ["Agent", "Memory"], "angle_start": 86.0, "angle_end": 118.0},
        ],
    },
    {
        "id": "mcp_agents",
        "name": "AI & MCP Agents",
        "quote": ["\u201cThe agent called", "the tool 47 times.\u201d"],
        "cx": 411.0,
        "r": 313.0,
        "fill": "#DDF4E8",
        "stroke": "#5CB68B",
        "divider": "#8BD0AE",
        "pill_bg": "#116142",
        "pill_w": 148.0,
        "pill_h": 34.0,
        "pill_cx": 638.0,
        "sectors": [
            {"lines": ["MCP Servers", "& Clients"], "angle_start": -120.0, "angle_end": -94.0},
            {"lines": ["Tool Use &", "Schemas"], "angle_start": -94.0, "angle_end": -68.0},
            {"lines": ["Stateful", "Graphs"], "angle_start": -68.0, "angle_end": -42.0},
            {"lines": ["A2A Multi-", "Agent"], "angle_start": -42.0, "angle_end": -16.0},
            {"lines": ["Code", "Sandboxes"], "angle_start": 20.0, "angle_end": 50.0},
            {"lines": ["Human-in-", "the-Loop"], "angle_start": 50.0, "angle_end": 84.0},
            {"lines": ["Durable", "Workflows"], "angle_start": 84.0, "angle_end": 118.0},
        ],
    },
    {
        "id": "enterprise_ai",
        "name": "AI & K8s Platform",
        "quote": ["\u201cI shipped one copilot.", "Now I\u2019m tuning", "KV cache on K8s.\u201d"],
        "cx": 495.0,
        "r": 411.0,
        "fill": "#DFECFA",
        "stroke": "#659AD2",
        "divider": "#93BAE3",
        "pill_bg": "#1B4F8C",
        "pill_w": 158.0,
        "pill_h": 34.0,
        "pill_cx": 815.0,
        "sectors": [
            {"lines": ["Gateway API", "& AI Routing"], "angle_start": -118.0, "angle_end": -82.0},
            {"lines": ["K8s AI Platforms", "(RHOAI / KAITO)"], "angle_start": -82.0, "angle_end": -48.0},
            {"lines": ["Cloud AI", "Foundries"], "angle_start": -48.0, "angle_end": -15.0},
            {"lines": ["vLLM, llm-d", "& KServe"], "angle_start": 22.0, "angle_end": 55.0},
            {"lines": ["GPU Scheduling", "(DRA / Kueue)"], "angle_start": 55.0, "angle_end": 88.0},
            {"lines": ["Agent IAM &", "Zero-Trust RBAC"], "angle_start": 88.0, "angle_end": 120.0},
        ],
    },
    {
        "id": "llmops_evals",
        "name": "LLMOps & Evals",
        "quote": ["\u201cWho burned \u20ac40k", "in tokens overnight?\u201d"],
        "cx": 582.0,
        "r": 512.0,
        "fill": "#F9E3EE",
        "stroke": "#C97BA3",
        "divider": "#DDA0BF",
        "pill_bg": "#881D55",
        "pill_w": 152.0,
        "pill_h": 34.0,
        "pill_cx": 1000.0,
        "sectors": [
            {"lines": ["Eval Harnesses", "& CI Gates"], "angle_start": -120.0, "angle_end": -92.0},
            {"lines": ["OTel GenAI", "Tracing"], "angle_start": -92.0, "angle_end": -65.0},
            {"lines": ["Guardrails &", "PII Shields"], "angle_start": -65.0, "angle_end": -38.0},
            {"lines": ["Red Teaming", "& Safety"], "angle_start": -38.0, "angle_end": -12.0},
            {"lines": ["Model Drift", "& Fallbacks"], "angle_start": 18.0, "angle_end": 44.0},
            {"lines": ["Semantic", "Caching"], "angle_start": 44.0, "angle_end": 70.0},
            {"lines": ["EU AI Act", "& Audit Logs"], "angle_start": 70.0, "angle_end": 96.0},
            {"lines": ["Token", "FinOps"], "angle_start": 96.0, "angle_end": 122.0},
        ],
    },
]


def _inner_ray_distance(cx_out: float, r_in: float, cx_in: float, angle_deg: float) -> float:
    """Distance from (cx_out, CY) along angle_deg to inner circle (cx_in, CY, r_in)."""
    theta = math.radians(angle_deg)
    delta = cx_out - cx_in
    b = delta * math.cos(theta)
    disc = b * b - (delta * delta - r_in * r_in)
    return -b + math.sqrt(max(disc, 0.0))


def _polar_point(cx: float, cy: float, radius: float, angle_deg: float) -> tuple[float, float]:
    theta = math.radians(angle_deg)
    return cx + radius * math.cos(theta), cy + radius * math.sin(theta)


def _render_multiline_text(
    x: float,
    y: float,
    text_lines: list[str],
    *,
    font_size: float = 14.5,
    font_weight: str = "600",
    fill: str = "#111827",
    line_height: float = 17.5,
    extra_attrs: str = "",
) -> str:
    """Render vertically and horizontally centered multiline SVG text."""
    escaped = [html.escape(line) for line in text_lines]
    start_dy = -0.5 * (len(escaped) - 1) * line_height
    attrs = f" {extra_attrs.strip()}" if extra_attrs.strip() else ""
    parts = [
        f'  <text x="{x:.1f}" y="{y:.1f}" text-anchor="middle" dominant-baseline="central" '
        f'class="font-sans" font-size="{font_size}" font-weight="{font_weight}" fill="{fill}"{attrs}>'
    ]
    for idx, line in enumerate(escaped):
        dy = start_dy if idx == 0 else line_height
        parts.append(f'<tspan x="{x:.1f}" dy="{dy:.1f}">{line}</tspan>')
    parts.append("</text>")
    return "".join(parts)


def render_ai_big_picture_svg() -> str:
    """Render the vendor-neutral 'From Prompts to MCP Agents: The AI Engineering Big Picture' SVG."""
    lines: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {CANVAS_WIDTH} {CANVAS_HEIGHT}" width="100%" '
        f'role="img" aria-labelledby="ai-bp-title ai-bp-desc">',
        '  <title id="ai-bp-title">From Prompts to MCP Agents: The AI Engineering Big Picture</title>',
        '  <desc id="ai-bp-desc">Five concentric layers of the Enterprise AI, Kubernetes, RAG, and Agentic Stack: '
        'LLM Core, RAG and Memory, AI and MCP Agents, AI and K8s Platform, and LLMOps and Evals.</desc>',
        "  <defs>",
        "    <style>",
        '      .font-sans { font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }',
        '      .font-mono { font-family: "Roboto Mono", ui-monospace, SFMono-Regular, Menlo, monospace; }',
        "    </style>",
        "  </defs>",
        # Card background
        f'  <rect x="2" y="2" width="{CANVAS_WIDTH - 4}" height="{CANVAS_HEIGHT - 4}" rx="22" '
        f'fill="{CARD_BG}" stroke="#CBD5E1" stroke-width="2" />',
        # Header
        f'  <text x="{CANVAS_WIDTH / 2:.1f}" y="48" text-anchor="middle" class="font-sans" font-size="23" '
        f'font-weight="700" fill="#1E293B">'
        f'From <tspan class="font-mono" fill="#4338CA" font-weight="700">prompt</tspan> to '
        f'<tspan class="font-mono" fill="#4338CA" font-weight="700">MCP</tspan> Agents:</text>',
        f'  <text x="{CANVAS_WIDTH / 2:.1f}" y="94" text-anchor="middle" class="font-sans" font-size="42" '
        f'font-weight="800" fill="#0F172A">The AI Engineering Big Picture</text>',
        f'  <text x="{CANVAS_WIDTH / 2:.1f}" y="124" text-anchor="middle" class="font-sans" font-size="14.5" '
        f'font-weight="500" fill="#334155">Enterprise AI, Kubernetes &amp; MCP Agentic Stack: every production layer builds on the one before it</text>',
    ]

    # 1. Draw concentric circle fills & borders from outermost to innermost
    for layer in reversed(LAYERS):
        lines.append(
            f'  <circle cx="{layer["cx"]:.1f}" cy="{CENTER_Y:.1f}" r="{layer["r"]:.1f}" '
            f'fill="{layer["fill"]}" stroke="{layer["stroke"]}" stroke-width="2.2" />'
        )

    # 2. Draw radial sector divider lines & labels for outer rings (layers 1..4)
    for idx in range(1, len(LAYERS)):
        outer = LAYERS[idx]
        inner = LAYERS[idx - 1]
        cx_out, r_out = outer["cx"], outer["r"]
        cx_in, r_in = inner["cx"], inner["r"]

        boundary_angles: list[float] = []
        for sec in outer["sectors"]:
            for ang in (sec["angle_start"], sec["angle_end"]):
                if not any(abs(ang - existing) < 1e-6 for existing in boundary_angles):
                    boundary_angles.append(ang)

        for ang in boundary_angles:
            t_in = _inner_ray_distance(cx_out, r_in, cx_in, ang)
            x1, y1 = _polar_point(cx_out, CENTER_Y, t_in, ang)
            x2, y2 = _polar_point(cx_out, CENTER_Y, r_out, ang)
            lines.append(
                f'  <line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                f'stroke="{outer["divider"]}" stroke-width="1.3" />'
            )

        for sec in outer["sectors"]:
            ang_mid = 0.5 * (sec["angle_start"] + sec["angle_end"])
            t_in = _inner_ray_distance(cx_out, r_in, cx_in, ang_mid)
            t_mid = t_in + 0.50 * (r_out - t_in)
            tx, ty = _polar_point(cx_out, CENTER_Y, t_mid, ang_mid)
            lines.append(
                _render_multiline_text(
                    tx,
                    ty,
                    sec["lines"],
                    font_size=15.0,
                    font_weight="600",
                    fill="#111827",
                    line_height=18.0,
                    extra_attrs=f'data-role="sector-label" data-layer="{outer["id"]}"',
                )
            )

    # 3. Innermost circle (LLM Core) internal layout (chord-clipped dividers around central pill)
    core = LAYERS[0]
    lx, lr = core["cx"], core["r"]
    top_div_y = -62.0
    bot_div_y = 64.0
    top_chord = math.sqrt(lr * lr - top_div_y * top_div_y)
    bot_chord = math.sqrt(lr * lr - bot_div_y * bot_div_y)
    lines.append(
        f'  <line x1="{lx:.1f}" y1="{CENTER_Y - lr:.1f}" x2="{lx:.1f}" y2="{CENTER_Y - 24.0:.1f}" '
        f'stroke="{core["divider"]}" stroke-width="1.2" />'
    )
    lines.append(
        f'  <line x1="{lx - top_chord:.1f}" y1="{CENTER_Y + top_div_y:.1f}" x2="{lx + top_chord:.1f}" y2="{CENTER_Y + top_div_y:.1f}" '
        f'stroke="{core["divider"]}" stroke-width="1.2" />'
    )
    lines.append(
        f'  <line x1="{lx:.1f}" y1="{CENTER_Y + bot_div_y:.1f}" x2="{lx:.1f}" y2="{CENTER_Y + lr:.1f}" '
        f'stroke="{core["divider"]}" stroke-width="1.2" />'
    )
    lines.append(
        f'  <line x1="{lx - bot_chord:.1f}" y1="{CENTER_Y + bot_div_y:.1f}" x2="{lx + bot_chord:.1f}" y2="{CENTER_Y + bot_div_y:.1f}" '
        f'stroke="{core["divider"]}" stroke-width="1.2" />'
    )

    core_items = [
        (lx - 42.0, CENTER_Y - 84.0, ["Tokens &", "Context"]),
        (lx + 42.0, CENTER_Y - 84.0, ["Structured", "Outputs"]),
        (lx - 52.0, CENTER_Y - 42.0, ["Embeddings"]),
        (lx + 52.0, CENTER_Y - 42.0, ["Streaming"]),
        (lx - 40.0, CENTER_Y + 86.0, ["Prompting"]),
        (lx + 40.0, CENTER_Y + 86.0, ["Tool", "Calling"]),
    ]
    for ix, iy, lbl_lines in core_items:
        lines.append(
            _render_multiline_text(
                ix,
                iy,
                lbl_lines,
                font_size=13.0,
                font_weight="600",
                fill="#111827",
                line_height=15.2,
                extra_attrs='data-role="sector-label" data-layer="llm_core"',
            )
        )

    # 4. Horizontal layer title pills + quotes + connecting arrows across CENTER_Y
    pill_y = CENTER_Y - 17.0
    pill_boxes: list[tuple[float, float]] = []
    for layer in LAYERS:
        px = layer.get("pill_cx", layer["cx"])
        pw = layer["pill_w"]
        ph = layer["pill_h"]
        rx = px - pw / 2.0
        pill_boxes.append((rx, rx + pw))
        lines.append(
            f'  <rect x="{rx:.1f}" y="{pill_y:.1f}" width="{pw:.1f}" height="{ph:.1f}" '
            f'rx="8" fill="{layer["pill_bg"]}" data-role="layer-pill" data-layer="{layer["id"]}" />'
        )
        lines.append(
            f'  <text x="{px:.1f}" y="{pill_y + ph / 2.0:.1f}" text-anchor="middle" dominant-baseline="central" '
            f'class="font-sans" font-size="15.0" font-weight="700" fill="#FFFFFF" '
            f'data-role="layer-title" data-layer="{layer["id"]}">{html.escape(layer["name"])}</text>'
        )
        quote_lines = layer["quote"]
        q_line_h = 14.5
        q_first_y = pill_y + ph + 14.0 + 0.5 * (len(quote_lines) - 1) * q_line_h
        lines.append(
            _render_multiline_text(
                px,
                q_first_y,
                quote_lines,
                font_size=11.8,
                font_weight="600",
                fill="#1F2937",
                line_height=q_line_h,
                extra_attrs=f'data-role="layer-quote" data-layer="{layer["id"]}"',
            )
        )

    # Connecting progression arrows between consecutive pills
    arrow_y = CENTER_Y
    for i in range(len(pill_boxes) - 1):
        x_start = pill_boxes[i][1] + 5.0
        x_end = pill_boxes[i + 1][0] - 5.0
        lines.append(
            f'  <line x1="{x_start:.1f}" y1="{arrow_y:.1f}" x2="{x_end - 6.0:.1f}" y2="{arrow_y:.1f}" '
            f'stroke="#475569" stroke-width="2" stroke-linecap="round" />'
        )
        lines.append(
            f'  <polygon points="{x_end:.1f},{arrow_y:.1f} {x_end - 7.0:.1f},{arrow_y - 4.0:.1f} '
            f'{x_end - 7.0:.1f},{arrow_y + 4.0:.1f}" fill="#475569" />'
        )

    # Subtle bottom attribution strip inside card
    lines.append(
        f'  <text x="{CANVAS_WIDTH / 2:.1f}" y="{CANVAS_HEIGHT - 18}" text-anchor="middle" '
        f'class="font-sans" font-size="11.5" font-weight="600" fill="#475569">'
        f'Nubenetes V2 · Enterprise AI, Kubernetes &amp; MCP Agentic Architecture Stack</text>'
    )

    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def build_ai_big_picture_section(*, heading_level: str = "##", include_anchor_note: bool = False) -> str:
    """Return the Markdown/HTML section embedding the AI Big Picture SVG and 5-layer breakdown."""
    sub_heading = "#" * min(len(heading_level) + 1, 6)
    devops_ref = (
        "[The DevOps Big Picture](#the-devops-big-picture-from-ls-to-kubectl)"
        if include_anchor_note
        else "[The DevOps Big Picture](devops.md)"
    )
    anchor_hint = ""
    if include_anchor_note:
        anchor_hint = (
            "\n    Explore every layer across the Nubenetes V2 hubs linked below — "
            "or jump directly to the [AI Engineering Hub](ai-engineering.md), "
            "[Enterprise AI Platforms](enterprise-ai-platforms.md), and "
            "[AI Agents and MCP](ai-agents-mcp.md)."
        )
    return (
        f"{heading_level} The AI Engineering Big Picture: From Prompts to MCP Agents\n\n"
        '!!! info "Enterprise AI, Kubernetes and Agentic Production Stack"\n'
        "    Every AI Engineering journey starts with a single `prompt` — and before you know it, you are orchestrating stateful `MCP` and `A2A` agent fleets with hybrid RAG, Kubernetes GPU KV-caches, and evaluation gates in production. "
        f"Where {devops_ref} builds the Cloud-Native runtime from `Linux` to `Kubernetes` and `Day 2 Operations`, this stack shows how **AI Engineering converges onto that exact same Kubernetes platform and SRE foundation at Rings 4 and 5**."
        f"{anchor_hint}\n\n"
        '<div class="devops-stack-showcase" markdown="1">\n'
        '  <div class="devops-stack-visual" markdown="1">\n\n'
        "[![From Prompts to MCP Agents: The AI Engineering Big Picture — click to view full-page diagram]"
        "(images/ai-big-picture.svg){: .devops-stack-image }]"
        '(images/ai-big-picture.svg){: .devops-stack-link target="_blank" rel="noopener noreferrer" title="Click to open full-page diagram" }\n\n'
        "  </div>\n"
        '  <div class="devops-stack-toolbar" markdown="1">\n\n'
        '<span class="devops-stack-badge">Enterprise AI · Kubernetes · MCP Agents · 5 Production Layers</span>\n\n'
        "[🔍 Open Full-Page Diagram ↗](images/ai-big-picture.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
        "  </div>\n"
        '  <div class="devops-stack-guide" markdown="1">\n\n'
        f"{sub_heading} Layer-by-Layer AI Production Breakdown\n\n"
        "- 🧠 **LLM Core** ([Core AI and Models](ai-eng-core-stack.md) · [Artificial Intelligence](ai.md) · [LLMs and Assistants](chatgpt.md)): Frontier and open-weight foundation models, tokenization and context windows, system prompting, `Pydantic` / JSON structured outputs, embeddings, SSE streaming, prompt caching, and native tool calling — *“It worked in the playground.”*\n"
        "- 📚 **RAG & Memory** ([RAG, OKF and GraphRAG](ai-rag-okf.md) · [App Frameworks and Vector DBs](ai-eng-app-frameworks.md)): Document chunking and ingestion, hybrid search (`BM25` + dense vectors), vector databases (`Qdrant`, `Weaviate`, `pgvector`), cross-encoder reranking, `GraphRAG` / `LightRAG` / vectorless `PageIndex`, and persistent agent memory (`Mem0`, `Graphiti`, `Letta`) — *“Why did RAG retrieve the 2021 policy?”*\n"
        "- 🤖 **AI & MCP Agents** ([AI Agents and MCP](ai-agents-mcp.md) · [AI Engineering Hub](ai-engineering.md)): **Model Context Protocol (`MCP`)** servers and clients (deployed as containerized microservices), typed tool schemas, stateful agent graphs (`LangGraph`, `PydanticAI`, `Google ADK`, `Strands`, `Microsoft Agent Framework`), cross-agent `A2A` interoperability, isolated MicroVM/Pod code sandboxes, human-in-the-loop approvals, and durable execution — *“The agent called the tool 47 times.”*\n"
        f"- ☸️ **AI & K8s Platform** ([Enterprise AI Platforms](enterprise-ai-platforms.md) · [Kubernetes](kubernetes.md) · [OpenShift 5 and RHOAI](ocp5.md) · [Cloud, Docker and K8s AI](ai-eng-infra-cloud.md) · [MLOps and GPU Scheduling](mlops.md) · [Neoclouds Stack](neoclouds-architecture-stack.md)): **The DevOps ↔ AI Convergence Layer** — uniting **Kubernetes AI Platforms** (`Red Hat OpenShift AI`, `KAITO`, `Kubeflow`, `KubeRay`), **Gateway API Inference Extension** and multi-model AI routing (`LiteLLM`, Envoy AI Gateway), disaggregated GPU serving (`vLLM`, `llm-d`, `SGLang`, `KServe`), Kubernetes GPU scheduling (`DRA`, `Kueue`), and zero-trust agent IAM / RBAC with managed **Cloud AI Foundries** (`Azure AI Foundry`, `Bedrock AgentCore`, `Vertex AI`) — *“I shipped one copilot. Now I’m tuning KV cache on K8s.”*\n"
        f"- 🛡️ **LLMOps & Evals** ([Production Evals and Observability](ai-eng-prod-evals.md) · [Monitoring and OpenTelemetry](monitoring.md) · [FinOps](finops.md) · [EU Sovereign Cloud](eu-sovereign-cloud.md)): Extends {devops_ref} **Day 2 Operations** to non-deterministic AI — automated eval harnesses and GitOps/CI regression gates (`Promptfoo`, `DeepEval`, `Ragas`), `OpenTelemetry` GenAI distributed tracing (`Arize Phoenix`, `LangSmith`), PII and prompt-injection guardrails, red teaming, model drift and fallbacks, semantic caching, `EU AI Act` auditability, and token / GPU FinOps — *“Who burned €40k in tokens overnight?”*\n\n"
        "  </div>\n"
        "</div>\n\n"
    )


def generate_ai_big_picture_svg(svg_out: Path | str = DEFAULT_SVG_OUT) -> Path:
    """Write docs/images/ai-big-picture.svg idempotently."""
    svg_content = render_ai_big_picture_svg()
    out_path = Path(svg_out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.exists() and out_path.read_text(encoding="utf-8") == svg_content:
        return out_path
    out_path.write_text(svg_content, encoding="utf-8")
    return out_path


if __name__ == "__main__":
    written = generate_ai_big_picture_svg()
    print(f"[OK] Generated {written}")
