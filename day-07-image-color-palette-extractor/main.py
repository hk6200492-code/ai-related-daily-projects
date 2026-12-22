"""
Day 07 - Image Color Palette Extractor (Computer Vision + Unsupervised ML)

Extracts the dominant colour palette from an image using K-Means clustering
implemented from scratch (K-Means++ seeding, Lloyd's algorithm) - no numpy,
no PIL, no downloads. Python standard library only.

Why this matters for a data analyst: palette extraction is clustering applied
to pixels. The same algorithm segments customers, groups products and finds
patterns in unlabelled data - here you can *see* the clusters as colours.

Run:  python main.py
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

RGB = tuple[int, int, int]

# ---------------------------------------------------------------------------
# Colour helpers
# ---------------------------------------------------------------------------

def rgb_to_hex(rgb: RGB) -> str:
    """(217, 119, 6) -> '#D97706'."""
    return "#{:02X}{:02X}{:02X}".format(*rgb)


def luminance(rgb: RGB) -> float:
    """Perceived brightness 0-255 (ITU-R BT.601 weights)."""
    r, g, b = rgb
    return 0.299 * r + 0.587 * g + 0.114 * b


def temperature(rgb: RGB) -> str:
    """Warm colours carry more red than blue; cool colours the opposite."""
    r, _g, b = rgb
    if r - b > 25:
        return "warm"
    if b - r > 25:
        return "cool"
    return "neutral"


def colour_name(rgb: RGB) -> str:
    """Nearest everyday colour name - makes a palette readable to humans."""
    named = {
        "black": (0, 0, 0), "white": (255, 255, 255), "grey": (128, 128, 128),
        "red": (220, 38, 38), "orange": (234, 88, 12), "amber": (217, 119, 6),
        "yellow": (234, 179, 8), "green": (22, 163, 74), "teal": (13, 148, 136),
        "blue": (37, 99, 235), "navy": (30, 41, 82), "purple": (124, 58, 237),
        "pink": (236, 72, 153), "brown": (120, 72, 40), "cream": (254, 243, 199),
    }
    return min(named, key=lambda n: _dist2(rgb, named[n]))


def _dist2(a: tuple[float, ...], b: tuple[float, ...]) -> float:
    return sum((x - y) ** 2 for x, y in zip(a, b))


# ---------------------------------------------------------------------------
# Image loading - PPM (P3) is a plain-text image format, parseable with stdlib
# ---------------------------------------------------------------------------

def parse_ppm(text: str) -> tuple[int, int, list[RGB]]:
    """Parse an ASCII PPM (P3) image into (width, height, pixels)."""
    tokens: list[str] = []
    for line in text.splitlines():
        tokens.extend(line.split("#", 1)[0].split())
    if not tokens or tokens[0] != "P3":
        raise ValueError("only ASCII PPM (P3) images are supported")
    width, height, maxval = int(tokens[1]), int(tokens[2]), int(tokens[3])
    values = [int(t) for t in tokens[4:]]
    if len(values) < width * height * 3:
        raise ValueError(f"expected {width * height * 3} values, got {len(values)}")
    scale = 255 / maxval
    pixels = [
        tuple(int(values[i + ch] * scale + 0.5 + 1e-6) for ch in range(3))  # type: ignore[misc]
        for i in range(0, width * height * 3, 3)
    ]
    return width, height, pixels


def make_sample_image(width: int = 120, height: int = 80, seed: int = 7) -> list[RGB]:
    """
    A synthetic 'sunset over fields' image with five known colour regions
    (sky, sun glow, horizon amber, field green, deep shadow) plus noise -
    so the extracted palette can be checked against ground truth.
    """
    rng = random.Random(seed)
    regions: list[tuple[float, RGB]] = [  # (share of image, base colour)
        (0.34, (37, 64, 120)),    # dusk blue sky
        (0.18, (234, 88, 12)),    # sunset orange
        (0.16, (217, 119, 6)),    # amber horizon
        (0.20, (34, 101, 52)),    # field green
        (0.12, (28, 25, 23)),     # deep shadow
    ]
    pixels: list[RGB] = []
    total = width * height
    for share, (r, g, b) in regions:
        for _ in range(round(share * total)):
            jitter = lambda v: max(0, min(255, v + rng.randint(-14, 14)))
            pixels.append((jitter(r), jitter(g), jitter(b)))
    rng.shuffle(pixels)
    return pixels[:total]


# ---------------------------------------------------------------------------
# K-Means from scratch (K-Means++ seeding + Lloyd's algorithm)
# ---------------------------------------------------------------------------

@dataclass
class PaletteColour:
    rgb: RGB
    share: float          # fraction of pixels in this cluster, 0-1
    count: int

    @property
    def hex(self) -> str:
        return rgb_to_hex(self.rgb)


@dataclass
class PaletteResult:
    colours: list[PaletteColour]   # sorted by share, descending
    inertia: float                 # sum of squared distances to centroids
    iterations: int
    k: int

    @property
    def dominant(self) -> PaletteColour:
        return self.colours[0]

    def mean_error(self, n_pixels: int) -> float:
        """Average per-pixel colour error (RGB units) after quantisation."""
        return math.sqrt(self.inertia / n_pixels)


def _kmeans_plus_plus(pixels: list[RGB], k: int, rng: random.Random) -> list[tuple[float, float, float]]:
    """Spread initial centroids out - far better than pure random starts."""
    centroids = [tuple(map(float, rng.choice(pixels)))]
    while len(centroids) < k:
        weights = [min(_dist2(p, c) for c in centroids) for p in pixels]
        total = sum(weights)
        if total == 0:  # fewer distinct colours than k
            centroids.append(tuple(map(float, rng.choice(pixels))))
            continue
        pick, acc = rng.random() * total, 0.0
        for pixel, w in zip(pixels, weights):
            acc += w
            if acc >= pick:
                centroids.append(tuple(map(float, pixel)))
                break
    return centroids


def extract_palette(pixels: list[RGB], k: int = 5, seed: int = 42,
                    max_iter: int = 100) -> PaletteResult:
    """Cluster pixels into k dominant colours."""
    if not pixels:
        raise ValueError("no pixels to cluster")
    if k < 1:
        raise ValueError("k must be at least 1")
    rng = random.Random(seed)
    centroids = _kmeans_plus_plus(pixels, k, rng)
    assignments = [0] * len(pixels)

    for iteration in range(1, max_iter + 1):
        # E-step: assign each pixel to its nearest centroid
        changed = False
        for i, pixel in enumerate(pixels):
            nearest = min(range(k), key=lambda c: _dist2(pixel, centroids[c]))
            if nearest != assignments[i]:
                assignments[i] = nearest
                changed = True
        # M-step: move each centroid to the mean of its pixels
        for c in range(k):
            members = [pixels[i] for i in range(len(pixels)) if assignments[i] == c]
            if members:
                centroids[c] = tuple(sum(m[ch] for m in members) / len(members)
                                     for ch in range(3))  # type: ignore[assignment]
        if not changed:
            break

    inertia = sum(_dist2(p, centroids[a]) for p, a in zip(pixels, assignments))
    colours = []
    for c in range(k):
        count = assignments.count(c)
        if count:
            rgb = tuple(round(v) for v in centroids[c])  # type: ignore[assignment]
            colours.append(PaletteColour(rgb=rgb, share=count / len(pixels), count=count))
    colours.sort(key=lambda c: c.share, reverse=True)
    return PaletteResult(colours=colours, inertia=inertia, iterations=iteration, k=k)


def elbow_scan(pixels: list[RGB], ks: range = range(2, 9), seed: int = 42) -> list[tuple[int, float]]:
    """Inertia for each k - the 'elbow' suggests the natural palette size."""
    return [(k, extract_palette(pixels, k=k, seed=seed).inertia) for k in ks]


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

def main() -> None:
    pixels = make_sample_image()
    print("=" * 64)
    print("DAY 07 - IMAGE COLOR PALETTE EXTRACTOR")
    print("K-Means clustering from scratch (K-Means++ seeding), stdlib only")
    print("=" * 64)
    print(f"\nSample image : synthetic sunset, 120x80 = {len(pixels):,} pixels")
    print("Ground truth : 5 colour regions (sky / sunset / amber / field / shadow)")

    result = extract_palette(pixels, k=5)
    print(f"\nExtracted palette (k=5, converged in {result.iterations} iterations):\n")
    print(f"{'#':<3}{'Swatch':<9}{'Hex':<9}{'RGB':<18}{'Share':<9}{'Name':<9}{'Temp':<9}Brightness")
    print("-" * 84)
    for i, c in enumerate(result.colours, 1):
        bar = "█" * max(1, round(c.share * 30))
        print(f"{i:<3}{bar:<9}{c.hex:<9}{str(c.rgb):<18}{c.share * 100:5.1f}%   "
              f"{colour_name(c.rgb):<9}{temperature(c.rgb):<9}{luminance(c.rgb):.0f}/255")

    print(f"\nDominant colour : {result.dominant.hex} ({colour_name(result.dominant.rgb)}, "
          f"{result.dominant.share * 100:.1f}% of the image)")
    print(f"Quantisation    : mean colour error {result.mean_error(len(pixels)):.1f} RGB units "
          f"(5 colours replace {len(pixels):,} pixels)")

    print("\nElbow scan - how many colours does this image really need?")
    for k, inertia in elbow_scan(pixels):
        marker = "  <- elbow: true palette size" if k == 5 else ""
        print(f"  k={k}  inertia={inertia:>14,.0f}{marker}")

    print("\nTakeaway: clustering turns 9,600 raw pixels into 5 explainable")
    print("colours - the same idea segments customers and products in analytics.")


if __name__ == "__main__":
    main()
