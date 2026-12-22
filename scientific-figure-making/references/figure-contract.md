---
created: 2026-05-28 17:27
updated: 2026-12-22
---
# Figure Contract

A figure contract is filled before writing any code. It forces the scientific logic to precede the visual logic.
Adapted from Nature-figure practice.

---

## Contract Template

```
Core conclusion (one sentence):
  _______________________________________________

Competing reading to rule out (strongest plausible misreading):
  _______________________________________________

Evidence hierarchy:
  Primary panel (must show):   ________________
  Supporting panels:           ________________
  Panels to cut if space limited: ____________

Chart type (chosen after 1 & 2, not before):
  _______________________________________________

Backend:
  [ ] Python / matplotlib    [ ] R (see r-backend.md)

Statistics to display:
  Independent unit: ____________  (e.g., individual / breed / tank)
  Error bars:       ____________  (SD / SE / 95% CI?)
  Significance:     ____________  (p-value / FDR / BF?)
  Effect size:      ____________  (optional but preferred)

Export constraints:
  Journal:                _______________
  Target placed width mm: _______________  (e.g., Nature 89 / 183 mm)
  Required DPI:           _______________  (default: 300)
  Format:                 _______________  (PDF+PNG / SVG+PNG)
  Shared style.json:      [ ] Yes (path: ________)  [ ] Single figure
  Max panels:             _______________
  Editable text needed:   [ ] Yes  [ ] No
```

### Journal column widths & print targets (mm -> inches)

These are working targets; always check the exact journal's latest author guide or editor instructions first.

| Journal | Widths (mm) | Max height | Body type (placed) | Panel letters | Min stroke |
|---------|-------------|------------|--------------------|---------------|------------|
| **Nature** / Nature sub-journals | 89 or 183 | 170 mm (Extended Data: 247 mm) | 5–7 pt | lowercase bold **a b c**, 8 pt | -- (internal guide: ≥ 0.5 pt) |
| **Science** | 57, 121, or 184 | 230 mm | 6–9 pt (target ~7 pt) | uppercase **A B C**, 10 pt | ≥ 0.5 pt |
| **Cell** (confirm with editor) | 85, 114, or 174 | 228 mm | 6–8 pt | uppercase **A B C**, 8 pt | ≥ 0.5 pt |
| **PLOS ONE / PLOS Genetics** | 66.8–190.5 (TIFF/EPS) | 222.3 mm | 8–12 pt | bold **A B C** | ≥ 0.5 pt |
| **BMC Genomics / Genome Biol.** | 85 or 170 | 225 mm | 7–10 pt | bold **a b c** | ≥ 0.5 pt |

```python
mm_to_in = lambda mm: mm / 25.4
# Nature single-column: figsize=(mm_to_in(89), mm_to_in(70))
# Nature double-column: figsize=(mm_to_in(183), mm_to_in(120))
```

---

## Why this order matters

Choosing the chart type first leads to figures where the visual drives the story instead of the data. Reviewers notice when a figure is built around a plot type ("we used a heatmap") rather than a conclusion ("FST between Mongolian cattle and Indicus is highest at chromosome 14").

The contract locks in the conclusion first, so every downstream decision (panel order, axis orientation, colour assignment, annotation) serves that sentence.

---

## Pop-gen examples

### Example 1 -- PCA + admixture figure

```
Core conclusion:
  Mongolian cattle cluster distinctly from South China Indicus breeds,
  with intermediate individuals showing Taurine-Indicine admixture.

Evidence hierarchy:
  Primary:    PCA scatter (PC1 separates Taurine vs. Indicine)
  Supporting: Admixture bar (K=3, shows intermediate ancestry)
  Cut if space: PC3 vs PC4 panel

Chart type:
  Panel A -- scatter (PCA); Panel B -- stacked bar (admixture)

Backend: Python (matplotlib)

Statistics:
  Error bars: N/A
  Significance: N/A
  Label PC axes with explained variance %

Export: PDF + PNG, 300 DPI, Nature Communications style
```

---

### Example 2 -- Selection signal summary

```
Core conclusion:
  XP-EHH and FST jointly identify a 200-kb sweep region on BTA14
  harbouring PLAG1 as a candidate for body size in Mongolian cattle.

Evidence hierarchy:
  Primary:    Regional XP-EHH plot (BTA14, 25-26 Mb)
  Supporting: FST regional overlay; gene annotation track
  Cut if space: Genome-wide Manhattan (move to supplementary)

Chart type:
  Panel A -- genome-wide Manhattan (supplementary candidate)
  Panel B -- regional XP-EHH + FST dual-track
  Panel C -- gene model track

Backend: Python (matplotlib) for A+B; consider R (gggenes) for C

Statistics:
  XP-EHH threshold: top 1% empirical
  FST threshold: top 5% empirical
  Highlight: PLAG1 gene body only

Export: PDF + PNG, 300 DPI, editable SVG for panel B
```

---

## Contract vs. no contract (red flag check)

| Symptom | Diagnosis |
|---|---|
| User says "画个PCA" with no further context | No contract -- ask for core conclusion before any code |
| Colour assignment is arbitrary | Contract not filled -- no qualitative group list |
| Four panels but only one has a clear message | Evidence hierarchy not defined -- cut redundant panels |
| Chart type changed three times during revision | Contract filled too late -- chart type derived from aesthetics not logic |
| Reviewer says "Fig 2 is confusing" | Panel order violates evidence hierarchy -- primary evidence lacks top visual priority (a minimal framing schematic may precede it) |

---

## Structurally distinct prototypes (for complex figures)

When a complex multi-panel figure warrants comparing candidate designs before finalizing, **changing palette, whitespace, or panel letters alone does not count as a distinct option**. Keep the input records, claim, controls, and target width identical, and vary the **reading order or primary comparison axis** across candidates:

| Route | Opening view | Visual link | Main risk to inspect |
|---|---|---|---|
| **Evidence-first** | Decisive quantitative contrast (including negative results) | Compact schematic or locus context tucked beside it | Reader may need an extra lookup to trace a specimen |
| **Mechanism-first** | Minimal hypothesis, assay, or sequence frame | Align measured states beneath each step | Proposed arrows can look observed unless explicitly dashed/labelled |
| **Integrated** | One entity, locus, or hypothesis per row | Drawing + data + denominator + exception share a row | Repeated graphics can crowd quantitative differences |

---

## Related files

- [SKILL.md](../SKILL.md)
- [design-theory.md](design-theory.md) -- palette policy and layout rules
- [api.md](api.md) -- POPGEN_PALETTE colour assignments
- [common-patterns.md](common-patterns.md) -- PCA, admixture, Manhattan code patterns
- [manuscript-and-schematics.md](manuscript-and-schematics.md) -- shared `style.json`, evidence-bound schematics, and graphical abstracts
