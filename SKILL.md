---
name: deliverable-export
description: Batch-export finished photos into client deliverables. Takes a folder of developed JPEG/TIFF/PNG exports (e.g. Lightroom output, or the photo-cull Selects folder once developed) and produces full-resolution, renamed deliverables (<client>-001.jpg, <client>-002.jpg ...), optionally as WebP too. Channel/social presets (web, Instagram, Facebook, Google Business) are available as opt-in. Use when asked to export, rename, package, or prep client photos for delivery. Built for the Spotted Fox photo team (Marcos); defaults match his workflow. Non-destructive; originals are never modified.
---

# deliverable-export

The stage **after** culling and developing. Once Marcos has picked his keepers
(`photo-cull`) and graded them in Lightroom, this takes the finished exports,
**renames them cleanly for the client, and packages them for delivery** — so
"hand the gallery off" stops being a manual rename grind.

**Pipeline:** finished exports in → full-resolution re-encode + `<client>-NNN` rename (+ optional WebP) → `_deliverables/<preset>/` out. Pillow only; no Adobe, no exiftool.

## Defaults (locked with Marcos, 2026-06-03)

His real workflow is simple, and the defaults match it exactly:

- **Full size, full resolution only.** The deliverable is the full-res frame, re-encoded at JPEG q95. No downsizing.
- **Never cropped.** Whole frame always kept. Marcos crops social shots himself, so there is **no auto-crop** in the default path.
- **No watermark.**
- **Naming:** `<client>-<number>` → `smithwedding-001.jpg`, `smithwedding-002.jpg` ...
- **WebP:** nice-to-have — add `--webp` to also emit full-resolution WebP copies.

The web/social presets below still exist for the web team, but they are **opt-in** and never run by default.

## Important: runs on developed exports, not RAW

Deliverables must use the **graded** image, so point this at a folder of finished
JPEG/TIFF/PNG exports from Lightroom — **not** the RAW files. (`photo-cull` is the
RAW stage; this is the after-Lightroom stage.) Originals are read-only; output
goes to a new `_deliverables/` subfolder.

## Prerequisites

- **Python 3.9+** with **Pillow** (macOS: `python3 -m pip install --user Pillow`; Windows: `py -m pip install Pillow`)

No exiftool needed for this skill. (If `photo-cull`'s env check already passed, you're set.)

## Workflow

Scripts live in `scripts/` beside this file. `<INPUT>` is the folder of finished exports.

> **Python launcher:** `python3` on macOS/Linux, `py` on Windows. Marcos is on macOS → use `python3`.

### Everyday delivery (full-res, client-named)
```
python3 scripts/export_deliverables.py "<INPUT>" --client smithwedding
```
Writes `<INPUT>/_deliverables/full/smithwedding-001.jpg ...` plus a `manifest.json`.

### Also produce WebP copies (for the web team)
```
python3 scripts/export_deliverables.py "<INPUT>" --client smithwedding --webp
```

### Numbering
- Default `--numbering sequence` → `001, 002, 003 ...` in folder order.
- `--numbering keep` → reuse the original frame number (e.g. `IMG_4521` → `smithwedding-4521`). Falls back to the running index if the source has no number; never overwrites a name that's already taken.

### Opt-in channel presets (web team)
```
python3 scripts/export_deliverables.py "<INPUT>" --client smithwedding --preset web_full web_inline
python3 scripts/export_deliverables.py --list-presets
```

| Key | Output | Crops? |
|:--|:--|:--|
| `full` *(default)* | full resolution, JPG q95 | no |
| `full_webp` *(via `--webp`)* | full resolution, WebP q90 | no |
| `web_full` | long edge 2400, JPG q82 | no |
| `web_inline` | long edge 1600, JPG q82 | no |
| `web_webp` | long edge 1600, WebP q80 | no |
| `thumb` | long edge 600, JPG q80 | no |
| `ig_square` | 1080×1080, JPG q85 | **yes (center)** |
| `ig_portrait` | 1080×1350, JPG q85 | **yes (center)** |
| `ig_landscape` | 1080×566, JPG q85 | **yes (center)** |
| `fb_link` | 1200×630, JPG q85 | **yes (center)** |
| `gbp` | 1200×900, JPG q85 | **yes (center)** |

### Options
- `--client NAME` — client name; files become `NAME-001.jpg` etc. (Omit to keep original filenames.)
- `--numbering sequence|keep` — see above.
- `--webp` — also emit full-resolution WebP.
- `--preset NAME [NAME ...]` — opt into specific presets (default: `full`).
- `--watermark path.png` — off by default; transparent PNG stamped bottom-right if ever needed (`--wm-opacity`, `--wm-scale`, `--wm-margin`).

## What this does and does not do

- **Does:** the repetitive re-encode / rename / package step for client delivery, plus optional WebP and (opt-in) channel sizes.
- **Does not:** develop/grade (that's Lightroom), retouch, or pick keepers (that's `photo-cull`).
- **Non-destructive:** only creates `_deliverables/`. Source files are read-only.

## Tuning

- The social presets center-crop; Marcos prefers to crop those himself, which is why they're opt-in. If the web team wants them, pass `--preset` explicitly.
- Add/adjust presets in the `PRESETS` dict at the top of `export_deliverables.py`.
