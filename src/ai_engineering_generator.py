"""Dynamic SVG chart and Markdown table generator for AI Engineering benchmarks."""

from __future__ import annotations

import html
import os
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SKILLS_YAML = REPO_ROOT / "data" / "ai_engineering_skills.yaml"
DEFAULT_SVG_OUT = REPO_ROOT / "docs" / "images" / "ai-engineering-skills-2026.svg"


def load_skills_data(yaml_path: Path | str = DEFAULT_SKILLS_YAML) -> dict[str, Any]:
    """Load structured AI Engineering skill benchmarks from YAML."""
    with open(yaml_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if not isinstance(data, dict) or not data.get("skills"):
        raise ValueError(f"Invalid or empty AI Engineering skills dataset in {yaml_path}")
    return data


def render_skills_svg(data: dict[str, Any]) -> str:
    """Render a high-contrast, non-overlapping horizontal bar chart SVG from YAML data."""
    meta = data.get("metadata", {})
    pillars = data.get("pillars", {})
    skills = sorted(data.get("skills", []), key=lambda item: (-float(item["share"]), int(item["rank"])))
    milestones = data.get("milestones", [])

    title = html.escape(str(meta.get("title", "Top Skills Mentioned in AI Engineer Job Postings — 2026")))
    subtitle = html.escape(str(meta.get("subtitle", "Skills powering production AI applications")))
    credit = html.escape(str(meta.get("credit_text", "Nubenetes AI Engineering Hub")))
    y_max = max(float(meta.get("y_axis_max", 75)), max((float(s["share"]) for s in skills), default=70) + 5)

    width = 980
    header_h = 112
    row_h = 34
    rows_top = header_h + 14
    rows_h = len(skills) * row_h
    axis_h = 36
    milestones_h = 92 if milestones else 0
    footer_h = 34
    height = rows_top + rows_h + axis_h + milestones_h + footer_h

    label_x = 56
    track_x = 290
    track_w = 520
    pct_gap = 12
    badge_x = 894
    badge_w = 62

    lines: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" role="img" aria-labelledby="chart-title chart-desc">',
        f'  <title id="chart-title">{title}</title>',
        f'  <desc id="chart-desc">{subtitle}</desc>',
        '  <defs>',
        '    <style>',
        '      .font-sans { font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }',
        '      .font-mono { font-family: "Roboto Mono", ui-monospace, SFMono-Regular, Menlo, monospace; }',
        '    </style>',
        '  </defs>',
        f'  <rect x="0" y="0" width="{width}" height="{height}" rx="16" fill="#0f172a" stroke="#334155" stroke-width="2" />',
        f'  <text x="28" y="42" class="font-sans" font-size="22" font-weight="700" fill="#f8fafc">{title}</text>',
        f'  <text x="28" y="66" class="font-sans" font-size="13" font-weight="500" fill="#cbd5e1">{subtitle}</text>',
    ]

    # Color-coded pillar legend row (non-overlapping fixed columns)
    legend_x = 28
    legend_y = 94
    for p_key in ("core", "app", "cloud", "prod"):
        p_cfg = pillars.get(p_key)
        if not p_cfg:
            continue
        p_color = html.escape(str(p_cfg["color"]))
        p_label = html.escape(str(p_cfg["label"]))
        lines.append(f'  <rect x="{legend_x}" y="{legend_y - 10}" width="12" height="12" rx="3" fill="{p_color}" />')
        lines.append(
            f'  <text x="{legend_x + 18}" y="{legend_y}" class="font-sans" font-size="12" font-weight="600" fill="#e2e8f0">{p_label}</text>'
        )
        legend_x += 225

    lines.append(f'  <line x1="28" y1="{header_h}" x2="{width - 28}" y2="{header_h}" stroke="#1e293b" stroke-width="1.5" />')

    # Vertical grid lines across track
    grid_bottom = rows_top + rows_h + 4
    tick_values = [0, 20, 40, 60]
    for tv in tick_values:
        if tv > y_max:
            continue
        gx = round(track_x + (tv / y_max) * track_w, 1)
        lines.append(
            f'  <line x1="{gx}" y1="{rows_top - 4}" x2="{gx}" y2="{grid_bottom}" stroke="#1e293b" stroke-width="1" stroke-dasharray="4 4" />'
        )
        lines.append(
            f'  <text x="{gx}" y="{grid_bottom + 18}" text-anchor="middle" class="font-mono" font-size="11.5" font-weight="600" fill="#cbd5e1" data-role="axis-tick">{tv}%</text>'
        )

    # Render each skill row cleanly with guaranteed 34px row pitch
    for idx, skill in enumerate(skills):
        rank = int(skill["rank"])
        name = html.escape(str(skill["name"]))
        share = float(skill["share"])
        p_key = str(skill["pillar"])
        p_cfg = pillars.get(p_key, {})
        bar_color = html.escape(str(p_cfg.get("color", "#38bdf8")))
        p_short = html.escape(str(p_cfg.get("short", p_key.upper())))

        row_top = rows_top + idx * row_h
        text_y = row_top + 21
        bar_y = row_top + 7
        bar_h = 20
        bar_w = max(4.0, round((share / y_max) * track_w, 1))
        pct_x = round(track_x + bar_w + pct_gap, 1)

        if idx % 2 == 0:
            lines.append(
                f'  <rect x="20" y="{row_top + 1}" width="{width - 40}" height="{row_h - 2}" rx="6" fill="#131c31" />'
            )

        lines.append(
            f'  <text x="36" y="{text_y}" text-anchor="middle" class="font-mono" font-size="11.5" font-weight="700" fill="#94a3b8">#{rank}</text>'
        )
        lines.append(
            f'  <text x="{label_x}" y="{text_y}" class="font-sans" font-size="13" font-weight="600" fill="#f8fafc" data-role="skill-label">{name}</text>'
        )
        lines.append(
            f'  <rect x="{track_x}" y="{bar_y}" width="{track_w}" height="{bar_h}" rx="5" fill="#1e293b" />'
        )
        lines.append(
            f'  <rect x="{track_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="5" fill="{bar_color}" data-role="skill-bar" data-share="{share:.1f}" />'
        )
        lines.append(
            f'  <text x="{pct_x}" y="{text_y}" class="font-mono" font-size="12.5" font-weight="700" fill="#f8fafc" data-role="skill-pct">{share:.1f}%</text>'
        )
        lines.append(
            f'  <rect x="{badge_x}" y="{bar_y}" width="{badge_w}" height="{bar_h}" rx="5" fill="#1e293b" stroke="{bar_color}" stroke-width="1" />'
        )
        lines.append(
            f'  <text x="{badge_x + badge_w / 2:.1f}" y="{text_y - 1}" text-anchor="middle" class="font-mono" font-size="10.5" font-weight="700" fill="{bar_color}">{p_short}</text>'
        )

    # Bottom 3 Milestone Cards matching the reference infographic
    if milestones:
        card_top = grid_bottom + 34
        card_w = 294
        card_gap = 21
        for m_idx, ms in enumerate(milestones[:3]):
            cx = 28 + m_idx * (card_w + card_gap)
            accent = html.escape(str(ms.get("accent", "#38bdf8")))
            stage = html.escape(str(ms.get("stage", "")))
            detail = html.escape(str(ms.get("detail", "")))
            lines.append(
                f'  <rect x="{cx}" y="{card_top}" width="{card_w}" height="68" rx="10" fill="#1e293b" stroke="{accent}" stroke-width="1.5" />'
            )
            lines.append(
                f'  <text x="{cx + 16}" y="{card_top + 27}" class="font-sans" font-size="14" font-weight="700" fill="{accent}">{stage}</text>'
            )
            lines.append(
                f'  <text x="{cx + 16}" y="{card_top + 49}" class="font-sans" font-size="12" font-weight="500" fill="#e2e8f0">{detail}</text>'
            )

    footer_y = height - 12
    lines.append(
        f'  <text x="28" y="{footer_y}" class="font-sans" font-size="11" font-weight="500" fill="#cbd5e1">{credit}</text>'
    )
    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def generate_skills_table_md(data: dict[str, Any]) -> str:
    """Render the Markdown benchmark table dynamically from YAML data."""
    pillars = data.get("pillars", {})
    skills = sorted(data.get("skills", []), key=lambda item: (-float(item["share"]), int(item["rank"])))
    rows = [
        "| Rank | Skill | Job Posting Share (%) | Primary Stack Pillar | Deep-Dive Hub |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]
    for s in skills:
        rank = int(s["rank"])
        name = str(s["name"])
        share = float(s["share"])
        p_cfg = pillars.get(str(s["pillar"]), {})
        p_label = str(p_cfg.get("label", s["pillar"])).replace("&", "and")
        slug = str(p_cfg.get("slug", "ai-engineering"))
        rows.append(f"| {rank} | **{name}** | **{share:.1f}%** | {p_label} | [{p_label}]({slug}.md) |")
    return "\n".join(rows)


def generate_ai_engineering_chart(
    yaml_path: Path | str = DEFAULT_SKILLS_YAML,
    svg_out: Path | str = DEFAULT_SVG_OUT,
) -> Path:
    """Load data/ai_engineering_skills.yaml and write docs/images/ai-engineering-skills-2026.svg."""
    data = load_skills_data(yaml_path)
    svg_content = render_skills_svg(data)
    out_path = Path(svg_out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.exists() and out_path.read_text(encoding="utf-8") == svg_content:
        return out_path
    out_path.write_text(svg_content, encoding="utf-8")
    return out_path


if __name__ == "__main__":
    written = generate_ai_engineering_chart()
    print(f"[OK] Generated {written}")
