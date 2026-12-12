"""Deterministic SVG diagram and Markdown blueprint generator for KEP-4960 Container Stop Signals."""

from __future__ import annotations

import html
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SVG_OUT = REPO_ROOT / "docs" / "images" / "nubenetes_k8s_stop_signals_kep4960.svg"

CANVAS_WIDTH = 1320
CANVAS_HEIGHT = 960

YAML_LINES: list[dict[str, Any]] = [
    {"tokens": [("apiVersion", "#7DD3FC"), (": ", "#CBD5E1"), ("apps/v1", "#FDBA74")]},
    {"tokens": [("kind", "#7DD3FC"), (": ", "#CBD5E1"), ("Deployment", "#FDBA74")]},
    {"tokens": [("metadata", "#7DD3FC"), (":", "#CBD5E1")]},
    {"tokens": [("  name", "#7DD3FC"), (": ", "#CBD5E1"), ("nginx-graceful-stop", "#FDBA74")]},
    {"tokens": [("  labels", "#7DD3FC"), (":", "#CBD5E1")]},
    {"tokens": [("    app", "#7DD3FC"), (": ", "#CBD5E1"), ("nginx-graceful-stop", "#FDBA74")]},
    {"tokens": [("spec", "#7DD3FC"), (":", "#CBD5E1")]},
    {"tokens": [("  replicas", "#7DD3FC"), (": ", "#CBD5E1"), ("2", "#FDE047")]},
    {"tokens": [("  selector", "#7DD3FC"), (":", "#CBD5E1")]},
    {"tokens": [("    matchLabels", "#7DD3FC"), (":", "#CBD5E1")]},
    {"tokens": [("      app", "#7DD3FC"), (": ", "#CBD5E1"), ("nginx-graceful-stop", "#FDBA74")]},
    {"tokens": [("  template", "#7DD3FC"), (":", "#CBD5E1")]},
    {"tokens": [("    metadata", "#7DD3FC"), (":", "#CBD5E1")]},
    {"tokens": [("      labels", "#7DD3FC"), (":", "#CBD5E1")]},
    {"tokens": [("        app", "#7DD3FC"), (": ", "#CBD5E1"), ("nginx-graceful-stop", "#FDBA74")]},
    {"tokens": [("    spec", "#7DD3FC"), (":", "#CBD5E1")]},
    {"highlight": "#14B8A6", "tokens": [("      os", "#5EEAD4"), (":", "#CBD5E1")]},
    {
        "highlight": "#14B8A6",
        "tokens": [
            ("        name", "#5EEAD4"),
            (": ", "#CBD5E1"),
            ("linux", "#FDE047"),
            ("             # required for stopSignal", "#94A3B8"),
        ],
    },
    {
        "highlight": "#38BDF8",
        "tokens": [
            ("      terminationGracePeriodSeconds", "#7DD3FC"),
            (": ", "#CBD5E1"),
            ("45", "#FDE047"),
            ("  # time before SIGKILL", "#94A3B8"),
        ],
    },
    {"tokens": [("      containers", "#7DD3FC"), (":", "#CBD5E1")]},
    {"tokens": [("        - name", "#7DD3FC"), (": ", "#CBD5E1"), ("nginx", "#FDBA74")]},
    {"tokens": [("          image", "#7DD3FC"), (": ", "#CBD5E1"), ("nginx:1.27", "#FDBA74")]},
    {"tokens": [("          ports", "#7DD3FC"), (":", "#CBD5E1")]},
    {"tokens": [("            - containerPort", "#7DD3FC"), (": ", "#CBD5E1"), ("80", "#FDE047")]},
    {"highlight": "#14B8A6", "tokens": [("          lifecycle", "#5EEAD4"), (":", "#CBD5E1")]},
    {
        "highlight": "#14B8A6",
        "tokens": [("            # SIGQUIT lets NGINX drain in-flight requests", "#CBD5E1")],
    },
    {
        "highlight": "#14B8A6",
        "tokens": [("            # Linux: POSIX signals | Windows: SIGTERM/SIGKILL", "#CBD5E1")],
    },
    {
        "highlight": "#14B8A6",
        "tokens": [("            stopSignal", "#5EEAD4"), (": ", "#CBD5E1"), ("SIGQUIT", "#FDE047")],
    },
    {"tokens": [("          resources", "#7DD3FC"), (":", "#CBD5E1")]},
    {"tokens": [("            requests", "#7DD3FC"), (":", "#CBD5E1")]},
    {"tokens": [("              cpu", "#7DD3FC"), (": ", "#CBD5E1"), ('"100m"', "#FDBA74")]},
    {"tokens": [("              memory", "#7DD3FC"), (": ", "#CBD5E1"), ('"64Mi"', "#FDBA74")]},
]

PRECEDENCE_LEVELS: list[dict[str, str]] = [
    {
        "num": "1",
        "title": "Pod Manifest (lifecycle.stopSignal)",
        "detail": "Highest priority — overrides image STOPSIGNAL cleanly (e.g., SIGQUIT)",
        "bg": "#F0FDFA",
        "border": "#14B8A6",
        "badge_bg": "#0F766E",
    },
    {
        "num": "2",
        "title": "Container Image (Dockerfile STOPSIGNAL)",
        "detail": "Used when manifest leaves stopSignal unset; requires custom rebuild",
        "bg": "#F8FAFC",
        "border": "#CBD5E1",
        "badge_bg": "#334155",
    },
    {
        "num": "3",
        "title": "Runtime Default (SIGTERM)",
        "detail": "Applied if neither manifest nor image sets a signal (NGINX exits fast)",
        "bg": "#F8FAFC",
        "border": "#CBD5E1",
        "badge_bg": "#475569",
    },
]

CRI_STEPS: list[dict[str, str]] = [
    {
        "num": "1",
        "title": "API Server",
        "line1": "Validates stopSignal",
        "line2": "against spec.os.name",
        "accent": "#0369A1",
    },
    {
        "num": "2",
        "title": "kubelet",
        "line1": "Resolves manifest >",
        "line2": "image > SIGTERM priority",
        "accent": "#0F766E",
    },
    {
        "num": "3",
        "title": "CRI Runtime",
        "line1": "containerd / CRI-O",
        "line2": "receives CRI stopSignal",
        "accent": "#4338CA",
    },
    {
        "num": "4",
        "title": "Container Process",
        "line1": "Receives SIGQUIT &",
        "line2": "drains active traffic",
        "accent": "#047857",
    },
]

PREREQUISITES: list[dict[str, str]] = [
    {
        "badge": "OS",
        "badge_bg": "#0F766E",
        "title": "Set spec.os.name explicitly",
        "detail": "Linux allows standard POSIX signals; Windows allows SIGTERM and SIGKILL only.",
    },
    {
        "badge": "CRI",
        "badge_bg": "#0369A1",
        "title": "Verify containerd / CRI-O support",
        "detail": "Older CRI runtimes ignore the new field and silently fall back to SIGTERM.",
    },
    {
        "badge": "GRC",
        "badge_bg": "#B45309",
        "title": "Size terminationGracePeriodSeconds",
        "detail": "Give workloads enough time (e.g., 45s) to finish draining before SIGKILL.",
    },
]


def _svg_text(
    *,
    x: float,
    y: float,
    text: str,
    font_size: float = 13.0,
    font_weight: str = "500",
    fill: str = "#0F172A",
    data_bg: str = "#FFFFFF",
    text_anchor: str = "start",
    font_family: str = "font-sans",
    data_role: str = "label",
) -> str:
    return (
        f'  <text x="{x:.1f}" y="{y:.1f}" text-anchor="{text_anchor}" dominant-baseline="central" '
        f'class="{font_family}" font-size="{font_size}" font-weight="{font_weight}" '
        f'fill="{fill}" data-bg="{data_bg}" data-role="{html.escape(data_role)}">'
        f"{html.escape(text)}</text>"
    )


def render_k8s_stop_signals_svg() -> str:
    """Render the deterministic KEP-4960 Container Stop Signals architecture SVG."""
    lines: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {CANVAS_WIDTH} {CANVAS_HEIGHT}" '
        f'width="{CANVAS_WIDTH}" height="{CANVAS_HEIGHT}" role="img" '
        'aria-labelledby="k8s-stop-signals-title k8s-stop-signals-desc">',
        '  <title id="k8s-stop-signals-title">Kubernetes 1.38 (KEP-4960): Container Stop Signals</title>',
        '  <desc id="k8s-stop-signals-desc">Vendor-neutral Kubernetes 1.38 KEP-4960 manifest example and signal resolution flow using lifecycle.stopSignal for zero-downtime graceful shutdown.</desc>',
        "  <style>",
        '    .font-sans { font-family: "Inter", "Segoe UI", system-ui, -apple-system, sans-serif; }',
        '    .font-mono { font-family: "JetBrains Mono", "Fira Code", "SFMono-Regular", Consolas, monospace; }',
        "  </style>",
        "  <defs>",
        '    <linearGradient id="mint-bg" x1="0" y1="0" x2="1" y2="1">',
        '      <stop offset="0%" stop-color="#CCFBF1" />',
        '      <stop offset="50%" stop-color="#E6FFFA" />',
        '      <stop offset="100%" stop-color="#D1FAE5" />',
        "    </linearGradient>",
        '    <filter id="card-shadow" x="-3%" y="-3%" width="106%" height="108%">',
        '      <feDropShadow dx="0" dy="6" stdDeviation="10" flood-color="#0F172A" flood-opacity="0.10" />',
        "    </filter>",
        "  </defs>",
        f'  <rect x="0" y="0" width="{CANVAS_WIDTH}" height="{CANVAS_HEIGHT}" fill="url(#mint-bg)" />',
        f'  <rect x="14" y="14" width="{CANVAS_WIDTH - 28}" height="{CANVAS_HEIGHT - 28}" rx="18" '
        'fill="#F0FDFA" stroke="#5EEAD4" stroke-width="1.5" />',
    ]

    # Header block
    lines.append(
        _svg_text(
            x=38,
            y=46,
            text="Kubernetes 1.38 (KEP-4960): Container Stop Signals",
            font_size=30,
            font_weight="800",
            fill="#0F172A",
            data_bg="#F0FDFA",
            data_role="title",
        )
    )
    lines.append(
        _svg_text(
            x=38,
            y=80,
            text="MANIFEST-LEVEL GRACEFUL SHUTDOWN WITH LIFECYCLE.STOPSIGNAL (BETA IN 1.38 · ALPHA IN 1.33)",
            font_size=13.5,
            font_weight="700",
            fill="#0F766E",
            data_bg="#F0FDFA",
            data_role="subtitle",
        )
    )
    # Header status pill on top right
    lines.append(
        '  <rect x="1044" y="34" width="240" height="36" rx="18" fill="#0F766E" />'
    )
    lines.append(
        _svg_text(
            x=1164,
            y=52,
            text="KEP-4960 · SIG-NODE · BETA 1.38",
            font_size=12.5,
            font_weight="800",
            fill="#FFFFFF",
            data_bg="#0F766E",
            text_anchor="middle",
            data_role="header-badge",
        )
    )

    # Left panel: macOS terminal code window
    left_x, left_y, left_w, left_h = 36, 114, 676, 790
    lines.append(
        f'  <rect x="{left_x}" y="{left_y}" width="{left_w}" height="{left_h}" rx="14" '
        'fill="#0F172A" stroke="#334155" stroke-width="1.5" filter="url(#card-shadow)" />'
    )
    # Window top chrome bar
    lines.append(
        f'  <path d="M {left_x + 14},{left_y} H {left_x + left_w - 14} '
        f'A 14,14 0 0 1 {left_x + left_w},{left_y + 14} V {left_y + 42} '
        f'H {left_x} V {left_y + 14} A 14,14 0 0 1 {left_x + 14},{left_y} Z" fill="#1E293B" />'
    )
    lines.append(
        f'  <line x1="{left_x}" y1="{left_y + 42}" x2="{left_x + left_w}" y2="{left_y + 42}" '
        'stroke="#334155" stroke-width="1" />'
    )
    lines.append(f'  <circle cx="{left_x + 24}" cy="{left_y + 21}" r="6.5" fill="#EF4444" />')
    lines.append(f'  <circle cx="{left_x + 45}" cy="{left_y + 21}" r="6.5" fill="#F59E0B" />')
    lines.append(f'  <circle cx="{left_x + 66}" cy="{left_y + 21}" r="6.5" fill="#10B981" />')
    lines.append(
        _svg_text(
            x=left_x + left_w / 2.0 + 18,
            y=left_y + 21,
            text="nginx-graceful-stop.yaml · apps/v1 Deployment",
            font_size=12.5,
            font_weight="600",
            fill="#E2E8F0",
            data_bg="#1E293B",
            text_anchor="middle",
            font_family="font-mono",
            data_role="window-title",
        )
    )

    # Render YAML lines
    code_start_y = left_y + 62
    line_step = 21.8
    for idx, entry in enumerate(YAML_LINES):
        row_y = code_start_y + idx * line_step
        highlight = entry.get("highlight")
        row_bg = "#16253B" if highlight else "#0F172A"
        if highlight:
            lines.append(
                f'  <rect x="{left_x + 2}" y="{row_y - 10.5:.1f}" width="{left_w - 4}" '
                f'height="21.0" fill="#16253B" />'
            )
            lines.append(
                f'  <rect x="{left_x + 2}" y="{row_y - 10.5:.1f}" width="4" '
                f'height="21.0" fill="{highlight}" />'
            )

        # Line number gutter
        lines.append(
            _svg_text(
                x=left_x + 26,
                y=row_y,
                text=f"{idx + 1:2d}",
                font_size=11.5,
                font_weight="500",
                fill="#94A3B8",
                data_bg=row_bg,
                text_anchor="end",
                font_family="font-mono",
                data_role="yaml-lineno",
            )
        )

        tspans = "".join(
            f'<tspan fill="{tok_color}" data-bg="{row_bg}">{html.escape(tok_text)}</tspan>'
            for tok_text, tok_color in entry["tokens"]
        )
        lines.append(
            f'  <text x="{left_x + 40}" y="{row_y:.1f}" dominant-baseline="central" '
            f'class="font-mono" font-size="13.2" font-weight="500" fill="#CBD5E1" '
            f'data-bg="{row_bg}" data-role="yaml-line" xml:space="preserve">{tspans}</text>'
        )

    # Code window footer callout bar
    bar_y = left_y + left_h - 40
    lines.append(
        f'  <rect x="{left_x + 14}" y="{bar_y}" width="{left_w - 28}" height="28" rx="8" '
        'fill="#1E293B" stroke="#334155" stroke-width="1" />'
    )
    lines.append(
        _svg_text(
            x=left_x + left_w / 2.0,
            y=bar_y + 14,
            text="Validates resources.requests nesting + explicit spec.os.name + lifecycle.stopSignal",
            font_size=12.0,
            font_weight="600",
            fill="#5EEAD4",
            data_bg="#1E293B",
            text_anchor="middle",
            data_role="code-footer",
        )
    )

    # Right panel cards
    right_x = 736
    right_w = 548

    # Card 1: Signal Resolution Precedence
    c1_y, c1_h = 114, 246
    lines.append(
        f'  <rect x="{right_x}" y="{c1_y}" width="{right_w}" height="{c1_h}" rx="14" '
        'fill="#FFFFFF" stroke="#99F6E4" stroke-width="1.5" filter="url(#card-shadow)" />'
    )
    lines.append(f'  <rect x="{right_x + 18}" y="{c1_y + 16}" width="142" height="22" rx="11" fill="#0F766E" />')
    lines.append(
        _svg_text(
            x=right_x + 89,
            y=c1_y + 27,
            text="PRECEDENCE ORDER",
            font_size=10.5,
            font_weight="800",
            fill="#FFFFFF",
            data_bg="#0F766E",
            text_anchor="middle",
            data_role="card-badge",
        )
    )
    lines.append(
        _svg_text(
            x=right_x + 172,
            y=c1_y + 27,
            text="1. Manifest Wins Over Image & Runtime",
            font_size=16.5,
            font_weight="800",
            fill="#0F172A",
            data_bg="#FFFFFF",
            data_role="card-title",
        )
    )

    for idx, item in enumerate(PRECEDENCE_LEVELS):
        ry = c1_y + 52 + idx * 62
        rw = right_w - 36
        rx = right_x + 18
        lines.append(
            f'  <rect x="{rx}" y="{ry}" width="{rw}" height="50" rx="10" '
            f'fill="{item["bg"]}" stroke="{item["border"]}" stroke-width="1.5" />'
        )
        lines.append(
            f'  <circle cx="{rx + 22}" cy="{ry + 25}" r="12" fill="{item["badge_bg"]}" />'
        )
        lines.append(
            _svg_text(
                x=rx + 22,
                y=ry + 25,
                text=item["num"],
                font_size=12,
                font_weight="800",
                fill="#FFFFFF",
                data_bg=item["badge_bg"],
                text_anchor="middle",
                data_role="step-num",
            )
        )
        lines.append(
            _svg_text(
                x=rx + 44,
                y=ry + 17,
                text=item["title"],
                font_size=13.5,
                font_weight="700",
                fill="#0F172A",
                data_bg=item["bg"],
                data_role="step-title",
            )
        )
        lines.append(
            _svg_text(
                x=rx + 44,
                y=ry + 35,
                text=item["detail"],
                font_size=11.8,
                font_weight="500",
                fill="#334155",
                data_bg=item["bg"],
                data_role="step-detail",
            )
        )
        if idx < len(PRECEDENCE_LEVELS) - 1:
            ax = rx + 22
            ay1 = ry + 50
            ay2 = ry + 61
            lines.append(f'  <line x1="{ax}" y1="{ay1}" x2="{ax}" y2="{ay2 - 3}" stroke="#0F766E" stroke-width="2" />')
            lines.append(
                f'  <polygon points="{ax},{ay2} {ax - 4},{ay2 - 5} {ax + 4},{ay2 - 5}" fill="#0F766E" />'
            )

    # Card 2: Control Plane & CRI Flow
    c2_y, c2_h = 376, 266
    lines.append(
        f'  <rect x="{right_x}" y="{c2_y}" width="{right_w}" height="{c2_h}" rx="14" '
        'fill="#FFFFFF" stroke="#BAE6FD" stroke-width="1.5" filter="url(#card-shadow)" />'
    )
    lines.append(f'  <rect x="{right_x + 18}" y="{c2_y + 16}" width="132" height="22" rx="11" fill="#0369A1" />')
    lines.append(
        _svg_text(
            x=right_x + 84,
            y=c2_y + 27,
            text="EXECUTION PATH",
            font_size=10.5,
            font_weight="800",
            fill="#FFFFFF",
            data_bg="#0369A1",
            text_anchor="middle",
            data_role="card-badge",
        )
    )
    lines.append(
        _svg_text(
            x=right_x + 162,
            y=c2_y + 27,
            text="2. How KEP-4960 Delivers the Signal",
            font_size=16.5,
            font_weight="800",
            fill="#0F172A",
            data_bg="#FFFFFF",
            data_role="card-title",
        )
    )

    box_w = 240.0
    box_h = 64.0
    col_xs = [right_x + 18.0, right_x + 18.0 + box_w + 32.0]
    row_ys = [c2_y + 54.0, c2_y + 144.0]

    for idx, step in enumerate(CRI_STEPS):
        col = idx % 2
        row = idx // 2
        bx = col_xs[col]
        by = row_ys[row]
        lines.append(
            f'  <rect x="{bx:.1f}" y="{by:.1f}" width="{box_w:.1f}" height="{box_h:.1f}" rx="10" '
            'fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.5" />'
        )
        lines.append(
            f'  <circle cx="{bx + 20:.1f}" cy="{by + 20:.1f}" r="10.5" fill="{step["accent"]}" />'
        )
        lines.append(
            _svg_text(
                x=bx + 20,
                y=by + 20,
                text=step["num"],
                font_size=11,
                font_weight="800",
                fill="#FFFFFF",
                data_bg=step["accent"],
                text_anchor="middle",
                data_role="cri-num",
            )
        )
        lines.append(
            _svg_text(
                x=bx + 38,
                y=by + 20,
                text=step["title"],
                font_size=13.5,
                font_weight="800",
                fill="#0F172A",
                data_bg="#F8FAFC",
                data_role="cri-title",
            )
        )
        lines.append(
            _svg_text(
                x=bx + 14,
                y=by + 39,
                text=step["line1"],
                font_size=11.5,
                font_weight="500",
                fill="#334155",
                data_bg="#F8FAFC",
                data_role="cri-line",
            )
        )
        lines.append(
            _svg_text(
                x=bx + 14,
                y=by + 53,
                text=step["line2"],
                font_size=11.5,
                font_weight="500",
                fill="#334155",
                data_bg="#F8FAFC",
                data_role="cri-line",
            )
        )

    # Arrows between boxes 1->2, 2->3 (Z-path), 3->4
    for r_y in row_ys:
        ax1 = col_xs[0] + box_w + 3
        ax2 = col_xs[1] - 3
        ay = r_y + box_h / 2.0
        lines.append(f'  <line x1="{ax1:.1f}" y1="{ay:.1f}" x2="{ax2 - 6:.1f}" y2="{ay:.1f}" stroke="#0369A1" stroke-width="2" />')
        lines.append(f'  <polygon points="{ax2:.1f},{ay:.1f} {ax2 - 7:.1f},{ay - 4:.1f} {ax2 - 7:.1f},{ay + 4:.1f}" fill="#0369A1" />')

    z_start_x = col_xs[1] + box_w / 2.0
    z_start_y = row_ys[0] + box_h + 2.0
    z_mid_y = (row_ys[0] + box_h + row_ys[1]) / 2.0
    z_end_x = col_xs[0] + box_w / 2.0
    z_end_y = row_ys[1] - 2.0
    lines.append(
        f'  <path d="M {z_start_x:.1f},{z_start_y:.1f} L {z_start_x:.1f},{z_mid_y:.1f} '
        f'L {z_end_x:.1f},{z_mid_y:.1f} L {z_end_x:.1f},{z_end_y - 5:.1f}" '
        'fill="none" stroke="#0369A1" stroke-width="2" stroke-linejoin="round" />'
    )
    lines.append(
        f'  <polygon points="{z_end_x:.1f},{z_end_y:.1f} {z_end_x - 4.5:.1f},{z_end_y - 6:.1f} '
        f'{z_end_x + 4.5:.1f},{z_end_y - 6:.1f}" fill="#0369A1" />'
    )

    # Status callout at bottom of Card 2
    status_y = c2_y + 220
    lines.append(
        f'  <rect x="{right_x + 18}" y="{status_y}" width="{right_w - 36}" height="32" rx="8" '
        'fill="#ECFEFF" stroke="#67E8F9" stroke-width="1.2" />'
    )
    lines.append(
        _svg_text(
            x=right_x + right_w / 2.0,
            y=status_y + 16,
            text="Observed signal reported in status.containerStatuses[].stopSignal",
            font_size=12.5,
            font_weight="700",
            fill="#155E75",
            data_bg="#ECFEFF",
            text_anchor="middle",
            data_role="status-callout",
        )
    )

    # Card 3: Production Prerequisites
    c3_y, c3_h = 658, 246
    lines.append(
        f'  <rect x="{right_x}" y="{c3_y}" width="{right_w}" height="{c3_h}" rx="14" '
        'fill="#FFFFFF" stroke="#FDE68A" stroke-width="1.5" filter="url(#card-shadow)" />'
    )
    lines.append(f'  <rect x="{right_x + 18}" y="{c3_y + 16}" width="144" height="22" rx="11" fill="#B45309" />')
    lines.append(
        _svg_text(
            x=right_x + 90,
            y=c3_y + 27,
            text="ROLLOUT CHECKLIST",
            font_size=10.5,
            font_weight="800",
            fill="#FFFFFF",
            data_bg="#B45309",
            text_anchor="middle",
            data_role="card-badge",
        )
    )
    lines.append(
        _svg_text(
            x=right_x + 174,
            y=c3_y + 27,
            text="3. Production Prerequisites",
            font_size=16.5,
            font_weight="800",
            fill="#0F172A",
            data_bg="#FFFFFF",
            data_role="card-title",
        )
    )

    for idx, req in enumerate(PREREQUISITES):
        py = c3_y + 52 + idx * 62
        px = right_x + 18
        pw = right_w - 36
        lines.append(
            f'  <rect x="{px}" y="{py}" width="{pw}" height="52" rx="10" '
            'fill="#FFFBEB" stroke="#FCD34D" stroke-width="1.2" />'
        )
        lines.append(
            f'  <rect x="{px + 10}" y="{py + 13}" width="38" height="26" rx="7" fill="{req["badge_bg"]}" />'
        )
        lines.append(
            _svg_text(
                x=px + 29,
                y=py + 26,
                text=req["badge"],
                font_size=11,
                font_weight="800",
                fill="#FFFFFF",
                data_bg=req["badge_bg"],
                text_anchor="middle",
                data_role="req-badge",
            )
        )
        lines.append(
            _svg_text(
                x=px + 58,
                y=py + 17,
                text=req["title"],
                font_size=13.5,
                font_weight="700",
                fill="#0F172A",
                data_bg="#FFFBEB",
                data_role="req-title",
            )
        )
        lines.append(
            _svg_text(
                x=px + 58,
                y=py + 36,
                text=req["detail"],
                font_size=11.6,
                font_weight="500",
                fill="#334155",
                data_bg="#FFFBEB",
                data_role="req-detail",
            )
        )

    # Bottom footer
    lines.append(
        _svg_text(
            x=CANVAS_WIDTH / 2.0,
            y=CANVAS_HEIGHT - 28,
            text="Nubenetes V2 · Kubernetes Lifecycle Reference: KEP-4960 Container Stop Signals",
            font_size=13.0,
            font_weight="600",
            fill="#334155",
            data_bg="#F0FDFA",
            text_anchor="middle",
            data_role="footer-text",
        )
    )
    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def build_k8s_stop_signals_section(
    *,
    heading_level: str = "##",
    folded: bool = False,
    include_anchor_note: bool = False,
) -> str:
    """Return the Markdown/HTML section embedding the KEP-4960 SVG and breakdown."""
    anchor_hint = ""
    if include_anchor_note:
        anchor_hint = (
            "\n    Read the full unfolded guide in "
            "[Kubernetes Releases](kubernetes-releases.md#kubernetes-138-kep-4960-container-stop-signals) "
            "or browse the [Kubernetes Hub](kubernetes.md)."
        )

    visual_block = (
        '<div class="devops-stack-visual" markdown="1">\n\n'
        "[![Kubernetes 1.38 (KEP-4960): Container Stop Signals — Manifest-Level Graceful Shutdown]"
        "(images/nubenetes_k8s_stop_signals_kep4960.svg){: .devops-stack-image .devops-stack-image--k8s-stop-signals }]"
        '(images/nubenetes_k8s_stop_signals_kep4960.svg){: .devops-stack-link target="_blank" rel="noopener noreferrer" '
        'title="Click to open full-page diagram" }\n\n'
        "</div>\n"
    )

    sub_heading = "#" * min(len(heading_level) + 1, 6)

    breakdown_block = (
        f"{sub_heading} Why SIGTERM Breaks Zero-Downtime Rollouts\n\n"
        "- **Abrupt termination during routine cluster events**: Rolling deployments, node drains, autoscaling scale-downs, and spot instance reclamations all send a shutdown signal to containers—historically defaulting to `SIGTERM`.\n"
        "- **Workload mismatch (NGINX classic case)**: NGINX treats `SIGTERM` as a fast shutdown trigger instead of a graceful drain, requiring `SIGQUIT` to finish active in-flight requests cleanly; sending `SIGTERM` drops live requests and produces intermittent release errors.\n"
        "- **Dockerfile `STOPSIGNAL` limits**: Baking `STOPSIGNAL` into an image fails when consuming vendor images, unmodified public base images, or sharing one image across environments that need different shutdown behavior.\n\n"
        f"{sub_heading} How KEP-4960 Works in Kubernetes 1.38\n\n"
        "- **Beta graduation (`sig-node`)**: Introduced as alpha in Kubernetes `1.33` and graduating to beta in **`1.38`**, KEP-4960 adds `containers[].lifecycle.stopSignal` to the Pod specification so platform teams control shutdown behavior declaratively in YAML.\n"
        "- **Signal precedence order**: **`1.` Pod manifest `lifecycle.stopSignal`** overrides **`2.` container image `STOPSIGNAL`**, which overrides **`3.` runtime default `SIGTERM`**.\n"
        "- **CRI propagation and observability**: The `kubelet` passes the resolved signal over the Container Runtime Interface (CRI) to `containerd` or `CRI-O` ([Container Managers](container-managers.md)), and the active signal in use is reported back in `status.containerStatuses[].stopSignal` ([Kubernetes Troubleshooting](kubernetes-troubleshooting.md)).\n\n"
        f"{sub_heading} Prerequisites Before Enabling in Production\n\n"
        "- **Set `spec.os.name` explicitly**: Required because the Kubernetes API server validates `stopSignal` against the target OS—`linux` supports standard POSIX signals (`SIGTERM`, `SIGINT`, `SIGQUIT`, etc.), whereas `windows` accepts only `SIGTERM` and `SIGKILL`.\n"
        "- **Verify container runtime CRI support**: Check your `containerd` or `CRI-O` version before rollout; older runtimes ignore the new CRI field and fall back to image/default behavior.\n"
        "- **Align grace periods ([Kubernetes](kubernetes.md) · [DevOps](devops.md))**: Pair `stopSignal` with an adequate `terminationGracePeriodSeconds` so in-flight connections drain cleanly before `SIGKILL` is sent.\n\n"
    )

    if folded:
        inner_body = (
            f"{visual_block}\n"
            f"{breakdown_block}"
            "👉 [**Open the full unfolded guide in Kubernetes Releases →**]"
            "(kubernetes-releases.md#kubernetes-138-kep-4960-container-stop-signals)\n\n"
        )
        showcase = (
            '<div class="devops-stack-showcase" markdown="1">\n'
            '  <div class="devops-stack-toolbar" markdown="1">\n\n'
            '<span class="devops-stack-badge">Kubernetes 1.38 · KEP-4960 Beta · lifecycle.stopSignal · Zero-Downtime Shutdown</span>\n\n'
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_k8s_stop_signals_kep4960.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            '  <div class="devops-stack-guide" markdown="1">\n\n'
            '<details class="devops-stack-details" markdown="1">\n'
            '<summary class="devops-stack-summary">🛑 Expand Kubernetes 1.38 (KEP-4960) Container Stop Signals Diagram and Breakdown</summary>\n\n'
            f"{inner_body}"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
        )
    else:
        showcase = (
            '<div class="devops-stack-showcase" markdown="1">\n'
            f"  {visual_block}"
            '  <div class="devops-stack-toolbar" markdown="1">\n\n'
            '<span class="devops-stack-badge">Kubernetes 1.38 · KEP-4960 Beta · lifecycle.stopSignal · Zero-Downtime Shutdown</span>\n\n'
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_k8s_stop_signals_kep4960.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            '  <div class="devops-stack-guide" markdown="1">\n\n'
            f"{breakdown_block}"
            "  </div>\n"
            "</div>\n\n"
        )

    return (
        f"{heading_level} Kubernetes 1.38 (KEP-4960): Container Stop Signals\n\n"
        '!!! info "Manifest-Level Graceful Shutdown Without Rebuilding Container Images"\n'
        "    Many workloads such as NGINX treat `SIGTERM` as a fast shutdown and expect `SIGQUIT` to drain in-flight requests cleanly. "
        "**KEP-4960 (Container Stop Signals)**—alpha in Kubernetes `1.33` and graduating to beta in **`1.38`**—lets you set "
        "`lifecycle.stopSignal` directly in Pod and Deployment manifests instead of rebuilding container images."
        f"{anchor_hint}\n\n"
        f"{showcase}"
    )


def generate_k8s_stop_signals_svg(svg_out: Path | str = DEFAULT_SVG_OUT) -> Path:
    """Write docs/images/nubenetes_k8s_stop_signals_kep4960.svg idempotently."""
    svg_content = render_k8s_stop_signals_svg()
    out_path = Path(svg_out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.exists() and out_path.read_text(encoding="utf-8") == svg_content:
        return out_path
    out_path.write_text(svg_content, encoding="utf-8")
    return out_path


if __name__ == "__main__":
    written = generate_k8s_stop_signals_svg()
    print(f"[OK] Generated {written}")
