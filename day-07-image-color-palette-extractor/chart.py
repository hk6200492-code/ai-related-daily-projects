"""Generate palette_chart.svg - the extracted palette as proportional swatches."""
from main import colour_name, extract_palette, make_sample_image, temperature

W, H = 760, 300


def build_svg() -> str:
    pixels = make_sample_image()
    result = extract_palette(pixels, k=5)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}" font-family="Segoe UI, Arial, sans-serif">',
        f'<rect width="{W}" height="{H}" fill="#1C1917"/>',
        '<text x="30" y="42" fill="#FAF5EB" font-size="21" font-weight="700">'
        'Day 07 — Extracted Colour Palette (K-Means, k=5)</text>',
        '<text x="30" y="66" fill="#A8A29E" font-size="13">'
        'Synthetic sunset image · 9,600 pixels clustered from scratch · '
        'swatch width = share of image</text>',
    ]
    x, y, total_w, bar_h = 30.0, 92, W - 60, 92
    for c in result.colours:
        w = total_w * c.share
        parts.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{bar_h}" fill="{c.hex}"/>')
        x += w
    x = 30.0
    for c in result.colours:
        w = total_w * c.share
        parts += [
            f'<text x="{x + 4:.1f}" y="{y + bar_h + 26}" fill="#FAF5EB" '
            f'font-size="14" font-weight="700">{c.hex}</text>',
            f'<text x="{x + 4:.1f}" y="{y + bar_h + 46}" fill="#A8A29E" '
            f'font-size="12">{colour_name(c.rgb)} · {temperature(c.rgb)}</text>',
            f'<text x="{x + 4:.1f}" y="{y + bar_h + 64}" fill="#D97706" '
            f'font-size="13" font-weight="700">{c.share * 100:.1f}%</text>',
        ]
        x += w
    parts.append(
        f'<text x="30" y="{H - 18}" fill="#78716C" font-size="12">'
        f'Converged in {result.iterations} iterations · mean colour error '
        f'{result.mean_error(len(pixels)):.1f} RGB units · by Harish Kumar P</text>')
    parts.append("</svg>")
    return "\n".join(parts)


if __name__ == "__main__":
    svg = build_svg()
    with open("palette_chart.svg", "w", encoding="utf-8") as fh:
        fh.write(svg)
    print(f"palette_chart.svg written ({len(svg):,} bytes)")
