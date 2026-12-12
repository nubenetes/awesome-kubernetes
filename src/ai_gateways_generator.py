"""Deterministic SVG diagram and Markdown blueprint generator for AI Gateways comparison."""

from __future__ import annotations

import html
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SVG_OUT = REPO_ROOT / "docs" / "images" / "nubenetes_ai_gateways_comparison.svg"

CANVAS_WIDTH = 1320
CANVAS_HEIGHT = 1360

LANES: list[dict[str, Any]] = [
    {
        "id": "llm-gateway",
        "title": "LLM Gateway",
        "lane_bg": "#EFF8FF",
        "lane_border": "#7DD3FC",
        "accent": "#0369A1",
        "accent_soft": "#E0F2FE",
        "callout_1": ["Apps & agents call", "one unified API"],
        "callout_2": ["Checks virtual key,", "budget & rate limit"],
        "clients": [
            {"label": "AI Agent", "badge": "AI", "badge_bg": "#6D28D9"},
            {"label": "Chat App", "badge": "UI", "badge_bg": "#0369A1"},
            {"label": "RAG Service", "badge": "RG", "badge_bg": "#0F766E"},
        ],
        "tools": [
            {"name": "Portkey", "badge": "PK", "badge_bg": "#4338CA"},
            {"name": "Kong AI Gateway", "badge": "KG", "badge_bg": "#047857"},
            {"name": "OpenRouter", "badge": "OR", "badge_bg": "#0F172A"},
        ],
        "targets": [
            {"label": "OpenAI", "badge": "OA", "badge_bg": "#0F172A"},
            {"label": "Anthropic", "badge": "AN", "badge_bg": "#9A3412"},
            {"label": "Usage & Cost", "badge": "$$", "badge_bg": "#0369A1"},
        ],
        "callouts_right": [
            {"num": "3", "lines": ["Routes request to", "the right model"]},
            {"num": "4", "lines": ["Falls back to another", "provider on failure"]},
            {"num": "5", "lines": ["Logs tokens & cost", "per team"]},
        ],
        "flow_steps": [
            ["Check key", "& budget"],
            ["Pick", "model"],
            ["Retry or", "fallback"],
            ["Log tokens", "& cost"],
        ],
    },
    {
        "id": "api-gateway",
        "title": "API Gateway",
        "lane_bg": "#EEF2FF",
        "lane_border": "#A5B4FC",
        "accent": "#3730A3",
        "accent_soft": "#E0E7FF",
        "callout_1": ["Clients hit one", "public entry point"],
        "callout_2": ["Authenticates, authorizes", "& rate-limits"],
        "clients": [
            {"label": "Web App", "badge": "WB", "badge_bg": "#1D4ED8"},
            {"label": "Mobile App", "badge": "MB", "badge_bg": "#4338CA"},
            {"label": "Partner API", "badge": "AP", "badge_bg": "#0369A1"},
        ],
        "tools": [
            {"name": "AWS API Gateway", "badge": "AW", "badge_bg": "#6D28D9"},
            {"name": "Apigee", "badge": "AG", "badge_bg": "#B91C1C"},
            {"name": "Azure API Management", "badge": "AZ", "badge_bg": "#0369A1"},
        ],
        "targets": [
            {"label": "Users Service", "badge": "US", "badge_bg": "#3730A3"},
            {"label": "Orders Service", "badge": "OD", "badge_bg": "#1D4ED8"},
            {"label": "Payments Service", "badge": "PY", "badge_bg": "#047857"},
        ],
        "callouts_right": [
            {"num": "3", "lines": ["Routes to the", "right microservice"]},
            {"num": "4", "lines": ["Can fan out to more", "services per call"]},
            {"num": "5", "lines": ["Merges replies into", "one response"]},
        ],
        "flow_steps": [
            ["Authenticate"],
            ["Rate", "limit"],
            ["Route", "request"],
            ["Merge", "response"],
        ],
    },
    {
        "id": "ai-proxy",
        "title": "AI Proxy",
        "lane_bg": "#ECFDF5",
        "lane_border": "#6EE7B7",
        "accent": "#047857",
        "accent_soft": "#D1FAE5",
        "callout_1": ["Drop-in: app just", "changes base URL"],
        "callout_2": ["Proxy masks PII &", "checks response cache"],
        "clients": [
            {"label": "Your App", "badge": "AP", "badge_bg": "#047857"},
            {"label": "Your Agent", "badge": "AG", "badge_bg": "#6D28D9"},
        ],
        "tools": [
            {"name": "Helicone", "badge": "HL", "badge_bg": "#0369A1"},
            {"name": "LiteLLM Proxy", "badge": "LL", "badge_bg": "#0F766E"},
            {"name": "Cloudflare AI Gateway", "badge": "CF", "badge_bg": "#B45309"},
        ],
        "targets": [
            {"label": "Response Cache", "badge": "CH", "badge_bg": "#047857"},
            {"label": "LLM API", "badge": "LM", "badge_bg": "#0F172A"},
            {"label": "Logs & Traces", "badge": "LG", "badge_bg": "#0369A1"},
        ],
        "callouts_right": [
            {"num": "3", "lines": ["Cache hit returns", "at zero LLM cost"]},
            {"num": "4", "lines": ["Cache miss forwards", "call to the LLM"]},
            {"num": "5", "lines": ["Logs every prompt,", "response & latency"]},
        ],
        "flow_steps": [
            ["Intercept", "call"],
            ["Mask", "PII"],
            ["Cache", "hit?"],
            ["Forward", "& log"],
        ],
    },
]


def _render_text_lines(
    x: float,
    y: float,
    text_lines: list[str],
    *,
    anchor: str = "start",
    font_size: float = 13.5,
    font_weight: str = "600",
    fill: str = "#1E293B",
    line_height: float = 17.0,
    data_role: str = "diagram-label",
    lane_id: str = "",
) -> str:
    escaped = [html.escape(line) for line in text_lines]
    start_dy = -0.5 * (len(escaped) - 1) * line_height
    lane_attr = f' data-lane="{html.escape(lane_id)}"' if lane_id else ""
    parts = [
        f'  <text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" dominant-baseline="central" '
        f'class="font-sans" font-size="{font_size}" font-weight="{font_weight}" fill="{fill}" '
        f'data-role="{html.escape(data_role)}"{lane_attr}>'
    ]
    for idx, line in enumerate(escaped):
        dy = start_dy if idx == 0 else line_height
        parts.append(f'<tspan x="{x:.1f}" dy="{dy:.1f}">{line}</tspan>')
    parts.append("</text>")
    return "".join(parts)


def _render_callout(
    cx: float,
    cy: float,
    num: str,
    text_lines: list[str],
    *,
    lane_id: str,
    bg_hex: str,
) -> list[str]:
    out = [
        f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="11" fill="#B91C1C" />',
        f'  <text x="{cx:.1f}" y="{cy:.1f}" text-anchor="middle" dominant-baseline="central" '
        f'class="font-sans" font-size="11.5" font-weight="700" fill="#FFFFFF" '
        f'data-role="callout-num" data-lane="{html.escape(lane_id)}" data-bg="#B91C1C">{html.escape(num)}</text>',
        _render_text_lines(
            cx + 18.0,
            cy,
            text_lines,
            anchor="start",
            font_size=13.0,
            font_weight="600",
            fill="#1E293B",
            line_height=16.5,
            data_role="callout-text",
            lane_id=lane_id,
        ),
    ]
    return out


def _render_node_box(
    x: float,
    y: float,
    w: float,
    h: float,
    badge: str,
    badge_bg: str,
    label: str,
    *,
    lane_id: str,
    border_hex: str,
) -> list[str]:
    cy = y + h / 2.0
    bx = x + 10.0
    by = cy - 13.0
    return [
        f'  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="10" '
        f'fill="#FFFFFF" stroke="{border_hex}" stroke-width="1.4" />',
        f'  <rect x="{bx:.1f}" y="{by:.1f}" width="26" height="26" rx="7" fill="{badge_bg}" />',
        f'  <text x="{bx + 13.0:.1f}" y="{cy:.1f}" text-anchor="middle" dominant-baseline="central" '
        f'class="font-mono" font-size="10.5" font-weight="700" fill="#FFFFFF" '
        f'data-role="node-badge" data-lane="{html.escape(lane_id)}" data-bg="{badge_bg}">{html.escape(badge)}</text>',
        f'  <text x="{bx + 34.0:.1f}" y="{cy:.1f}" text-anchor="start" dominant-baseline="central" '
        f'class="font-sans" font-size="13.0" font-weight="600" fill="#0F172A" '
        f'data-role="node-label" data-lane="{html.escape(lane_id)}" data-bg="#FFFFFF">{html.escape(label)}</text>',
    ]


def render_ai_gateways_svg() -> str:
    """Render the 'LLM Gateway vs API Gateway vs AI Proxy' 3-swimlane comparison SVG."""
    lines: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {CANVAS_WIDTH} {CANVAS_HEIGHT}" width="100%" '
        f'role="img" aria-labelledby="ai-gw-title ai-gw-desc">',
        '  <title id="ai-gw-title">LLM Gateway vs API Gateway vs AI Proxy — Where Each One Sits in Your AI Stack</title>',
        '  <desc id="ai-gw-desc">Three horizontal architectural swimlanes comparing LLM Gateways (Portkey, Kong AI Gateway, OpenRouter), '
        'API Gateways (AWS API Gateway, Apigee, Azure API Management), and AI Proxies (Helicone, LiteLLM Proxy, Cloudflare AI Gateway).</desc>',
        "  <defs>",
        "    <style>",
        '      .font-sans { font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }',
        '      .font-mono { font-family: "Roboto Mono", ui-monospace, SFMono-Regular, Menlo, monospace; }',
        "    </style>",
        "  </defs>",
        # Card background
        f'  <rect x="2" y="2" width="{CANVAS_WIDTH - 4}" height="{CANVAS_HEIGHT - 4}" rx="22" '
        f'fill="#F9F8F4" stroke="#CBD5E1" stroke-width="2" />',
        # Header
        f'  <text x="{CANVAS_WIDTH / 2:.1f}" y="48" text-anchor="middle" dominant-baseline="central" '
        f'class="font-sans" font-size="40" font-weight="800" fill="#0F172A" data-role="header-title">'
        f'LLM Gateway vs API Gateway vs AI Proxy</text>',
        f'  <rect x="{(CANVAS_WIDTH - 860) / 2:.1f}" y="76" width="860" height="6" rx="3" fill="#F59E0B" />',
        f'  <text x="{CANVAS_WIDTH / 2:.1f}" y="102" text-anchor="middle" dominant-baseline="central" '
        f'class="font-sans" font-size="16" font-weight="700" letter-spacing="1.6" fill="#334155" data-role="header-subtitle">'
        f'WHERE EACH ONE SITS IN YOUR AI STACK</text>',
    ]

    lane_x = 28.0
    lane_w = CANVAS_WIDTH - 56.0
    lane_h = 374.0
    lane_gap = 20.0
    start_y = 128.0

    for idx, lane in enumerate(LANES):
        ly = start_y + idx * (lane_h + lane_gap)
        lid = lane["id"]
        accent = lane["accent"]
        lane_bg = lane["lane_bg"]
        lane_border = lane["lane_border"]

        # Swimlane card
        lines.append(
            f'  <rect x="{lane_x:.1f}" y="{ly:.1f}" width="{lane_w:.1f}" height="{lane_h:.1f}" rx="18" '
            f'fill="{lane_bg}" stroke="{lane_border}" stroke-width="2" />'
        )

        # Left vertical rotated rail
        rail_x = lane_x + 14.0
        rail_y = ly + 18.0
        rail_w = 46.0
        rail_h = lane_h - 36.0
        rcx = rail_x + rail_w / 2.0
        rcy = rail_y + rail_h / 2.0
        lines.append(
            f'  <rect x="{rail_x:.1f}" y="{rail_y:.1f}" width="{rail_w:.1f}" height="{rail_h:.1f}" rx="12" fill="{accent}" />'
        )
        lines.append(
            f'  <text x="{rcx:.1f}" y="{rcy:.1f}" text-anchor="middle" dominant-baseline="central" '
            f'transform="rotate(-90 {rcx:.1f} {rcy:.1f})" class="font-sans" font-size="17" font-weight="700" '
            f'fill="#FFFFFF" data-role="rail-title" data-lane="{lid}" data-bg="{accent}">{html.escape(lane["title"])}</text>'
        )

        # Left Callout 1 & Callout 2
        lines.extend(_render_callout(116.0, ly + 52.0, "1", lane["callout_1"], lane_id=lid, bg_hex=lane_bg))
        lines.extend(_render_callout(116.0, ly + 318.0, "2", lane["callout_2"], lane_id=lid, bg_hex=lane_bg))

        # Center gateway card
        gw_x = 488.0
        gw_y = ly + 22.0
        gw_w = 292.0
        gw_h = 260.0
        lines.append(
            f'  <rect x="{gw_x:.1f}" y="{gw_y:.1f}" width="{gw_w:.1f}" height="{gw_h:.1f}" rx="16" '
            f'fill="#FFFFFF" stroke="{accent}" stroke-width="2" />'
        )
        lines.append(
            f'  <rect x="{gw_x + 20.0:.1f}" y="{gw_y + 14.0:.1f}" width="{gw_w - 40.0:.1f}" height="38" rx="10" fill="{accent}" />'
        )
        lines.append(
            f'  <text x="{gw_x + gw_w / 2.0:.1f}" y="{gw_y + 33.0:.1f}" text-anchor="middle" dominant-baseline="central" '
            f'class="font-sans" font-size="16.5" font-weight="700" fill="#FFFFFF" '
            f'data-role="gw-title" data-lane="{lid}" data-bg="{accent}">{html.escape(lane["title"])}</text>'
        )

        # Tool rows inside center gateway card
        for t_idx, tool in enumerate(lane["tools"]):
            ty = gw_y + 68.0 + t_idx * 60.0
            lines.extend(
                _render_node_box(
                    gw_x + 20.0,
                    ty,
                    gw_w - 40.0,
                    48.0,
                    tool["badge"],
                    tool["badge_bg"],
                    tool["name"],
                    lane_id=lid,
                    border_hex=lane_border,
                )
            )

        # Curved accent arrow from Callout 2 up into Center Gateway Card
        lines.append(
            f'  <path d="M 380.0 {ly + 320.0:.1f} Q 444.0 {ly + 320.0:.1f} 482.0 {ly + 266.0:.1f}" '
            f'fill="none" stroke="#B91C1C" stroke-width="2.2" />'
        )
        lines.append(
            f'  <polygon points="486.0,{ly + 261.0:.1f} 476.0,{ly + 265.0:.1f} 483.0,{ly + 272.0:.1f}" fill="#B91C1C" />'
        )

        # Client nodes (left of Center Gateway Card) + dashed connectors
        clients = lane["clients"]
        c_x = 290.0
        c_w = 152.0
        c_h = 46.0
        c_ys = (
            [ly + 42.0, ly + 122.0, ly + 202.0]
            if len(clients) == 3
            else [ly + 76.0, ly + 178.0]
        )
        for c_idx, client in enumerate(clients):
            cy = c_ys[c_idx]
            lines.extend(
                _render_node_box(
                    c_x,
                    cy,
                    c_w,
                    c_h,
                    client["badge"],
                    client["badge_bg"],
                    client["label"],
                    lane_id=lid,
                    border_hex=lane_border,
                )
            )
            src_y = cy + c_h / 2.0
            dst_y = gw_y + 100.0 + c_idx * 56.0
            lines.append(
                f'  <line x1="{c_x + c_w + 2.0:.1f}" y1="{src_y:.1f}" x2="{gw_x - 6.0:.1f}" y2="{dst_y:.1f}" '
                f'stroke="#475569" stroke-width="1.7" stroke-dasharray="5 4" />'
            )
            lines.append(
                f'  <polygon points="{gw_x:.1f},{dst_y:.1f} {gw_x - 7.0:.1f},{dst_y - 4.0:.1f} '
                f'{gw_x - 7.0:.1f},{dst_y + 4.0:.1f}" fill="#475569" />'
            )

        # Target nodes (right of Center Gateway Card) + dashed connectors + Right Callouts 3, 4, 5
        t_x = 820.0
        t_w = 180.0
        t_h = 46.0
        t_ys = [ly + 42.0, ly + 122.0, ly + 202.0]
        for r_idx, target in enumerate(lane["targets"]):
            ty = t_ys[r_idx]
            lines.extend(
                _render_node_box(
                    t_x,
                    ty,
                    t_w,
                    t_h,
                    target["badge"],
                    target["badge_bg"],
                    target["label"],
                    lane_id=lid,
                    border_hex=lane_border,
                )
            )
            src_y = gw_y + 92.0 + r_idx * 60.0
            dst_y = ty + t_h / 2.0
            lines.append(
                f'  <line x1="{gw_x + gw_w + 2.0:.1f}" y1="{src_y:.1f}" x2="{t_x - 6.0:.1f}" y2="{dst_y:.1f}" '
                f'stroke="#475569" stroke-width="1.7" stroke-dasharray="5 4" />'
            )
            lines.append(
                f'  <polygon points="{t_x:.1f},{dst_y:.1f} {t_x - 7.0:.1f},{dst_y - 4.0:.1f} '
                f'{t_x - 7.0:.1f},{dst_y + 4.0:.1f}" fill="#475569" />'
            )

            # Right callout 3/4/5
            rc = lane["callouts_right"][r_idx]
            lines.extend(
                _render_callout(
                    1034.0,
                    ty + t_h / 2.0,
                    rc["num"],
                    rc["lines"],
                    lane_id=lid,
                    bg_hex=lane_bg,
                )
            )

        # Bottom 4-step workflow strip
        flow_y = ly + 306.0
        step_w = 158.0
        step_h = 46.0
        step_gap = 24.0
        flow_start_x = 560.0
        for s_idx, step_lines in enumerate(lane["flow_steps"]):
            sx = flow_start_x + s_idx * (step_w + step_gap)
            lines.append(
                f'  <rect x="{sx:.1f}" y="{flow_y:.1f}" width="{step_w:.1f}" height="{step_h:.1f}" rx="10" '
                f'fill="#FFFFFF" stroke="{accent}" stroke-width="1.8" />'
            )
            lines.append(
                _render_text_lines(
                    sx + step_w / 2.0,
                    flow_y + step_h / 2.0,
                    step_lines,
                    anchor="middle",
                    font_size=12.5,
                    font_weight="700",
                    fill="#0F172A",
                    line_height=15.0,
                    data_role="flow-step",
                    lane_id=lid,
                )
            )
            if s_idx < len(lane["flow_steps"]) - 1:
                ax1 = sx + step_w + 3.0
                ax2 = sx + step_w + step_gap - 3.0
                ay = flow_y + step_h / 2.0
                lines.append(
                    f'  <line x1="{ax1:.1f}" y1="{ay:.1f}" x2="{ax2 - 6.0:.1f}" y2="{ay:.1f}" '
                    f'stroke="{accent}" stroke-width="2" stroke-linecap="round" />'
                )
                lines.append(
                    f'  <polygon points="{ax2:.1f},{ay:.1f} {ax2 - 7.0:.1f},{ay - 4.0:.1f} '
                    f'{ax2 - 7.0:.1f},{ay + 4.0:.1f}" fill="{accent}" />'
                )

    # Bottom attribution footer inside card
    lines.append(
        f'  <text x="{CANVAS_WIDTH / 2:.1f}" y="{CANVAS_HEIGHT - 22}" text-anchor="middle" dominant-baseline="central" '
        f'class="font-sans" font-size="13" font-weight="600" fill="#475569" data-role="footer-text">'
        f'Nubenetes V2 · AI Architecture Reference: LLM Gateway vs. API Gateway vs. AI Proxy</text>'
    )
    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def build_ai_gateways_section(
    *,
    heading_level: str = "##",
    folded: bool = False,
    include_anchor_note: bool = False,
) -> str:
    """Return the Markdown/HTML section embedding the AI Gateways SVG and breakdown."""
    sub_heading = "#" * min(len(heading_level) + 1, 6)
    anchor_hint = ""
    if include_anchor_note:
        anchor_hint = (
            "\n    Explore full API and GenAI gateway references in the [APIs Hub](api.md) "
            "or the [AI Agents and MCP Hub](ai-agents-mcp.md)."
        )

    visual_block = (
        '<div class="devops-stack-visual" markdown="1">\n\n'
        "[![LLM Gateway vs API Gateway vs AI Proxy — Where Each One Sits in Your AI Stack]"
        "(images/nubenetes_ai_gateways_comparison.svg){: .devops-stack-image .devops-stack-image--ai-gateways }]"
        '(images/nubenetes_ai_gateways_comparison.svg){: .devops-stack-link target="_blank" rel="noopener noreferrer" title="Click to open full-page diagram" }\n\n'
        "</div>\n"
    )

    toolbar_block = (
        '  <div class="devops-stack-toolbar" markdown="1">\n\n'
        '<span class="devops-stack-badge">LLM Gateway · API Gateway · AI Proxy · AI Architecture</span>\n\n'
        "[🔍 Open Full-Page Diagram ↗](images/nubenetes_ai_gateways_comparison.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
        "  </div>\n"
    )

    breakdown_block = (
        f"{sub_heading} The 3 Main Types of Gateways\n\n"
        "- ✅ **1. LLM Gateway — Managing Multiple AI Models** ([AI Infrastructure and Cloud](ai-eng-infra-cloud.md) · [Enterprise AI Platforms](enterprise-ai-platforms.md)): Provides one unified interface between applications/agents and multiple foundation-model providers.\n"
        "    - **Core capabilities**: Routes requests to the right model, switches across OpenAI, Anthropic, Gemini, and open-weight endpoints, enforces virtual-key budgets and rate limits, handles retries and provider failover, and tracks token usage and team costs.\n"
        "    - **Popular tools**: `Portkey`, `Kong AI Gateway`, `OpenRouter`.\n"
        "- ✅ **2. API Gateway — Managing Application Traffic** ([APIs](api.md) · [Kubernetes Networking](kubernetes-networking.md)): Controls how web, mobile, and partner clients communicate with backend microservices at a single public entry point.\n"
        "    - **Core capabilities**: Authenticates and authorizes callers, applies client rate limits, routes traffic to microservices, enforces API access policies, and aggregates responses from multiple downstream services.\n"
        "    - **Popular tools**: `AWS API Gateway`, `Apigee`, `Azure API Management` (and Kubernetes `Gateway API` / `Envoy` implementations).\n"
        "- ✅ **3. AI Proxy — Controlling AI Requests** ([Production Evals and Observability](ai-eng-prod-evals.md) · [AI Agents and MCP](ai-agents-mcp.md)): Sits drop-in between an application and LLM APIs (often via a simple base-URL change) to inspect, protect, and monitor AI traffic.\n"
        "    - **Core capabilities**: Inspects incoming prompts and outgoing responses, masks sensitive PII before egress, caches eligible responses to cut latency and cost, forwards misses to model APIs, and logs traces, prompts, and latency.\n"
        "    - **Popular tools**: `Helicone`, `LiteLLM Proxy`, `Cloudflare AI Gateway`.\n\n"
        f"{sub_heading} Key Difference and Architectural Takeaway\n\n"
        "- **API Gateway** manages access to **backend services**.\n"
        "- **LLM Gateway** manages access to **AI models**.\n"
        "- **AI Proxy** controls, caches, masks, and monitors **AI requests**.\n\n"
        "Capabilities often overlap—and some platforms cover more than one role—but scaling production AI requires more than wiring an LLM to an API: you need **traffic control, cost visibility, and multi-provider reliability**.\n\n"
    )

    if folded:
        showcase = (
            '<div class="devops-stack-showcase" markdown="1">\n'
            f"{toolbar_block}"
            '  <div class="devops-stack-guide" markdown="1">\n\n'
            '<details class="devops-stack-details" markdown="1">\n'
            '<summary class="devops-stack-summary">🔀 Expand AI Gateways Comparison Diagram (LLM Gateway vs. API Gateway vs. AI Proxy)</summary>\n\n'
            f"{visual_block}\n"
            f"{breakdown_block}"
            "👉 [**Explore the full AI Gateways guide in APIs →**](api.md#ai-gateways-compared-llm-gateway-vs-api-gateway-vs-ai-proxy)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
        )
    else:
        unfolded_visual = visual_block[:-len("</div>\n")] + "  </div>\n"
        showcase = (
            '<div class="devops-stack-showcase" markdown="1">\n'
            f"  {unfolded_visual}"
            f"{toolbar_block}"
            '  <div class="devops-stack-guide" markdown="1">\n\n'
            f"{breakdown_block}"
            "  </div>\n"
            "</div>\n\n"
        )

    return (
        f"{heading_level} AI Gateways Compared: LLM Gateway vs API Gateway vs AI Proxy\n\n"
        '!!! info "Not All AI Gateways Do the Same Job"\n'
        "    **API Gateway**, **LLM Gateway**, and **AI Proxy** may sound interchangeable, but each solves a distinct problem in a growing AI stack: "
        "managing application traffic, managing model providers, and inspecting/controlling individual AI requests."
        f"{anchor_hint}\n\n"
        f"{showcase}"
    )


def generate_ai_gateways_svg(svg_out: Path | str = DEFAULT_SVG_OUT) -> Path:
    """Write docs/images/nubenetes_ai_gateways_comparison.svg idempotently."""
    svg_content = render_ai_gateways_svg()
    out_path = Path(svg_out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.exists() and out_path.read_text(encoding="utf-8") == svg_content:
        return out_path
    out_path.write_text(svg_content, encoding="utf-8")
    return out_path


if __name__ == "__main__":
    written = generate_ai_gateways_svg()
    print(f"[OK] Generated {written}")
