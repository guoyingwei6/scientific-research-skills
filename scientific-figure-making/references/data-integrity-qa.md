---
created: 2026-11-09
updated: 2026-12-22
---
# Data Integrity and Render QA

Absorbed from the ZZD academic skill 1.4.0 figure route (reviewed 2026-11-09) and selected proof/evidence verification practices from `JLSteenwyk/iris` (reviewed 2026-12-22). Load before writing plotting code and again before delivery.

---

## Data fidelity

- Every plotted value and statistic comes from real data or clearly labelled simulated data. Image generation never substitutes for data plots; never reconstruct precise values from image pixels.
- Fix the comparison, units, observation unit (individual vs. SNP vs. window), uncertainty definition, and the question the figure answers before choosing the layout.
- Show negative or inconsistent results that bear on the claim. Do not use different axis scales across panels to make an effect look larger.
- Shaded bands come only from an explicit SD, SE, or CI. Do not accept a plotting library's default band as uncertainty.
- Do not connect lines across missing observations. Show missing cells in heatmaps as a separate colour, never as zero.
- Use a diverging colormap only when a real centre value exists. Panels being compared share a normalization and colour scale, or the difference is stated.
- Bar lengths start at zero. For small differences in a narrow range, prefer point-and-interval plots over truncated bars; mark any necessary truncation.
- Radar plots: state each axis's original scale, direction, and normalization; polygon area is not evidence of overall superiority; do not fill missing values with zero or the mean.
- Example data, thresholds, model names, and statistics from demos or reference repos never enter the user's figure.

## Observational unit, pairing, and density fidelity

- Identify the independent biological/experimental unit separately from subsamples, SNPs, or windows (e.g., animal vs. SNP, population vs. individual) and report counts at both levels.
- Join paired, longitudinal, or multi-track tables strictly on explicit compound keys (e.g., `(sample_id, timepoint)` or `(chr, pos, ref, alt)`), never by incidental row order; audit unmatched and duplicated keys before plotting.
- When estimating an overall pooled proportion across unequal groups, sum numerators and denominators rather than taking an unweighted mean of fractions (use an unweighted mean only when the scientific target is explicitly an equal-weight group average); mark zero-denominator ratios as undefined.
- Keep **unmeasured**, **below detection**, **censored**, **true zero**, and **deliberately excluded** records visually distinct — never collapse missingness into zero.
- When resolving ties or overplotting (jitter, dodging, nested/split symbols, or density bins), never displace the quantitative coordinate without explicit documentation; reconcile visible multiplicities with eligible source counts.

## Input boundary checks in code

- Check array dimensions, category and series lengths, label order, missing-value policy, and error-bar shape before plotting.
- Do not let `zip()` silently truncate mismatched lists, and do not wrap plotting in broad `try/except` or invent default values that hide data problems. Fail with a message naming the missing column or mismatched length.
- Statistical estimates and tests are computed in the analysis layer; the plotting layer does not redefine them.

## Runtime hygiene

- In batch or headless runs, set a non-interactive backend before importing `pyplot`, and close figures when done.
- Confirm the requested font is actually installed and covers every character used (Greek letters, minus sign, CJK). Choose a covering fallback rather than letting glyphs drop silently.
- Keep style changes inside the current figure context (`plt.rc_context`) when other figures share the session.
- Write outputs to a new path; keep the script, data source, and processing parameters next to the figure.

## Blind-read, preflight, and source-verified QA

- Choose formats by use: SVG/PDF for editing and submission, PNG/TIFF for preview or journal raster requirements. DPI applies to raster output at the final physical size; it does not determine vector text quality.
- Editable SVG needs `svg.fonttype = 'none'`, then confirm real text objects exist in the file. For matplotlib PDF exports, set `pdf.fonttype = 42` (TrueType) so fonts embed cleanly instead of emitting Type 3 glyphs, then check PDF font embedding and absence of drawn Type 3 glyphs.
- **1. Blind first reading (before reading code or caption):** Open the rendered export at its actual placed width (mm). Record the comparison, unit, direction, denominator, and strongest exception visible on the page, plus any ambiguity. Order fixes by impact: `location -> plausible false reading -> observed evidence -> smallest repair -> retest`.
- **2. Independent source reconciliation:** Treat the exported figure and source tables as separate witnesses. Recompute key counts, denominators, group summaries, and error-bar definitions without importing the plotting script's transformation, and spot-check printed axis ticks and mark positions against raw records (including log transforms and reversed axes).
- **3. Print-width preflight & 5-view color proof (QA required; CLI helper optional):** Optionally run `scripts/figure_preflight.py <file.pdf|png> --journal <name> --width-mm <mm> --proof-out <proof.png>` (requires `numpy`, `Pillow >= 10.1`; PDF structural checks also require `pymupdf`) to measure **scaled** font sizes (`scale = placed_width_mm / native_width_mm`), stroke widths, font embedding, and suspected cross-line text overlaps on PDF inputs, and to generate a 5-view colour/CVD comparison sheet (Original, Grayscale, Protanopia, Deuteranopia, Tritanopia; raster inputs support the 5-view colour proof only). A script exiting with code 0 is not evidence the figure is correct; inspect the proof PNG and raw PDF directly.
- When composing multi-panel figures: vector panels stay vector with isolated IDs; raster panels are drawn at the target pixel size instead of being silently rescaled. A PNG composite is never described as editable.
- When rebuilding an image as PPTX, draw.io, or Illustrator, keep geometry, text, and scientific relations as native editable objects. Embedding a whole bitmap does not count as editable; report unsupported elements instead of rasterizing them silently.

## Reusable-script sanity checks (4 checks)

When a plotting script will be reused across datasets or revisions, run these checks in an isolated temp folder without modifying raw inputs:

1. **Row-order invariance:** Permute input rows (preserving keys and meaningful sequence columns) and confirm estimates, labels, and plotted identities stay identical.
2. **Key integrity failure:** Duplicate a unique key or drop a required parent key and confirm the script errors loudly instead of silently multiplying or dropping rows.
3. **Dynamic interpretation:** Verify titles, sample sizes, rankings, and highlighted callouts are derived from actual data rather than hard-coded strings that stay stale when data change.
4. **Extremes at placed width:** Test the longest plausible category/taxon label and extreme values at the narrowest target column width to catch clipping or axis collapse early.

## Related files

- [figure-contract.md](figure-contract.md) -- decide the claim before the chart
- [submission-checklist.md](submission-checklist.md) -- final journal checks
- [manuscript-and-schematics.md](manuscript-and-schematics.md) -- shared `style.json` and schematic constraints
- [../scripts/figure_preflight.py](../scripts/figure_preflight.py) -- physical-width preflight and 5-view CVD/grayscale proof
