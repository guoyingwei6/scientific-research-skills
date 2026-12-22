#!/usr/bin/env python3
"""Physical-width PDF preflight and 5-view grayscale/CVD proof generator.

Dependencies:
  - numpy, Pillow >= 10.1.0 (for 5-view proof sheet on PDF or raster inputs)
  - pymupdf >= 1.25.3 (additionally required for PDF inspection and rendering)
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import textwrap
from pathlib import Path
from statistics import median

import numpy as np
from PIL import Image, ImageDraw, ImageFont

PT_TO_MM = 25.4 / 72.0

# Working print targets (mm, pt). Always verify against the exact journal guide.
# Nature has no hard official minimum stroke; None skips hard stroke failure.
JOURNAL_PROFILES: dict[str, dict[str, float | None]] = {
    "general": {"max_height_mm": None, "min_pt": 7.0, "min_stroke_pt": 0.5},
    "nature":  {"max_height_mm": 170.0, "min_pt": 5.0, "min_stroke_pt": None},
    "science": {"max_height_mm": 230.0, "min_pt": 6.0, "min_stroke_pt": 0.5},
    "cell":    {"max_height_mm": 228.0, "min_pt": 6.0, "min_stroke_pt": 0.5},
    "plos":    {"max_height_mm": 222.3, "min_pt": 8.0, "min_stroke_pt": 0.5},
    "bmc":     {"max_height_mm": 225.0, "min_pt": 7.0, "min_stroke_pt": 0.5},
}

# Machado, Oliveira, and Fernandes (2009) severity=1.0 simulation matrices in linear RGB.
CVD_MATRICES: dict[str, np.ndarray] = {
    "Protanopia": np.array([
        [0.152286, 1.052583, -0.204868],
        [0.114503, 0.786281,  0.099216],
        [-0.003882, -0.048116, 1.051998],
    ], dtype=np.float32),
    "Deuteranopia": np.array([
        [0.367322, 0.860646, -0.227968],
        [0.280085, 0.672501,  0.047413],
        [-0.011820, 0.042940, 0.968881],
    ], dtype=np.float32),
    "Tritanopia": np.array([
        [1.255528, -0.076749, -0.178779],
        [-0.078411, 0.930809,  0.147602],
        [0.004733,  0.691367,  0.303900],
    ], dtype=np.float32),
}


def srgb_to_linear(rgb: np.ndarray) -> np.ndarray:
    return np.where(rgb <= 0.04045, rgb / 12.92, np.power((rgb + 0.055) / 1.055, 2.4))


def linear_to_srgb(lin: np.ndarray) -> np.ndarray:
    lin = np.clip(lin, 0.0, 1.0)
    return np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.power(lin, 1.0 / 2.4) - 0.055)


def simulate_views(rgb_u8: np.ndarray) -> dict[str, np.ndarray]:
    lin = srgb_to_linear(rgb_u8.astype(np.float32) / 255.0)
    gray_y = lin @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    views: dict[str, np.ndarray] = {
        "Original": rgb_u8,
        "Grayscale": np.rint(linear_to_srgb(np.repeat(gray_y[..., None], 3, axis=-1)) * 255.0).astype(np.uint8),
    }
    for name, mat in CVD_MATRICES.items():
        sim = linear_to_srgb(lin @ mat.T)
        views[name] = np.rint(sim * 255.0).astype(np.uint8)
    return views


def load_raster_on_white(path: Path) -> np.ndarray:
    img = Image.open(path).convert("RGBA")
    white = Image.new("RGBA", img.size, (255, 255, 255, 255))
    return np.asarray(Image.alpha_composite(white, img).convert("RGB"))


def _clean_font_name(name: str) -> str:
    return name.split("+")[-1]


def inspect_pdf(pdf_path: Path, profile_name: str, target_mm: float | None, dpi: int) -> tuple[dict, np.ndarray]:
    try:
        import pymupdf
    except ImportError:
        print("Error: PDF preflight requires PyMuPDF (`pip install 'pymupdf>=1.25.3'`).", file=sys.stderr)
        raise SystemExit(2)

    profile = JOURNAL_PROFILES[profile_name]
    doc = pymupdf.open(pdf_path)
    if doc.page_count < 1:
        raise ValueError(f"PDF has no pages: {pdf_path}")
    page = doc[0]
    native_w_mm = page.rect.width * PT_TO_MM
    native_h_mm = page.rect.height * PT_TO_MM
    placed_w_mm = float(target_mm if target_mm is not None else native_w_mm)
    scale = placed_w_mm / native_w_mm
    placed_h_mm = native_h_mm * scale

    issues: list[str] = []
    if doc.page_count > 1:
        issues.append(f"PDF has {doc.page_count} pages; inspected page 1 only.")
    if profile["max_height_mm"] is not None and placed_h_mm > profile["max_height_mm"]:
        hint = " (Extended Data allows 247 mm)" if profile_name == "nature" and placed_h_mm <= 247.0 else ""
        issues.append(
            f"Placed height {placed_h_mm:.1f} mm exceeds {profile_name} max {profile['max_height_mm']:.1f} mm{hint}."
        )

    # Identify visibly rendered fonts via texttrace (exclude render mode 3 invisible text and zero opacity)
    used_font_keys: set[str] = set()
    type3_used_names: set[str] = set()
    type3_resources: set[str] = set()
    font_resources: list[tuple[int, str, str]] = []
    for ref, _, kind, name, *_ in page.get_fonts():
        clean = _clean_font_name(name)
        font_resources.append((ref, kind, clean))
        if kind == "Type3":
            type3_resources.add(clean)

    for tspan in page.get_texttrace():
        if tspan.get("type") == 3 or float(tspan.get("opacity", 1.0)) <= 0.0:
            continue
        if not any(not chr(ch[0]).isspace() for ch in tspan.get("chars", [])):
            continue
        fname = _clean_font_name(str(tspan.get("font", "")))
        used_font_keys.add(fname)
        if str(tspan.get("font", "")).startswith("Type3") or fname in type3_resources:
            type3_used_names.add(fname)

    fonts_used: set[str] = set()
    unembedded_used: set[str] = set()
    for ref, kind, clean in font_resources:
        if clean not in used_font_keys:
            continue
        fonts_used.add(clean)
        if kind != "Type3" and (not ref or not doc.extract_font(ref)[3]):
            unembedded_used.add(clean)
    fonts_used.update(type3_used_names)

    if unembedded_used:
        issues.append(f"Unembedded used fonts: {', '.join(sorted(unembedded_used))}.")
    if type3_used_names:
        issues.append("Detected drawn Type 3 glyphs (set pdf.fonttype = 42 in matplotlib to embed live TrueType fonts).")

    # Scaled font sizes & cross-line bounding-box overlap check (skip alpha == 0)
    span_sizes_pt: list[float] = []
    small_samples: list[dict] = []
    boxes: list[tuple[tuple[int, int], pymupdf.Rect, str]] = []
    min_pt = float(profile["min_pt"])  # type: ignore[arg-type]
    for b_idx, block in enumerate(page.get_text("dict").get("blocks", [])):
        if block.get("type") != 0:
            continue
        for l_idx, line in enumerate(block.get("lines", [])):
            for span in line.get("spans", []):
                if span.get("alpha", 255) == 0:
                    continue
                text = span.get("text", "").strip()
                if not text:
                    continue
                scaled_pt = float(span["size"]) * scale
                span_sizes_pt.append(scaled_pt)
                if scaled_pt + 1e-3 < min_pt and len(small_samples) < 8:
                    small_samples.append({"text": text[:30], "scaled_pt": round(scaled_pt, 2)})
                rect = pymupdf.Rect(span["bbox"])
                if rect.width > 0 and rect.height > 0:
                    boxes.append(((b_idx, l_idx), rect, text[:24]))

    overlaps: list[dict] = []
    overlap_cap = 10
    boxes.sort(key=lambda item: item[1].x0)
    for i, (li, ri, ti) in enumerate(boxes):
        for j in range(i + 1, len(boxes)):
            lj, rj, tj = boxes[j]
            if rj.x0 >= ri.x1:
                break
            if li == lj:
                continue
            inter = ri & rj
            if inter.is_empty:
                continue
            denom = min(ri.width * ri.height, rj.width * rj.height)
            frac = (inter.width * inter.height) / denom if denom > 0 else 0.0
            if frac > 0.25 and len(overlaps) < overlap_cap:
                overlaps.append({"a": ti, "b": tj, "overlap_frac": round(frac, 2)})

    if not span_sizes_pt:
        issues.append("No extractable visible text found; font embedding, scaled pt, and overlap could not be verified.")
    elif small_samples:
        issues.append(f"Text below {profile_name} min {min_pt:.1f} pt at {placed_w_mm:.1f} mm width (min {min(span_sizes_pt):.2f} pt).")
    if overlaps:
        suffix = f"≥{overlap_cap}" if len(overlaps) >= overlap_cap else str(len(overlaps))
        issues.append(f"Detected {suffix} suspected overlapping cross-line text-box pair(s) (inspect visually).")

    # Scaled stroke widths (skip unstroked or fully transparent strokes; flag zero-width hairlines)
    strokes_pt: list[float] = []
    hairline_count = 0
    for d in page.get_drawings():
        if d.get("color") is None:
            continue
        if d.get("stroke_opacity") is not None and float(d["stroke_opacity"]) <= 0.0:
            continue
        raw_w = d.get("width")
        if raw_w is None:
            continue
        w = float(raw_w)
        if w == 0.0:
            hairline_count += 1
        elif w > 0.0:
            strokes_pt.append(w * scale)

    min_stroke_req = profile["min_stroke_pt"]
    min_stroke_pt = min(strokes_pt) if strokes_pt else None
    thin_count = sum(1 for w in strokes_pt if min_stroke_req is not None and w + 1e-3 < float(min_stroke_req))
    if thin_count:
        issues.append(f"{thin_count} stroke(s) thinner than {float(min_stroke_req):.2f} pt (min {min_stroke_pt:.3f} pt).")
    elif min_stroke_req is None and min_stroke_pt is not None and min_stroke_pt + 1e-3 < 0.5:
        issues.append(f"Note: min stroke {min_stroke_pt:.3f} pt (< 0.50 pt internal readability guide).")
    if hairline_count:
        issues.append(f"Detected {hairline_count} zero-width hairline stroke(s); verify print visibility.")

    # Render at target placed width & DPI
    zoom = (placed_w_mm / 25.4) * dpi / page.rect.width
    pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), colorspace=pymupdf.csRGB, alpha=False)
    rgb = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, 3).copy()
    doc.close()

    report = {
        "input": str(pdf_path),
        "kind": "pdf",
        "journal": profile_name,
        "native_size_mm": [round(native_w_mm, 2), round(native_h_mm, 2)],
        "placed_size_mm": [round(placed_w_mm, 2), round(placed_h_mm, 2)],
        "scale": round(scale, 4),
        "render_px": [int(rgb.shape[1]), int(rgb.shape[0])],
        "dpi": dpi,
        "fonts_used": sorted(fonts_used),
        "unembedded_fonts": sorted(unembedded_used),
        "type3_used": bool(type3_used_names),
        "font_pt_scaled": {
            "min": round(min(span_sizes_pt), 2) if span_sizes_pt else None,
            "median": round(median(span_sizes_pt), 2) if span_sizes_pt else None,
            "max": round(max(span_sizes_pt), 2) if span_sizes_pt else None,
            "below_min_samples": small_samples,
        },
        "stroke_pt_scaled": {
            "min": round(min_stroke_pt, 3) if min_stroke_pt is not None else None,
            "below_min_count": thin_count,
            "hairline_count": hairline_count,
        },
        "overlap_samples": overlaps,
        "overlap_capped": len(overlaps) >= overlap_cap,
        "issues": issues,
    }
    return report, rgb


def save_proof_sheet(views: dict[str, np.ndarray], report: dict, out_path: Path) -> None:
    first = next(iter(views.values()))
    ih, iw = first.shape[:2]
    max_panel_w = 900
    if iw > max_panel_w:
        nh = max(1, int(round(ih * max_panel_w / iw)))
        resized = {k: np.asarray(Image.fromarray(v).resize((max_panel_w, nh), Image.Resampling.LANCZOS)) for k, v in views.items()}
        nw = max_panel_w
    else:
        resized = views
        nw, nh = iw, ih

    pad, label_h, header_h = 20, 32, 48
    cw = max(nw, 440)
    ch = max(nh, 280) + label_h
    cols, rows = 3, 2
    canvas = Image.new("RGB", (pad + cols * (cw + pad), header_h + pad + rows * (ch + pad)), (248, 249, 250))
    draw = ImageDraw.Draw(canvas)
    font_title = ImageFont.load_default(size=20)
    font_label = ImageFont.load_default(size=16)
    font_body = ImageFont.load_default(size=13)

    title = f"Preflight: {Path(report['input']).name} | {report['journal']}"
    if report.get("placed_size_mm"):
        title += f" | {report['placed_size_mm'][0]} x {report['placed_size_mm'][1]} mm (scale {report['scale']:.2f}x)"
    draw.text((pad, 14), title, fill=(24, 24, 27), font=font_title)

    order = ["Original", "Grayscale", "Protanopia", "Deuteranopia", "Tritanopia"]
    for idx, name in enumerate(order):
        r, c = divmod(idx, cols)
        x0 = pad + c * (cw + pad)
        y0 = header_h + pad + r * (ch + pad)
        draw.rectangle([x0 - 1, y0 - 1, x0 + cw, y0 + ch], outline=(210, 214, 220), fill=(255, 255, 255))
        draw.text((x0 + 8, y0 + 7), name, fill=(39, 39, 42), font=font_label)
        px = x0 + (cw - nw) // 2
        py = y0 + label_h + (ch - label_h - nh) // 2
        canvas.paste(Image.fromarray(resized[name]), (px, py))

    # 6th cell: wrapped summary card
    x0 = pad + 2 * (cw + pad)
    y0 = header_h + pad + 1 * (ch + pad)
    draw.rectangle([x0 - 1, y0 - 1, x0 + cw, y0 + ch], outline=(210, 214, 220), fill=(255, 255, 255))
    draw.text((x0 + 12, y0 + 10), "Summary", fill=(24, 24, 27), font=font_label)

    wrap_chars = max(36, (cw - 24) // 7)
    raw_lines: list[str] = []
    if report["kind"] == "pdf":
        fp = report["font_pt_scaled"]
        sp = report["stroke_pt_scaled"]
        raw_lines.append(f"Used fonts: {', '.join(report['fonts_used'][:4]) or '(none)'}")
        raw_lines.append(f"Scaled font (pt): min={fp['min']} med={fp['median']} max={fp['max']}")
        raw_lines.append(f"Min stroke (pt): {sp['min']} (below: {sp['below_min_count']}, hairline: {sp['hairline_count']})")
        ov = f">={len(report['overlap_samples'])}" if report["overlap_capped"] else str(len(report["overlap_samples"]))
        raw_lines.append(f"Suspected text overlaps: {ov}")
    else:
        raw_lines.append(f"Raster size (px): {report['render_px'][0]} x {report['render_px'][1]}")
        raw_lines.append("Vector font/stroke checks skipped (raster input).")
    if report["issues"]:
        raw_lines.append("Findings:")
        for item in report["issues"][:5]:
            raw_lines.append(f"- {item}")
    else:
        raw_lines.append("No automated PDF issues flagged.")
    raw_lines.append("Colour/CVD comparison only; verify type and strokes in raw PDF.")

    cy = y0 + 38
    max_y = y0 + ch - 18
    for ln in raw_lines:
        for seg in textwrap.wrap(ln, width=wrap_chars) or [""]:
            if cy > max_y:
                break
            draw.text((x0 + 12, cy), seg, fill=(63, 63, 70), font=font_body)
            cy += 18

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path, format="PNG")


def positive_float(val: str) -> float:
    n = float(val)
    if not math.isfinite(n) or n <= 0:
        raise argparse.ArgumentTypeError("expected a positive finite number")
    return n


def positive_int(val: str) -> int:
    n = int(val)
    if n <= 0:
        raise argparse.ArgumentTypeError("expected a positive integer")
    return n


def main() -> int:
    parser = argparse.ArgumentParser(description="Physical-width PDF preflight and 5-view CVD/grayscale proof sheet.")
    parser.add_argument("input", type=Path, help="Path to a figure PDF, PNG, or TIFF file.")
    parser.add_argument("--journal", choices=sorted(JOURNAL_PROFILES), default="general")
    parser.add_argument("--width-mm", type=positive_float, default=None, help="Target placed width in mm (default: native PDF width).")
    parser.add_argument("--dpi", type=positive_int, default=200, help="Rasterization DPI for PDF proof (default: 200).")
    parser.add_argument("--proof-out", type=Path, default=None, help="Output PNG path for the 5-view proof sheet.")
    parser.add_argument("--json", action="store_true", help="Emit JSON report to stdout.")
    args = parser.parse_args()

    if not args.input.is_file():
        print(f"Error: input file not found: {args.input}", file=sys.stderr)
        return 2
    if args.proof_out is not None and args.proof_out.resolve() == args.input.resolve():
        print("Error: --proof-out must not overwrite the input file.", file=sys.stderr)
        return 2

    suffix = args.input.suffix.lower()
    if suffix == ".pdf":
        report, rgb = inspect_pdf(args.input, args.journal, args.width_mm, args.dpi)
    elif suffix in {".png", ".tif", ".tiff", ".jpg", ".jpeg"}:
        rgb = load_raster_on_white(args.input)
        report = {
            "input": str(args.input),
            "kind": "raster",
            "journal": args.journal,
            "render_px": [int(rgb.shape[1]), int(rgb.shape[0])],
            "issues": ["Raster input: font embedding, scaled pt, stroke width, and overlap checks require PDF."],
        }
    else:
        print(f"Error: unsupported extension {suffix!r}; expected PDF/PNG/TIFF/JPG.", file=sys.stderr)
        return 2

    if args.proof_out is not None:
        save_proof_sheet(simulate_views(rgb), report, args.proof_out)
        report["proof_sheet"] = str(args.proof_out)

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"Preflight: {report['input']} ({report['kind']}, profile={report['journal']})")
        if report["kind"] == "pdf":
            print(f"  Placed: {report['placed_size_mm'][0]} x {report['placed_size_mm'][1]} mm (scale {report['scale']:.3f}x)")
            fp = report["font_pt_scaled"]
            print(f"  Scaled font (pt): min={fp['min']}, median={fp['median']}, max={fp['max']}")
            sp = report["stroke_pt_scaled"]
            print(f"  Scaled min stroke (pt): {sp['min']} (below limit: {sp['below_min_count']}, hairlines: {sp['hairline_count']})")
            print(f"  Used fonts: {', '.join(report['fonts_used']) or '(none)'}")
        if args.proof_out:
            print(f"  Proof sheet: {args.proof_out}")
        for issue in report["issues"]:
            print(f"  [CHECK] {issue}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
