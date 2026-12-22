<div align="center">

# Day 07 — Image Color Palette Extractor

### Dominant colours from any image — K-Means clustering built from scratch

**By [Harish Kumar P](https://github.com/hk6200492-code)** · Final-year CSE (Big Data Analytics), SRM Institute of Science and Technology, Tiruchirappalli · Aspiring Data Analyst

![Python](https://img.shields.io/badge/Python-3_Stdlib_Only-3776AB?style=flat-square&logo=python&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-18%2F18_Passing-success?style=flat-square)
![Theme](https://img.shields.io/badge/Theme-Computer_Vision_%2B_Unsupervised_ML-D97706?style=flat-square)
![Recovery](https://img.shields.io/badge/Ground_Truth-5%2F5_Colours_Recovered-brightgreen?style=flat-square)

</div>

---

## The Problem

Designers, brand teams and e-commerce platforms constantly ask one question
about an image: **"What are its main colours, and how much of each?"** A photo
has millions of pixels with millions of slightly different colours — the
answer is a *clustering* problem. Group similar pixels, report each group's
centre and share. That is exactly what K-Means does, and it is the same
algorithm that segments customers and groups products in data analytics —
here you can literally **see** the clusters.

## The Solution

A zero-install palette extractor with the full algorithm written by hand:

| Component | What it does |
|---|---|
| `extract_palette` | K-Means from scratch: **K-Means++ seeding** + Lloyd's algorithm (assign → recompute means → repeat until stable) |
| `parse_ppm` | Reads real ASCII PPM (P3) images with the standard library — comments, max-value scaling, truncation checks |
| `make_sample_image` | Synthetic 120×80 sunset with **5 known ground-truth regions** + noise, so accuracy is measurable, not assumed |
| `elbow_scan` | Inertia for k = 2…8 — finds how many colours the image *really* needs |
| Colour intelligence | Every palette colour gets a hex code, everyday name, warm/cool temperature and perceived brightness |

## Verified Results (real run, reproducible)

The sample image was built from five true colours. The extractor recovered
**all five exactly**, with shares matching ground truth to the decimal:

| # | Hex | RGB | Share | Name | Temperature | Brightness |
|---|---|---|---|---|---|---|
| 1 | `#254078` | (37, 64, 120) | **34.0%** | navy | cool | 62/255 |
| 2 | `#226534` | (34, 101, 52) | **20.0%** | green | neutral | 75/255 |
| 3 | `#EA580C` | (234, 88, 12) | **18.0%** | orange | warm | 123/255 |
| 4 | `#D97707` | (217, 119, 7) | **16.0%** | amber | warm | 136/255 |
| 5 | `#1C1917` | (28, 25, 23) | **12.0%** | black | neutral | 26/255 |

- **Converged in 3 iterations** — K-Means++ seeding starts centroids far apart,
  so Lloyd's algorithm barely has to move them
- **Mean colour error 14.3 RGB units** — 5 colours replace 9,600 pixels
  (that error is almost exactly the ±14 noise injected into the sample)
- **18/18 unit tests pass** (`python -m unittest test_palette_extractor -v`)

![Extracted palette](palette_chart.svg)

## The Elbow Method — Choosing k Honestly

| k | Inertia | Reading |
|---|---|---|
| 2 | 17,719,290 | Two colours cannot describe a sunset |
| 3 | 16,684,825 | Still merging distinct regions |
| 4 | 6,747,907 | Getting closer |
| **5** | **1,965,578** | **Elbow — the true palette size** |
| 6 | 1,864,431 | Barely improves: extra colour is splitting noise |
| 7 | 1,688,190 | Diminishing returns |
| 8 | 1,628,963 | Diminishing returns |

Inertia collapses up to k=5, then flattens — the elbow correctly identifies
the five real regions without being told. This is how an analyst justifies a
cluster count instead of guessing it.

## How It Works

```mermaid
flowchart LR
    A[Image pixels<br/>RGB points in 3D] --> B[K-Means++ seeding<br/>spread-out starting centroids]
    B --> C[Assign each pixel<br/>to nearest centroid]
    C --> D[Move centroid to<br/>mean of its pixels]
    D -->|repeat until<br/>no pixel switches| C
    D --> E[Palette: hex, share,<br/>name, temperature]
```

1. **K-Means++ seeding** — first centroid random, each next one chosen with
   probability proportional to squared distance from existing centroids.
   This avoids the classic K-Means failure of two centroids starting in the
   same colour region.
2. **Lloyd's algorithm** — alternate assignment and mean-recomputation until
   no pixel changes cluster (convergence is guaranteed: inertia only falls).
3. **Reporting** — centroids become palette colours; cluster sizes become
   shares; luminance and red-vs-blue balance add human-readable labels.

## Run It

```bash
cd day-07-image-color-palette-extractor
python main.py                              # palette + elbow scan
python -m unittest test_palette_extractor -v
python chart.py                             # regenerate palette_chart.svg
```

No installs, no API keys, no downloads. Fixed seeds make every number above
reproduce exactly on any machine. To use a real image, convert it to ASCII
PPM (P3) and pass the text to `parse_ppm`, then `extract_palette(pixels, k=5)`.

## Interview Talking Points

- **Why K-Means++ over random init?** Random centroids can land in the same
  region and waste a cluster; distance-weighted seeding spreads them, which
  is why this converged in 3 iterations with exact ground-truth recovery.
- **How do you choose k?** Elbow method on inertia — and here it provably
  finds the true 5, because the sample has known ground truth.
- **Where else does this apply?** Customer segmentation, product grouping,
  anomaly detection — any unlabelled data where "find the natural groups"
  is the question. Pixels are just points in 3D, like customers in feature space.
- **Limitations:** Euclidean distance in RGB is not perceptually uniform
  (LAB colour space would be better), and K-Means assumes roughly spherical
  clusters of similar size.

## Future Scope

- LAB colour space for perceptually accurate distances
- PNG/JPEG input via Pillow, median-cut quantisation comparison
- Palette-to-design-token export (CSS variables / Tailwind config)

---

*Day 07 of a 30-day challenge — one working, tested AI project every day.
[← Back to all projects](../README.md)*
