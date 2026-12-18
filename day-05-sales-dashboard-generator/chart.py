"""
Day 05 — chart generator.
Writes sales_chart.svg: monthly revenue bars with MoM growth labels,
hand-generated SVG (no plotting dependency).
Run: python chart.py
"""
from pathlib import Path

from main import compute_kpis, format_inr, generate_orders


def build_svg(kpis: dict) -> str:
    monthly = kpis["monthly_revenue"]
    growth = dict(kpis["mom_growth_pct"])
    width, height = 760, 420
    left, right, top, bottom = 70, 30, 60, 70
    plot_w = width - left - right
    plot_h = height - top - bottom
    peak = max(v for _, v in monthly)
    slot = plot_w / len(monthly)
    bar_w = slot * 0.58

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" font-family="system-ui, sans-serif">',
        f'<rect width="{width}" height="{height}" fill="#0f172a"/>',
        f'<text x="{width/2}" y="32" fill="#f8fafc" font-size="19" '
        f'font-weight="700" text-anchor="middle">Monthly Revenue — Jan to Jun 2026</text>',
        f'<text x="{width/2}" y="52" fill="#94a3b8" font-size="12" '
        f'text-anchor="middle">720 orders · total {format_inr(kpis["total_revenue"])} · '
        f'best month {kpis["best_month"][0]}</text>',
    ]
    # gridlines at 25/50/75/100% of peak
    for frac in (0.25, 0.5, 0.75, 1.0):
        y = top + plot_h * (1 - frac)
        parts.append(f'<line x1="{left}" y1="{y:.0f}" x2="{width-right}" y2="{y:.0f}" '
                     f'stroke="#334155" stroke-width="1"/>')
        parts.append(f'<text x="{left-8}" y="{y+4:.0f}" fill="#94a3b8" font-size="10" '
                     f'text-anchor="end">{peak*frac/100000:.1f}L</text>')

    for i, (month, revenue) in enumerate(monthly):
        h = revenue / peak * plot_h
        x = left + i * slot + (slot - bar_w) / 2
        y = top + plot_h - h
        colour = "#22c55e" if month == kpis["best_month"][0] else "#f59e0b"
        parts.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="{bar_w:.0f}" '
                     f'height="{h:.0f}" rx="5" fill="{colour}"/>')
        parts.append(f'<text x="{x+bar_w/2:.0f}" y="{y-22:.0f}" fill="#f8fafc" '
                     f'font-size="11" font-weight="600" text-anchor="middle">'
                     f'{format_inr(revenue)}</text>')
        if month in growth:
            pct = growth[month]
            gcol = "#4ade80" if pct >= 0 else "#f87171"
            parts.append(f'<text x="{x+bar_w/2:.0f}" y="{y-8:.0f}" fill="{gcol}" '
                         f'font-size="10" text-anchor="middle">{pct:+.1f}% MoM</text>')
        parts.append(f'<text x="{x+bar_w/2:.0f}" y="{top+plot_h+20}" fill="#cbd5e1" '
                     f'font-size="12" text-anchor="middle">{month}</text>')

    parts.append(f'<text x="{width/2}" y="{height-14}" fill="#64748b" font-size="11" '
                 f'text-anchor="middle">Day 05 Sales Dashboard Generator · '
                 f'Harish Kumar P · seeded synthetic data</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def main() -> None:
    kpis = compute_kpis(generate_orders())
    out = Path(__file__).with_name("sales_chart.svg")
    out.write_text(build_svg(kpis), encoding="utf-8")
    print(f"Chart written: {out.name}")


if __name__ == "__main__":
    main()
