"""Batch-export finished photos to channel-ready sizes (web / social / print).

DRAFT v0.1 -- presets and naming are starting points for Marcos to dial in.

Runs on a folder of FINISHED, developed exports (JPEG/TIFF/PNG from Lightroom),
NOT on RAW files -- deliverables should use the graded image, not the embedded
RAW preview. For each chosen preset it resizes (and center-crops where the
channel needs a fixed shape), optionally stamps a watermark, renames for the
web, and writes into <INPUT>/_deliverables/<preset>/.

Pillow only -- no exiftool, no Adobe. Originals are never modified.

    python3 export_deliverables.py "<INPUT>" --preset web_full ig_portrait --prefix smith-wedding
    py       export_deliverables.py "<INPUT>" --preset web_full ig_portrait --prefix smith-wedding
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

try:
    from PIL import Image, ImageOps
except ImportError:
    sys.exit("Pillow is required:  python3 -m pip install --user Pillow  "
             "(add --break-system-packages if it refuses)")

SRC_EXTS = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".webp"}

# mode "fit"  -> preserve aspect, fit within the box (NO crop). Use long_edge OR w/h box.
# mode "fill" -> center-crop to the exact w x h shape, then resize.
# long_edge None in a fit preset = keep FULL resolution, just re-encode + rename.
#
# Defaults set with Marcos (2026-06-03): deliverables are FULL-SIZE, FULL-RESOLUTION
# only, never cropped, no watermark, named <client>-<number>. WebP is a nice-to-have
# via --webp. The channel/social presets below are kept as opt-in for the web team.
PRESETS: dict[str, dict] = {
    # --- Marcos's deliverable (default) ---
    "full":        {"label": "Full size / full resolution",  "mode": "fit",  "long_edge": None, "fmt": "jpg",  "quality": 95},
    "full_webp":   {"label": "Full resolution WebP",          "mode": "fit",  "long_edge": None, "fmt": "webp", "quality": 90},
    # --- Web (opt-in) ---
    "web_full":    {"label": "Website hero / full-width",     "mode": "fit",  "long_edge": 2400, "fmt": "jpg",  "quality": 82},
    "web_inline":  {"label": "Website inline / blog",         "mode": "fit",  "long_edge": 1600, "fmt": "jpg",  "quality": 82},
    "web_webp":    {"label": "Website WebP (smaller)",        "mode": "fit",  "long_edge": 1600, "fmt": "webp", "quality": 80},
    "thumb":       {"label": "Thumbnail / proof",             "mode": "fit",  "long_edge": 600,  "fmt": "jpg",  "quality": 80},
    # --- Social (opt-in, these DO crop) ---
    "ig_square":   {"label": "Instagram square 1:1",          "mode": "fill", "w": 1080, "h": 1080, "fmt": "jpg", "quality": 85},
    "ig_portrait": {"label": "Instagram portrait 4:5",        "mode": "fill", "w": 1080, "h": 1350, "fmt": "jpg", "quality": 85},
    "ig_landscape":{"label": "Instagram landscape 1.91:1",    "mode": "fill", "w": 1080, "h": 566,  "fmt": "jpg", "quality": 85},
    "fb_link":     {"label": "Facebook link 1.91:1",          "mode": "fill", "w": 1200, "h": 630,  "fmt": "jpg", "quality": 85},
    "gbp":         {"label": "Google Business Profile 4:3",   "mode": "fill", "w": 1200, "h": 900,  "fmt": "jpg", "quality": 85},
}

# Marcos's everyday default: full-resolution deliverables only.
DEFAULT_PRESETS = ["full"]


def list_presets() -> None:
    print("Available presets:")
    for k, p in PRESETS.items():
        if p["mode"] == "fill":
            dims = f'{p["w"]}x{p["h"]} (crop)'
        elif p["long_edge"]:
            dims = f'long edge {p["long_edge"]}'
        else:
            dims = "full res"
        print(f"  {k:13} {p['label']:32} {dims}, {p['fmt']} q{p['quality']}")


def make_basename(client: str, idx: int, photo: Path, numbering: str) -> str:
    """Build the output stem. Marcos's convention: <client>-<number>.

    numbering 'sequence' -> client-001, client-002 ... (order in the folder)
    numbering 'keep'     -> reuse the trailing digits of the original filename
                            (e.g. IMG_4521 -> client-4521); falls back to the
                            running index if the source name has no number.
    """
    if not client:
        return photo.stem  # no client given -> keep original name as-is
    if numbering == "keep":
        m = re.findall(r"\d+", photo.stem)
        if m:
            return f"{client}-{m[-1]}"
    return f"{client}-{idx:03d}"


def prep(im: Image.Image) -> Image.Image:
    im = ImageOps.exif_transpose(im)          # honor camera orientation
    if im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGB")
    return im


def render_fit(im: Image.Image, long_edge: int | None) -> Image.Image:
    im = im.convert("RGB")
    if long_edge:
        im = im.copy()
        im.thumbnail((long_edge, long_edge), Image.LANCZOS)
    return im


def render_fill(im: Image.Image, w: int, h: int) -> Image.Image:
    # ImageOps.fit center-crops to the target aspect, then resizes.
    return ImageOps.fit(im.convert("RGB"), (w, h), Image.LANCZOS, centering=(0.5, 0.5))


def apply_watermark(im: Image.Image, wm: Image.Image, opacity: float, frac: float, margin: int) -> Image.Image:
    base = im.convert("RGBA")
    target_w = max(1, int(base.width * frac))
    scale = target_w / wm.width
    mark = wm.resize((target_w, max(1, int(wm.height * scale))), Image.LANCZOS).convert("RGBA")
    if opacity < 1.0:
        alpha = mark.split()[3].point(lambda a: int(a * opacity))
        mark.putalpha(alpha)
    x = base.width - mark.width - margin
    y = base.height - mark.height - margin
    base.alpha_composite(mark, (x, y))
    return base.convert("RGB")


def main() -> None:
    ap = argparse.ArgumentParser(description="Export finished photos to channel-ready sizes.")
    ap.add_argument("input", nargs="?", help="folder of finished JPEG/TIFF/PNG exports")
    ap.add_argument("--preset", nargs="+", metavar="NAME",
                    help=f"one or more preset names (default: {' '.join(DEFAULT_PRESETS)})")
    ap.add_argument("--list-presets", action="store_true", help="show all presets and exit")
    ap.add_argument("--client", "--prefix", dest="client", default="",
                    help="client name -> files become <client>-001.jpg, <client>-002.jpg ...")
    ap.add_argument("--numbering", choices=["sequence", "keep"], default="sequence",
                    help="'sequence' = 001,002,... (default); 'keep' = reuse the original frame number")
    ap.add_argument("--webp", action="store_true",
                    help="also output a full-resolution WebP copy alongside the JPEGs")
    ap.add_argument("--watermark", help="path to a transparent PNG watermark (off by default)")
    ap.add_argument("--wm-opacity", type=float, default=0.85, help="watermark opacity 0-1 (default 0.85)")
    ap.add_argument("--wm-scale", type=float, default=0.18, help="watermark width as fraction of image (default 0.18)")
    ap.add_argument("--wm-margin", type=int, default=28, help="watermark margin in px (default 28)")
    args = ap.parse_args()

    if args.list_presets:
        list_presets()
        return
    if not args.input:
        ap.error("input folder is required (or use --list-presets)")

    src = Path(args.input).expanduser()
    if not src.is_dir():
        sys.exit(f"Not a folder: {src}")

    presets = list(args.preset or DEFAULT_PRESETS)
    if args.webp and "full_webp" not in presets:
        presets.append("full_webp")
    unknown = [p for p in presets if p not in PRESETS]
    if unknown:
        sys.exit(f"Unknown preset(s): {', '.join(unknown)}\nRun --list-presets to see options.")

    wm_img = None
    if args.watermark:
        wp = Path(args.watermark).expanduser()
        if not wp.is_file():
            sys.exit(f"Watermark not found: {wp}")
        wm_img = Image.open(wp).convert("RGBA")

    photos = sorted(p for p in src.iterdir() if p.suffix.lower() in SRC_EXTS)
    if not photos:
        sys.exit(f"No JPEG/TIFF/PNG files found in {src}")

    out_root = src / "_deliverables"
    manifest: list[dict] = []
    print(f"Exporting {len(photos)} photo(s) -> {', '.join(presets)}\n")

    for name in presets:
        spec = PRESETS[name]
        out_dir = out_root / name
        out_dir.mkdir(parents=True, exist_ok=True)
        used: set[str] = set()  # guard against name collisions within this folder
        print(f"[{name}] {spec['label']}")
        for i, photo in enumerate(photos, 1):
            try:
                with Image.open(photo) as raw:
                    im = prep(raw)
                    if spec["mode"] == "fill":
                        im = render_fill(im, spec["w"], spec["h"])
                    else:
                        im = render_fit(im, spec.get("long_edge"))
                    if wm_img is not None:
                        im = apply_watermark(im, wm_img, args.wm_opacity, args.wm_scale, args.wm_margin)

                    ext = "webp" if spec["fmt"] == "webp" else "jpg"
                    stem = make_basename(args.client, i, photo, args.numbering)
                    if stem in used:  # never silently overwrite another deliverable
                        n = 2
                        while f"{stem}-{n}" in used:
                            n += 1
                        stem = f"{stem}-{n}"
                    used.add(stem)
                    out = out_dir / f"{stem}.{ext}"
                    save_kw = {"quality": spec["quality"]}
                    if ext == "jpg":
                        save_kw.update(format="JPEG", optimize=True, progressive=True)
                    else:
                        save_kw.update(format="WEBP", method=6)
                    im.save(out, **save_kw)
                    manifest.append({"source": photo.name, "preset": name, "out": str(out.relative_to(src)),
                                     "w": im.width, "h": im.height})
                    print(f"   {photo.name:32} -> {out.name}  ({im.width}x{im.height})")
            except Exception as e:  # noqa: BLE001 - report and keep going
                print(f"   {photo.name:32} -> SKIPPED ({e})")
        print()

    (out_root / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Done. {len(manifest)} file(s) written under {out_root}")


if __name__ == "__main__":
    main()
