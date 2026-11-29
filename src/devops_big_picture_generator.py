"""Deterministic SVG diagram and Markdown blueprint generator for 'The DevOps Big Picture'."""

from __future__ import annotations

import html
import math
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SVG_OUT = REPO_ROOT / "docs" / "images" / "devops-big-picture.svg"

CANVAS_WIDTH = 1164
CANVAS_HEIGHT = 1216
CENTER_Y = 656.0

# Left-shifted nested circles (innermost to outermost definition, drawn outermost first).
LAYERS: list[dict[str, Any]] = [
    {
        "id": "linux",
        "name": "Linux",
        "quote": ["\u201cIt\u2019s probably", "permissions.\u201d"],
        "cx": 254.0,
        "r": 128.0,
        "fill": "#FCE4DF",
        "stroke": "#D98A7C",
        "divider": "#E5A599",
        "pill_bg": "#9E2F26",
        "pill_w": 156.0,
        "pill_h": 34.0,
        "sectors": [],
    },
    {
        "id": "containers",
        "name": "Containers",
        "quote": ["\u201cIt works in", "my container.\u201d"],
        "cx": 331.0,
        "r": 219.0,
        "fill": "#FAF0CA",
        "stroke": "#C9A449",
        "divider": "#DAC078",
        "pill_bg": "#85570A",
        "pill_w": 124.0,
        "pill_h": 34.0,
        "pill_cx": 466.0,
        "sectors": [
            {"lines": ["OCI", "Runtimes"], "angle_start": -118.0, "angle_end": -84.0},
            {"lines": ["Dockerfiles", "/ OCI"], "angle_start": -84.0, "angle_end": -50.0},
            {"lines": ["Images", "& Tags"], "angle_start": -50.0, "angle_end": -18.0},
            {"lines": ["Registries"], "angle_start": 22.0, "angle_end": 54.0},
            {"lines": ["Volumes"], "angle_start": 54.0, "angle_end": 86.0},
            {"lines": ["Rootless", "Containers"], "angle_start": 86.0, "angle_end": 118.0},
        ],
    },
    {
        "id": "kubernetes",
        "name": "Kubernetes",
        "quote": ["\u201cThe pod is Running.", "Why is READY 0/1?\u201d"],
        "cx": 411.0,
        "r": 313.0,
        "fill": "#DCF2E4",
        "stroke": "#6DB58A",
        "divider": "#95CCA9",
        "pill_bg": "#16623B",
        "pill_w": 132.0,
        "pill_h": 34.0,
        "pill_cx": 637.0,
        "sectors": [
            {"lines": ["kubectl CLI"], "angle_start": -120.0, "angle_end": -94.0},
            {"lines": ["Pods"], "angle_start": -94.0, "angle_end": -68.0},
            {"lines": ["Deployments"], "angle_start": -68.0, "angle_end": -42.0},
            {"lines": ["Services"], "angle_start": -42.0, "angle_end": -16.0},
            {"lines": ["Probes"], "angle_start": 20.0, "angle_end": 50.0},
            {"lines": ["ConfigMaps", "& Secrets"], "angle_start": 50.0, "angle_end": 84.0},
            {"lines": ["Persistent", "Volumes"], "angle_start": 84.0, "angle_end": 118.0},
        ],
    },
    {
        "id": "platform",
        "name": "Platform Layer",
        "quote": ["\u201cI came to deploy one app.", "Now I\u2019m reading", "pod events.\u201d"],
        "cx": 495.0,
        "r": 411.0,
        "fill": "#DCEBF8",
        "stroke": "#6CA4CE",
        "divider": "#98C1DF",
        "pill_bg": "#175280",
        "pill_w": 142.0,
        "pill_h": 34.0,
        "pill_cx": 815.0,
        "sectors": [
            {"lines": ["Helm &", "Kustomize"], "angle_start": -118.0, "angle_end": -82.0},
            {"lines": ["Namespaces", "& Quotas"], "angle_start": -82.0, "angle_end": -48.0},
            {"lines": ["Ingress &", "Gateway API"], "angle_start": -48.0, "angle_end": -15.0},
            {"lines": ["Operators", "& CRDs"], "angle_start": 22.0, "angle_end": 55.0},
            {"lines": ["RBAC & Policy", "(OPA / Kyverno)"], "angle_start": 55.0, "angle_end": 88.0},
            {"lines": ["Service Mesh", "& IDPs"], "angle_start": 88.0, "angle_end": 120.0},
        ],
    },
    {
        "id": "day2",
        "name": "Day 2 Operations",
        "quote": ["\u201cWho\u2019s on call", "this weekend?\u201d"],
        "cx": 582.0,
        "r": 512.0,
        "fill": "#EAE2F6",
        "stroke": "#9D85C4",
        "divider": "#B8A5D8",
        "pill_bg": "#54327C",
        "pill_w": 152.0,
        "pill_h": 34.0,
        "pill_cx": 1000.0,
        "sectors": [
            {"lines": ["IaC &", "Automation"], "angle_start": -120.0, "angle_end": -92.0},
            {"lines": ["GitOps"], "angle_start": -92.0, "angle_end": -65.0},
            {"lines": ["Observability", "& Alerting"], "angle_start": -65.0, "angle_end": -38.0},
            {"lines": ["Backups", "& DR"], "angle_start": -38.0, "angle_end": -12.0},
            {"lines": ["Cluster", "Upgrades"], "angle_start": 18.0, "angle_end": 44.0},
            {"lines": ["App", "Rollbacks"], "angle_start": 44.0, "angle_end": 70.0},
            {"lines": ["Incident", "Response"], "angle_start": 70.0, "angle_end": 96.0},
            {"lines": ["Capacity", "& FinOps"], "angle_start": 96.0, "angle_end": 122.0},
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
    attrs = f' {extra_attrs.strip()}' if extra_attrs.strip() else ""
    parts = [
        f'  <text x="{x:.1f}" y="{y:.1f}" text-anchor="middle" dominant-baseline="central" '
        f'class="font-sans" font-size="{font_size}" font-weight="{font_weight}" fill="{fill}"{attrs}>'
    ]
    for idx, line in enumerate(escaped):
        dy = start_dy if idx == 0 else line_height
        parts.append(f'<tspan x="{x:.1f}" dy="{dy:.1f}">{line}</tspan>')
    parts.append("</text>")
    return "".join(parts)


def render_devops_big_picture_svg() -> str:
    """Render the provider-agnostic 'From ls to kubectl: The DevOps Big Picture' SVG."""
    lines: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {CANVAS_WIDTH} {CANVAS_HEIGHT}" width="100%" '
        f'role="img" aria-labelledby="devops-bp-title devops-bp-desc">',
        '  <title id="devops-bp-title">From ls to kubectl: The DevOps Big Picture (Provider-Agnostic)</title>',
        '  <desc id="devops-bp-desc">Five concentric layers of the provider-agnostic Cloud-Native DevOps stack: '
        'Linux, Containers, Kubernetes, Platform Layer, and Day 2 Operations.</desc>',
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
        f'  <text x="{CANVAS_WIDTH / 2:.1f}" y="48" text-anchor="middle" class="font-sans" font-size="23" '
        f'font-weight="700" fill="#1E293B">'
        f'From <tspan class="font-mono" fill="#9E2F26" font-weight="700">ls</tspan> to '
        f'<tspan class="font-mono" fill="#9E2F26" font-weight="700">kubectl</tspan>:</text>',
        f'  <text x="{CANVAS_WIDTH / 2:.1f}" y="94" text-anchor="middle" class="font-sans" font-size="42" '
        f'font-weight="800" fill="#0F172A">The DevOps Big Picture</text>',
        f'  <text x="{CANVAS_WIDTH / 2:.1f}" y="124" text-anchor="middle" class="font-sans" font-size="14.5" '
        f'font-weight="500" fill="#334155">Provider-agnostic Cloud-Native stack: every production layer builds on the one before it</text>',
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

        # Unique boundary angles for dividers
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

    # 3. Innermost circle (Linux) internal layout (exact chord-clipped dividers around central pill)
    linux = LAYERS[0]
    lx, lr = linux["cx"], linux["r"]
    top_div_y = -62.0
    bot_div_y = 64.0
    top_chord = math.sqrt(lr * lr - top_div_y * top_div_y)
    bot_chord = math.sqrt(lr * lr - bot_div_y * bot_div_y)
    lines.append(
        f'  <line x1="{lx:.1f}" y1="{CENTER_Y - lr:.1f}" x2="{lx:.1f}" y2="{CENTER_Y - 24.0:.1f}" '
        f'stroke="{linux["divider"]}" stroke-width="1.2" />'
    )
    lines.append(
        f'  <line x1="{lx - top_chord:.1f}" y1="{CENTER_Y + top_div_y:.1f}" x2="{lx + top_chord:.1f}" y2="{CENTER_Y + top_div_y:.1f}" '
        f'stroke="{linux["divider"]}" stroke-width="1.2" />'
    )
    lines.append(
        f'  <line x1="{lx:.1f}" y1="{CENTER_Y + bot_div_y:.1f}" x2="{lx:.1f}" y2="{CENTER_Y + lr:.1f}" '
        f'stroke="{linux["divider"]}" stroke-width="1.2" />'
    )
    lines.append(
        f'  <line x1="{lx - bot_chord:.1f}" y1="{CENTER_Y + bot_div_y:.1f}" x2="{lx + bot_chord:.1f}" y2="{CENTER_Y + bot_div_y:.1f}" '
        f'stroke="{linux["divider"]}" stroke-width="1.2" />'
    )

    linux_items = [
        (lx - 42.0, CENTER_Y - 84.0, ["Users &", "Groups"]),
        (lx + 42.0, CENTER_Y - 84.0, ["File", "Permissions"]),
        (lx - 52.0, CENTER_Y - 42.0, ["systemd"]),
        (lx + 52.0, CENTER_Y - 42.0, ["Networking"]),
        (lx - 40.0, CENTER_Y + 86.0, ["Storage"]),
        (lx + 40.0, CENTER_Y + 86.0, ["SELinux /", "AppArmor"]),
    ]
    for ix, iy, lbl_lines in linux_items:
        lines.append(
            _render_multiline_text(
                ix,
                iy,
                lbl_lines,
                font_size=13.0,
                font_weight="600",
                fill="#111827",
                line_height=15.2,
                extra_attrs='data-role="sector-label" data-layer="linux"',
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
        # Quote top-aligned right below pill so line 1 starts identically across all 5 rings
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
        f'Nubenetes V2 · Provider-Agnostic Cloud-Native Architecture Stack</text>'
    )

    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def build_devops_big_picture_section(*, heading_level: str = "##", include_anchor_note: bool = False) -> str:
    """Return the Markdown/HTML section embedding the SVG diagram and 5-layer bullet explanation."""
    anchor_hint = ""
    if include_anchor_note:
        anchor_hint = (
            "\n    Explore every layer across the Nubenetes V2 hubs linked below — "
            "jump directly to the [DevOps Architectural Hub](devops.md), or see how this substrate powers "
            "[The AI Engineering Big Picture](#the-ai-engineering-big-picture-from-prompts-to-mcp-agents) right below."
        )
    return (
        f"{heading_level} The DevOps Big Picture: From ls to kubectl\n\n"
        '!!! info "Provider-Agnostic Cloud-Native Stack"\n'
        "    Every DevOps journey starts with `ls` — and before you know it, you are debugging pod events with `kubectl` at scale. "
        "Most engineers jump straight into Kubernetes without mastering the layers underneath, yet in production **every layer builds on the one before it**."
        f"{anchor_hint}\n\n"
        '<div class="devops-stack-showcase" markdown="1">\n'
        '  <div class="devops-stack-visual" markdown="1">\n\n'
        "[![From ls to kubectl: The DevOps Big Picture — click to view full-page diagram]"
        "(images/devops-big-picture.svg){: .devops-stack-image }]"
        '(images/devops-big-picture.svg){: .devops-stack-link target="_blank" rel="noopener noreferrer" title="Click to open full-page diagram" }\n\n'
        "  </div>\n"
        '  <div class="devops-stack-toolbar" markdown="1">\n\n'
        '<span class="devops-stack-badge">Provider-Agnostic · 5 Production Layers</span>\n\n'
        "[🔍 Open Full-Page Diagram ↗](images/devops-big-picture.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
        "  </div>\n"
        '  <div class="devops-stack-guide" markdown="1">\n\n'
        '<details class="devops-stack-details" markdown="1">\n'
        '<summary class="devops-stack-summary">📋 Layer-by-Layer Production Breakdown (Click to expand all 5 layers)</summary>\n\n'
        "- 🐧 **Linux** ([Linux and SSH](linux.md)): Users and groups, file permissions, `systemd`, networking, storage, and kernel security (`SELinux` / `AppArmor`) — *“It’s probably permissions.”*\n"
        "- 📦 **Containers** ([Docker](docker.md) · [Container Managers](container-managers.md) · [Registries](registries.md)): OCI runtimes (`containerd`, `CRI-O`, Docker, Podman), `Dockerfile` / `Containerfile` builds, rootless containers, image tags, volumes, and registries — *“It works in my container.”*\n"
        "- ☸️ **Kubernetes** ([Kubernetes](kubernetes.md) · [kubectl](kubectl-commands.md) · [Storage](kubernetes-storage.md)): `kubectl` CLI, Pods, Deployments, Services, readiness and liveness probes, ConfigMaps and Secrets, and Persistent Volumes — *“The pod is Running. Why is READY 0/1?”*\n"
        "- 🧩 **Platform Layer** ([Networking and Gateway API](kubernetes-networking.md) · [Operators](kubernetes-operators-controllers.md) · [Security](kubernetes-security.md) · [Developer Portals](developerportals.md)): Namespaces and quotas, Ingress and Gateway API, `Helm` and `Kustomize`, Operators and CRDs, RBAC and policy engines (`OPA` / `Kyverno`), and service meshes / Internal Developer Portals — *“I came to deploy one app. Now I’m reading pod events.”*\n"
        "- 🛠️ **Day 2 Operations** ([GitOps](gitops.md) · [IaC](iac.md) · [Monitoring](monitoring.md) · [SRE](sre.md) · [Backup](kubernetes-backup-migrations.md) · [FinOps](finops.md)): Infrastructure as Code (`OpenTofu` / `Terraform` / `Ansible`), GitOps (`Argo CD` / `Flux`), observability and alerting, backups (`Velero`), cluster upgrades, app rollbacks, incident response, and capacity / FinOps — *“Who’s on call this weekend?”*\n\n"
        "</details>\n\n"
        "  </div>\n"
        "</div>\n\n"
    )


def generate_devops_big_picture_svg(svg_out: Path | str = DEFAULT_SVG_OUT) -> Path:
    """Write docs/images/devops-big-picture.svg idempotently."""
    svg_content = render_devops_big_picture_svg()
    out_path = Path(svg_out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.exists() and out_path.read_text(encoding="utf-8") == svg_content:
        return out_path
    out_path.write_text(svg_content, encoding="utf-8")
    return out_path


if __name__ == "__main__":
    written = generate_devops_big_picture_svg()
    print(f"[OK] Generated {written}")
