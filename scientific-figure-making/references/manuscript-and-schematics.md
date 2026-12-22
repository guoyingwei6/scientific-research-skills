---
created: 2026-12-22
updated: 2026-12-22
---
# Manuscript-Wide `style.json` & Evidence-Bound Schematics

Absorbed and condensed from `JLSteenwyk/iris` (`figure-series`, `learn-figure-style`, `integrate-evidence`, `graphical-abstract`); requires no specialized plotting-library dependency (R JSON loading uses `jsonlite`).

---

## 1. Manuscript-Wide Shared `style.json`

For any paper with multiple main and supplementary figures sharing the same breeds, populations, treatments, or metrics, stop copying colour dicts across scripts. Put one version-controlled `style.json` in the project directory (e.g., `figures/style.json`) and load it from every plotting script.

### Minimal schema

```json
{
  "journal": {
    "name": "nature",
    "single_col_mm": 89,
    "double_col_mm": 183
  },
  "entities": {
    "taurine_eu": { "label": "European taurine", "color": "#0072B2", "marker": "o", "linestyle": "-", "order": 1 },
    "taurine_ea": { "label": "East Asian taurine", "color": "#E69F00", "marker": "s", "linestyle": "--", "order": 2 },
    "indicine":   { "label": "Indicine", "color": "#CC79A7", "marker": "^", "linestyle": ":", "order": 3 },
    "outgroup":   { "label": "Outgroup", "color": "#999999", "marker": "D", "linestyle": "-.", "order": 4 }
  },
  "measures": {
    "fst": { "label": "FST", "unit": "", "limits": [0.0, 0.5], "midpoint": null },
    "xpehh": { "label": "XP-EHH", "unit": "z-score", "limits": [-5.0, 5.0], "midpoint": 0.0 }
  }
}
```

### Design rules

- **Separate meaning from appearance:** Key entities by stable IDs (`taurine_eu`, not `group1` or legend row index). Keep separate keys for a raw level versus a difference, ratio, log-transform, or model prediction.
- **Lock redundant channels together:** Bind colour, marker shape, line style, label capitalization, and display order in one record so grayscale and CVD legibility stay consistent across figures.
- **Single source for corrections:** When a reviewer asks to change a breed colour or axis limit, edit `style.json` once and rerun affected figures. Never encode data exclusions or threshold shifts inside `style.json`.

### Minimal loaders

**Python:**
```python
import json
from pathlib import Path

STYLE = json.loads(Path("figures/style.json").read_text(encoding="utf-8"))
ordered_keys = sorted(STYLE["entities"], key=lambda k: STYLE["entities"][k]["order"])
COLOR_MAP = {k: STYLE["entities"][k]["color"] for k in ordered_keys}
MARKER_MAP = {k: STYLE["entities"][k]["marker"] for k in ordered_keys}
```

**R:**
```r
library(jsonlite)
style <- fromJSON("figures/style.json")
entity_keys <- names(style$entities)[order(sapply(style$entities, `[[`, "order"))]
color_map <- setNames(sapply(style$entities[entity_keys], `[[`, "color"), entity_keys)
```

---

## 2. Evidence-Bound Schematics & Graphical Abstracts

Use this section when a schematic, study-design diagram, landmark drawing, or graphical abstract is **paired directly with data or a manuscript's central finding** (standalone marketing infographics and Illustrator/Figma-first art remain out of scope).

### Four hard rules

1. **Hide-the-drawing test:** Cover the schematic and read only the data panels. State the concrete reading cue or spatial link the drawing enables (e.g., mapping measured trait landmarks, sampling locations, or exon boundaries to the plot beside it). If nothing is lost when hidden, remove or shrink the schematic.
2. **No causal arrows on correlations:** Decorative left-to-right arrows turn observational associations or candidate hypotheses into implied causation. Reserve solid directional arrows strictly for verified causal steps or explicit computational pipelines. For unverified mechanisms or competing hypotheses, use **dashed connectors**, **parallel adjacency**, and place the empirical test result directly next to the uncertain step.
3. **Separate measured geometry from schematic outlines:** Keep true coordinates, scale bars, gene models, and reference tracks anchored to real units and genome builds; mark simplified contours or illustrative icons explicitly as schematic (and label magnified insets with their own scale).
4. **Thumbnail survival for graphical abstracts:** A graphical abstract carries **one defensible central sentence** plus its decisive comparison or caveat — legible at small thumbnail size. Pair matched baselines when comparing two regimes (e.g., pooled vs. stratified), avoid dense paragraph text, and confirm the target journal's policy on AI-generated imagery before submission.

### Recurring correspondence patterns

| Pairing | Composition | Guardrail |
|---|---|---|
| Anatomy / phenotype to measurement | Bracket the exact landmarks and repeat the trait name + unit on the adjacent plot | Derive displayed metrics from raw records, never schematic pixels |
| Sequence / locus to selection signal | Share one genomic axis and align gene models, peaks, and LD/track boundaries | State genome build, coordinates, and strand explicitly |
| Rival mechanisms | One row per hypothesis on a shared quantitative axis with observations and predictions | Show the condition that separates the rivals, including negative results |
