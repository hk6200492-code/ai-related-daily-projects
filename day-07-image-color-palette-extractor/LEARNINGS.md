# Day 07 — Learnings

## What I built
An image colour palette extractor: K-Means clustering (K-Means++ seeding +
Lloyd's algorithm) implemented from scratch in pure Python, plus a PPM image
parser, elbow-method k selection, and human-readable colour labels.

## Key learnings
- **Pixels are just data points.** An image is points in 3D RGB space, so
  unsupervised ML applies directly — the same K-Means that segments customers
  extracts a colour palette. Seeing clusters as colours makes the algorithm
  intuitive in a way tables never do.
- **Initialisation decides quality.** K-Means++ distance-weighted seeding
  spread the starting centroids across colour regions, so the run converged
  in 3 iterations and recovered all 5 ground-truth colours exactly.
- **Choosing k needs evidence, not vibes.** The elbow scan showed inertia
  collapsing until k=5 (17.7M → 1.97M) then flattening — matching the true
  number of regions in the sample image.
- **Ground truth makes ML verifiable.** Building the sample image from known
  regions turned "looks right" into measurable recovery: exact hex values,
  exact shares, mean error 14.3 ≈ the injected noise level.
- **Float rounding bites.** `50 * 2.55` is 127.4999… in binary floating point,
  so naive rounding gave 127 instead of 128 — caught by a unit test, fixed
  with half-up rounding plus an epsilon.

## Next
Day 08 rotates to recommendation systems (cosine similarity).
