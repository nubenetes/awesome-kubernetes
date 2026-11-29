"""Deterministic SVG diagram and Markdown blueprint generator for 'The AI Engineering Big Picture'."""

from __future__ import annotations

import html
import math
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SVG_OUT = REPO_ROOT / "docs" / "images" / "ai-big-picture.svg"

CANVAS_WIDTH = 1164
CANVAS_HEIGHT = 1428
CENTER_Y = 656.0
CARD_BG = "#F6F8FC"

# Left-shifted nested circles (innermost to outermost definition, drawn outermost first).
# Mirrors the concentric geometry of 'The DevOps Big Picture' while introducing a distinct
# WCAG-AA-verified cool AI spectrum from LLM Core -> RAG & Memory -> AI & MCP Agents -> AI Platform Layer -> LLMOps & Evals.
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
            {"lines": ["Chunking &", "Doc Parsing"], "angle_start": -118.0, "angle_end": -84.0},
            {"lines": ["Hybrid Search", "(BM25 + Dense)"], "angle_start": -84.0, "angle_end": -50.0},
            {"lines": ["Vector DBs", "Qdrant · pgvec"], "angle_start": -50.0, "angle_end": -18.0},
            {"lines": ["Rerankers &", "CAG Cache"], "angle_start": 22.0, "angle_end": 54.0},
            {"lines": ["GraphRAG &", "PageIndex"], "angle_start": 54.0, "angle_end": 86.0},
            {"lines": ["Agent Memory", "Mem0 · Letta"], "angle_start": 86.0, "angle_end": 118.0},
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
            {"lines": ["MCP Servers", "& Gateways"], "angle_start": -120.0, "angle_end": -94.0},
            {"lines": ["Agent SDKs", "LangGraph · ADK"], "angle_start": -94.0, "angle_end": -68.0},
            {"lines": ["Typed Tool", "Schemas"], "angle_start": -68.0, "angle_end": -42.0},
            {"lines": ["A2A Multi-", "Agent Mesh"], "angle_start": -42.0, "angle_end": -16.0},
            {"lines": ["Code & VM", "Sandboxes"], "angle_start": 20.0, "angle_end": 50.0},
            {"lines": ["Human-in-", "the-Loop"], "angle_start": 50.0, "angle_end": 84.0},
            {"lines": ["Durable State", "& Queues"], "angle_start": 84.0, "angle_end": 118.0},
        ],
    },
    {
        "id": "enterprise_ai",
        "name": "AI Platform Layer",
        "quote": ["\u201cServerless API, Hybrid,", "or Full K8s? Pick", "per workload.\u201d"],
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
            {"lines": ["Serverless & Edge", "CF · Modal · Vercel"], "angle_start": -120.0, "angle_end": -93.0},
            {"lines": ["Managed Cloud AI", "Foundry · Bedrock"], "angle_start": -93.0, "angle_end": -67.0},
            {"lines": ["Lakehouse AI", "Mosaic · Cortex"], "angle_start": -67.0, "angle_end": -41.0},
            {"lines": ["Hybrid Cloud+K8s", "AKS · EKS · GKE"], "angle_start": -41.0, "angle_end": -15.0},
            {"lines": ["AI Gateways", "LiteLLM · Envoy"], "angle_start": 19.0, "angle_end": 45.0},
            {"lines": ["Agent IAM", "Entra · IAM · OPA"], "angle_start": 45.0, "angle_end": 71.0},
            {"lines": ["Sovereign K8s AI", "RHOAI · Kubeflow"], "angle_start": 71.0, "angle_end": 97.0},
            {"lines": ["K8s GPU Serving", "vLLM · llm-d · DRA"], "angle_start": 97.0, "angle_end": 122.0},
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
            {"lines": ["Eval Harnesses", "Promptfoo · Ragas"], "angle_start": -120.0, "angle_end": -92.0},
            {"lines": ["OTel GenAI", "Phoenix · LangSmith"], "angle_start": -92.0, "angle_end": -65.0},
            {"lines": ["Guardrails &", "PII Shields"], "angle_start": -65.0, "angle_end": -38.0},
            {"lines": ["Red Teaming", "& Safety"], "angle_start": -38.0, "angle_end": -12.0},
            {"lines": ["Model Drift", "& Fallbacks"], "angle_start": 18.0, "angle_end": 44.0},
            {"lines": ["Semantic", "Caching"], "angle_start": 44.0, "angle_end": 70.0},
            {"lines": ["EU AI Act", "& Audit Logs"], "angle_start": 70.0, "angle_end": 96.0},
            {"lines": ["Token & GPU", "FinOps"], "angle_start": 96.0, "angle_end": 122.0},
        ],
    },
]

# Explicit 4-card execution continuum drawn at the bottom of the SVG so Pure Serverless,
# Managed Cloud Serverless, Hybrid (Managed Control Plane + K8s Compute), and 100% K8s
# solutions are all clearly separated and immediately identifiable inside the diagram.
TOPOLOGY_CARDS: list[dict[str, Any]] = [
    {
        "id": "serverless_edge",
        "title": "1. Pure Serverless & Edge",
        "badge": "ZERO K8S · API / ISOLATES / GPU",
        "fill": "#ECFEFF",
        "stroke": "#38BDF8",
        "header_bg": "#0E6470",
        "badge_fg": "#134E4A",
        "items": [
            "Cloudflare Agents & Workers AI",
            "Modal · Baseten · RunPod · Beam",
            "Together · Fireworks · Groq APIs",
            "Vercel AI · Supabase · Firebase",
        ],
    },
    {
        "id": "managed_serverless",
        "title": "2. Managed Cloud (Serverless)",
        "badge": "ZERO K8S · TURNKEY CONTROL PLANE",
        "fill": "#EEF2FF",
        "stroke": "#818CF8",
        "header_bg": "#3730A3",
        "badge_fg": "#312E81",
        "items": [
            "Azure AI Foundry & Agent Svc",
            "AWS Bedrock & AgentCore Runtime",
            "Vertex AI Agent Engine · watsonx",
            "Databricks Mosaic · Cortex AI",
        ],
    },
    {
        "id": "hybrid_cloud_k8s",
        "title": "3. Hybrid Managed + K8s",
        "badge": "MANAGED GOV + K8S COMPUTE TARGET",
        "fill": "#F0FDF4",
        "stroke": "#4ADE80",
        "header_bg": "#116142",
        "badge_fg": "#14532D",
        "items": [
            "Foundry + AKS / Arc / KAITO",
            "Bedrock / Strands + HyperPod EKS",
            "Vertex AI + GKE Inference Gtw",
            "watsonx + OCP · Snowflake SPCS",
        ],
    },
    {
        "id": "sovereign_k8s",
        "title": "4. Full Self-Hosted K8s",
        "badge": "100% K8S · DEVOPS RING 4 BRIDGE",
        "fill": "#EFF6FF",
        "stroke": "#60A5FA",
        "header_bg": "#1B4F8C",
        "badge_fg": "#1E3A8A",
        "items": [
            "OpenShift AI (RHOAI) · Kubeflow",
            "vLLM · llm-d · SGLang · KServe",
            "Gateway API · DRA · Kueue · NIM",
            "Cohere North K8s · Neoclouds",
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
        '  <desc id="ai-bp-desc">Five concentric layers of the Enterprise AI, RAG, and Agentic Stack '
        '(LLM Core, RAG and Memory, AI and MCP Agents, AI Platform Layer, and LLMOps and Evals) '
        'plus the 4-mode Ring 4 Execution Continuum: Pure Serverless and Edge, Managed Cloud Serverless, '
        'Hybrid Managed Control Plane plus Kubernetes Compute, and Full Self-Hosted Sovereign Kubernetes.</desc>',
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
        f'font-weight="500" fill="#334155">'
        f'Serverless, Managed Cloud, Hybrid Cloud+K8s &amp; Sovereign AI Stack: every layer builds on the one before it</text>',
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

        sec_font = 14.0 if outer["id"] in ("enterprise_ai", "llmops_evals") else 14.5
        sec_lh = 17.0 if outer["id"] in ("enterprise_ai", "llmops_evals") else 17.5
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
                    font_size=sec_font,
                    font_weight="600",
                    fill="#111827",
                    line_height=sec_lh,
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
        (lx - 42.0, CENTER_Y - 84.0, ["Frontier &", "Open LLMs"]),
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
            f'class="font-sans" font-size="14.6" font-weight="700" fill="#FFFFFF" '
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
                font_size=11.6,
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

    # 5. Ring 4 Execution Continuum Strip (Zero-K8s Serverless -> Managed Cloud -> Hybrid Cloud+K8s -> Full K8s)
    lines.append(
        f'  <line x1="28.0" y1="1182.0" x2="{CANVAS_WIDTH - 28.0:.1f}" y2="1182.0" '
        f'stroke="#CBD5E1" stroke-width="1.5" stroke-dasharray="5,4" />'
    )
    lines.append(
        f'  <text x="{CANVAS_WIDTH / 2:.1f}" y="1203.0" text-anchor="middle" class="font-sans" '
        f'font-size="14.5" font-weight="800" fill="#0F172A">'
        f'Ring 4 AI Platform Continuum — Zero-K8s Serverless &amp; Cloud vs Hybrid Managed+K8s vs Full Sovereign K8s</text>'
    )

    card_w = 265.0
    card_h = 166.0
    card_gap = 16.0
    card_start_x = 28.0
    card_y = 1220.0
    for idx, card in enumerate(TOPOLOGY_CARDS):
        cx_card = card_start_x + idx * (card_w + card_gap)
        cid = card["id"]
        lines.append(
            f'  <rect x="{cx_card:.1f}" y="{card_y:.1f}" width="{card_w:.1f}" height="{card_h:.1f}" '
            f'rx="12" fill="{card["fill"]}" stroke="{card["stroke"]}" stroke-width="1.8" '
            f'data-role="topology-card" data-card="{cid}" />'
        )
        lines.append(
            f'  <rect x="{cx_card + 10.0:.1f}" y="{card_y + 10.0:.1f}" width="{card_w - 20.0:.1f}" height="28.0" '
            f'rx="7" fill="{card["header_bg"]}" data-role="topology-header" data-card="{cid}" />'
        )
        lines.append(
            f'  <text x="{cx_card + card_w / 2.0:.1f}" y="{card_y + 24.0:.1f}" text-anchor="middle" '
            f'dominant-baseline="central" class="font-sans" font-size="13.0" font-weight="700" fill="#FFFFFF" '
            f'data-role="topology-title" data-card="{cid}">{html.escape(card["title"])}</text>'
        )
        lines.append(
            f'  <text x="{cx_card + card_w / 2.0:.1f}" y="{card_y + 52.0:.1f}" text-anchor="middle" '
            f'dominant-baseline="central" class="font-mono" font-size="9.5" font-weight="700" '
            f'fill="{card["badge_fg"]}" data-role="topology-badge" data-card="{cid}">'
            f'{html.escape(card["badge"])}</text>'
        )
        for j, item_txt in enumerate(card["items"]):
            iy = card_y + 76.0 + j * 23.0
            lines.append(
                f'  <text x="{cx_card + 14.0:.1f}" y="{iy:.1f}" dominant-baseline="central" '
                f'class="font-sans" font-size="12.1" font-weight="600" fill="#111827" '
                f'data-role="topology-item" data-card="{cid}">\u2022 {html.escape(item_txt)}</text>'
            )

    # Subtle bottom attribution strip inside card
    lines.append(
        f'  <text x="{CANVAS_WIDTH / 2:.1f}" y="{CANVAS_HEIGHT - 16}" text-anchor="middle" '
        f'class="font-sans" font-size="11.5" font-weight="600" fill="#475569">'
        f'Nubenetes V2 · Serverless, Managed Cloud, Hybrid Cloud+K8s &amp; Sovereign Agentic AI Stack</text>'
    )

    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def build_ai_big_picture_section(*, heading_level: str = "##", include_anchor_note: bool = False) -> str:
    """Return the Markdown/HTML section embedding the AI Big Picture SVG and nested 5-layer breakdown."""
    sub_heading = "#" * min(len(heading_level) + 1, 6)
    devops_ref = (
        "[The DevOps Big Picture](#the-devops-big-picture-from-ls-to-kubectl)"
        if include_anchor_note
        else "[The DevOps Big Picture](devops.md)"
    )
    anchor_hint = ""
    if include_anchor_note:
        anchor_hint = (
            "\n    Explore every layer, execution mode, and concrete platform below — "
            "or jump directly to the [AI Engineering Hub](ai-engineering.md), "
            "[Enterprise AI Platforms](enterprise-ai-platforms.md), and "
            "[AI Agents and MCP](ai-agents-mcp.md)."
        )
    return (
        f"{heading_level} The AI Engineering Big Picture: From Prompts to MCP Agents\n\n"
        '!!! info "Serverless, Managed Cloud, Hybrid Cloud-plus-K8s and Sovereign AI Stack"\n'
        "    Every AI Engineering journey starts with a single `prompt` — and before you know it, you are operating stateful `MCP` and `A2A` agent fleets with hybrid RAG, zero-trust guardrails, and evaluation gates. "
        "Crucially, **Ring 4 (`AI Platform Layer`) is a 4-mode continuum, not an all-or-nothing Kubernetes choice**: teams can run **100% Serverless/Edge** or **Managed Cloud AI with zero Kubernetes**, attach **optional Kubernetes compute targets** to managed platforms (`Foundry + AKS`, `Bedrock/SageMaker + EKS`, `Vertex AI + GKE`, `watsonx + OpenShift`, `Snowflake SPCS`), or run **100% self-hosted sovereign Kubernetes** converging directly onto "
        f"{devops_ref} (`Platform Layer` and `Day 2 Operations`)."
        f"{anchor_hint}\n\n"
        '<div class="devops-stack-showcase" markdown="1">\n'
        '  <div class="devops-stack-visual" markdown="1">\n\n'
        "[![From Prompts to MCP Agents: The AI Engineering Big Picture — click to view full-page diagram]"
        "(images/ai-big-picture.svg){: .devops-stack-image .devops-stack-image--ai }]"
        '(images/ai-big-picture.svg){: .devops-stack-link target="_blank" rel="noopener noreferrer" title="Click to open full-page diagram" }\n\n'
        "  </div>\n"
        '  <div class="devops-stack-toolbar" markdown="1">\n\n'
        '<span class="devops-stack-badge">Serverless · Managed Cloud · Hybrid Cloud+K8s · Sovereign K8s · 5 Layers</span>\n\n'
        "[🔍 Open Full-Page Diagram ↗](images/ai-big-picture.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
        "  </div>\n"
        '  <div class="devops-stack-guide" markdown="1">\n\n'
        '<details class="devops-stack-details" markdown="1">\n'
        '<summary class="devops-stack-summary">📋 Layer-by-Layer AI Production Breakdown (Click to expand all 5 layers)</summary>\n\n'
        "- 🧠 **Ring 1 — LLM Core** ([Core AI and Models](ai-eng-core-stack.md) · [Artificial Intelligence](ai.md) · [LLMs and Assistants](chatgpt.md)) — *“It worked in the playground.”*\n"
        "    - **Frontier API Models**: `OpenAI` (`GPT` / `o-series`), `Anthropic` (`Claude`), `Google DeepMind` (`Gemini`), `Mistral AI`, and `xAI` (`Grok`).\n"
        "    - **Open-Weight & Local Models**: `Meta Llama`, `DeepSeek`, `Qwen`, `Google Gemma`, `Mistral / Mixtral`, `IBM Granite`, `Microsoft Phi`, and local runtimes (`Ollama`, `llama.cpp`).\n"
        "    - **Structured Contracts & Streaming**: Tokenization and long-context management, system prompt design, `Pydantic` / JSON Schema constrained decoding, embeddings, `SSE` / WebSocket token streaming, prompt/KV caching, and native function/tool calling.\n"
        "- 📚 **Ring 2 — RAG & Memory** ([RAG, OKF and GraphRAG](ai-rag-okf.md) · [App Frameworks and Vector DBs](ai-eng-app-frameworks.md)) — *“Why did RAG retrieve the 2021 policy?”*\n"
        "    - **Ingestion & Hybrid Search**: Layout-aware PDF/document parsing (`Docling`, `Unstructured`, `LlamaParse`), semantic chunking, `BM25` lexical + dense vector hybrid retrieval, and cross-encoder rerankers (`Cohere Rerank`, `BGE`).\n"
        "    - **Vector & Hybrid Databases**: `Qdrant`, `Weaviate`, `Milvus`, `Pinecone`, `Chroma`, `PostgreSQL pgvector` (`Supabase`, `Neon`, `CloudSQL`, `RDS`), `Elasticsearch / OpenSearch`, and `Redis` ([Databases](databases.md)).\n"
        "    - **Advanced Grounding & Stateful Memory**: `GraphRAG` and `LightRAG` (`Neo4j`), vectorless hierarchical `PageIndex`, Cache-Augmented Generation (`CAG`), `Open Knowledge Format (OKF)`, and persistent agent memory (`Mem0`, `Graphiti`, `Letta`).\n"
        "- 🤖 **Ring 3 — AI & MCP Agents** ([AI Agents and MCP](ai-agents-mcp.md) · [AI Engineering Hub](ai-engineering.md)) — *“The agent called the tool 47 times.”*\n"
        "    - **Model Context Protocol (`MCP`) & `A2A`**: `MCP` tool/resource servers, remote Streamable-HTTP `MCP` gateways, typed OpenAPI/JSON tool schemas, and cross-vendor `Agent2Agent (A2A)` discovery and delegation.\n"
        "    - **Agent Orchestration SDKs**: `LangGraph` / `LangChain`, `PydanticAI`, `Google Agent Development Kit (ADK)`, `AWS Strands Agents`, `Microsoft Agent Framework` (`AutoGen` + `Semantic Kernel`), `LlamaIndex Workflows`, `CrewAI`, and `OpenAI Agents SDK`.\n"
        "    - **Sandboxes, HITL & Durable Execution**: Isolated code/browser sandboxes (`E2B`, `Modal Sandboxes`, `Cloudflare Sandboxes`, `Firecracker` MicroVMs, K8s `Agent Sandboxes`), human-in-the-loop approval gates, and durable workflow engines (`Temporal`, `Inngest`, `Restate`, `Dapr`).\n"
        "- 🏛️ **Ring 4 — AI Platform Layer: The 4-Mode Execution Continuum** ([Enterprise AI Platforms](enterprise-ai-platforms.md) · [Cloud, Docker and K8s AI](ai-eng-infra-cloud.md)) — *“Serverless API, Hybrid, or Full K8s? Pick per workload.”*\n"
        "    - **Mode 1 — Pure Serverless, Edge & Inference API Clouds *(Zero Kubernetes)***: Instant pay-per-token or scale-to-zero execution with zero cluster ops — **`Cloudflare Agents Platform`** (`Workers AI` + `Durable Objects`), **`Vercel AI`** (`AI SDK` + `Fluid Compute`), **`Modal`**, **`Baseten`**, **`Together AI`**, **`Fireworks AI`**, **`Groq`**, **`Replicate`**, **`DeepInfra`**, **`RunPod Serverless`**, **`Supabase` / `Neon`**, and **`Firebase Genkit / AI Logic`** ([Serverless](serverless.md) · [Neoclouds](neoclouds.md)).\n"
        "    - **Mode 2 — Managed Cloud & Lakehouse AI in Serverless Mode *(Zero Kubernetes — Default for 80% of Enterprise Apps)***: Fully managed model catalogs, RAG indexing, agent state/memory, and guardrails with zero cluster management — **`Microsoft Azure AI Foundry`** (`Foundry Agent Service` + `Foundry IQ`), **`Amazon Bedrock`** (`Bedrock AgentCore` + `Knowledge Bases`), **`Google Cloud Vertex AI`** (`Vertex AI Agent Engine` + `Gemini Enterprise`), **`IBM watsonx` SaaS**, **`OCI Generative AI`**, **`Databricks Mosaic AI`**, **`Snowflake Cortex AI`**, **`BigQuery / AlloyDB AI`**, and **`Palantir AIP`**.\n"
        "    - **Mode 3 — Hybrid Managed Control Plane + Optional Kubernetes Compute *(Best of Both Worlds)***: Keep centralized governance, evals, guardrails, and model routing in the managed cloud platform while attaching **Kubernetes clusters** for private VPC data, open-weight GPU economics, or co-located internal microservices:\n"
        "        - **Microsoft Azure (`Foundry` + `AKS` / `Azure Arc` / `KAITO`)**: Attach **`AKS`** or **`Azure Arc-enabled Kubernetes`** (on-prem / edge / multi-cloud) as Foundry/Azure ML compute targets, serve open weights via **`KAITO`** (CNCF Sandbox), or run `Microsoft Agent Framework` / `kagent` pods in AKS calling Foundry endpoints.\n"
        "        - **AWS (`Bedrock` / `SageMaker` + `Amazon EKS`)**: Run **`SageMaker HyperPod on EKS`** (AWS-managed resilient GPU nodes inside your EKS control plane), deploy **`Strands Agents`** portably across `Bedrock AgentCore` or `EKS`, and expose private EKS services to Bedrock agents via **`AgentCore MCP Gateway`** and **`ACK`**.\n"
        "        - **Google Cloud (`Vertex AI` + `GKE`)**: Deploy **`Google ADK`** agents to `Vertex AI Agent Engine`, `Cloud Run`, or **`GKE`** (`Autopilot` / `Standard` + Workload Identity), and pair self-hosted `vLLM` / `llm-d` on **`GKE Inference Gateway`** (KV-cache-aware routing) with Vertex **`Model Armor`** guardrails.\n"
        "        - **IBM, Snowflake, Databricks & Cohere Hybrid Options**: **`IBM watsonx`** runs natively on **Red Hat OpenShift** (`IBM Software Hub`) on-prem or cloud; **`Snowflake Snowpark Container Services (SPCS)`** runs managed Kubernetes-backed GPU containers (`vLLM` / `Ray`) next to `Cortex AI`; **`Cohere North`** and **`Baseten Self-Hosted`** deploy directly into private customer Kubernetes VPCs.\n"
        f"    - **Mode 4 — Full Self-Hosted & Sovereign Kubernetes AI *(100% K8s — Bridges Directly to {devops_ref} Ring 4)***: Zero cloud-control-plane dependency for air-gapped, defense, financial, EU sovereign, or 24/7 high-saturation GPU fleets — **`Red Hat OpenShift AI (RHOAI)`** ([OpenShift 5](ocp5.md)), **`Kubeflow`**, **`KubeRay`**, **[Kubernetes](kubernetes.md) Gateway API Inference Extension**, disaggregated serving (`vLLM`, `llm-d`, `SGLang`, `KServe`, `NVIDIA NIM / Dynamo`), and K8s GPU scheduling (`DRA`, `Kueue`, `Volcano`, `GPU Operator`, `KAI Scheduler`) ([MLOps](mlops.md) · [Neoclouds Stack](neoclouds-architecture-stack.md)).\n"
        "    - **Cross-Cutting AI Gateways & Zero-Trust Agent IAM *(Spans Modes 1–4)***: Multi-provider routing, semantic fallbacks, and budget enforcement (`LiteLLM`, `Portkey`, `Kong AI Gateway`, `Envoy AI Gateway`, `Cloudflare AI Gateway`) + agent identities and document-level RAG RBAC (`Microsoft Entra Agent ID`, `AWS IAM Identity Center`, `GCP IAM`, `OPA` / `Kyverno`).\n"
        f"- 🛡️ **Ring 5 — LLMOps & Evals** ([Production Evals and Observability](ai-eng-prod-evals.md) · [Monitoring and OpenTelemetry](monitoring.md) · [FinOps](finops.md) · [EU Sovereign Cloud](eu-sovereign-cloud.md)) — *“Who burned €40k in tokens overnight?”*\n"
        "    - **Automated Evals & CI Regression Gates**: Dataset-driven LLM-as-a-judge, RAG triad, and tool-trajectory testing in CI/CD via `Promptfoo`, `DeepEval`, `Ragas`, `Braintrust`, and `Inspect AI`.\n"
        "    - **GenAI Observability & Distributed Tracing**: `OpenTelemetry` GenAI semantic conventions, trace/span inspection, and prompt versioning with `Arize Phoenix`, `LangSmith`, `Langfuse`, `Helicone`, and `Datadog LLM Observability`.\n"
        f"    - **Guardrails, Compliance & Token FinOps *(Extends {devops_ref} Day 2 Operations)***: Real-time PII redaction and prompt-injection shields (`NeMo Guardrails`, `Llama Guard`, `Guardrails AI`, `Lakera`), red teaming (`Garak`, `PyRIT`), semantic caching, provider failover, `EU AI Act` audit trails, and per-tenant token / GPU FinOps (`OpenCost`, `LiteLLM` budgets).\n\n"
        '??? tip "Decision Guide: Why and When to Combine Managed AI Platforms with Kubernetes (Mode 2 vs Mode 3 Hybrid vs Mode 4)"\n'
        "    Almost every major managed AI platform (`Azure AI Foundry`, `AWS Bedrock + SageMaker`, `Google Vertex AI`, `IBM watsonx`, `Snowflake Cortex`, `Cohere North`) deliberately offers **both** a Zero-K8s Serverless runtime **and** a Kubernetes execution target:\n\n"
        "    - **Stay in Mode 1 / Mode 2 (Zero Kubernetes)** when shipping fast with frontier APIs, variable/spiky traffic, standard RAG, and lean application teams — managing GPU drivers and K8s operators adds undifferentiated overhead.\n"
        "    - **Step into Mode 3 (Hybrid Managed Platform + Kubernetes Compute)** when you want turnkey cloud governance, evals, and model catalogs **plus** one or more of these five production requirements:\n"
        "        1. **Data Sovereignty, Private VPCs & Edge/On-Premises (`Foundry + Azure Arc`, `watsonx + OpenShift`, `Cohere North`)**: Sensitive prompts, weights, or regulated healthcare/financial/EU datasets cannot traverse multi-tenant public endpoints.\n"
        "        2. **40–70% Lower Unit Cost at Sustained 24/7 Token Volume (`AKS + KAITO`, `GKE Inference Gateway + llm-d`, `EKS + vLLM`)**: Keep spiky frontier reasoning on pay-per-token APIs while offloading high-volume steady open-weight inference (`Llama`, `Qwen`, `DeepSeek`, `Mistral`) onto dedicated GPU node pools.\n"
        "        3. **Low-Latency Co-Location with Internal Microservices & `MCP` Tool Servers**: Run agents (`ADK`, `Strands`, `Microsoft Agent Framework`) and internal `MCP` servers inside the exact same `AKS` / `EKS` / `GKE` / `OpenShift` cluster as private gRPC services, Kafka streams, and databases without public egress.\n"
        "        4. **Custom Hardware, Fine-Tuning & Distributed GPU Fault Recovery (`SageMaker HyperPod on EKS`, `DRA`, `Kueue`)**: Multi-node training/RLHF, MIG/time-sliced GPUs, custom CUDA kernels, or KV-cache-aware prefix routing.\n"
        "        5. **Long-Running Stateful Sandboxes & Custom Runtimes**: Agentic coding, browser automation, or container workloads exceeding serverless memory, network, or session-timeout limits.\n"
        "    - **Choose Mode 4 (100% Self-Hosted Sovereign K8s)** for disconnected/air-gapped defense and sovereign clouds (`OpenShift AI`, Euro/Neocloud bare-metal K8s) requiring zero public cloud control-plane dependency.\n\n"
        "</details>\n\n"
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
