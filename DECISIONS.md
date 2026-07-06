# deliverable-export — locked decisions (Marcos, 2026-06-03)

These were the open questions in the original feedback draft. Marcos's answers
are now baked into `SKILL.md` and `scripts/export_deliverables.py`. Kept here as
the record of *why* the defaults are what they are.

| # | Question | Marcos's answer | How it's implemented |
|:--|:--|:--|:--|
| 1 | Everyday preset set | **Full size, full resolution only** | `DEFAULT_PRESETS = ["full"]` — full-res JPEG q95, no resize |
| 2 | Channel sizes right? | **Deliverable is full size only** | Web/social presets kept but **opt-in** (`--preset`); never run by default |
| 3 | Auto center-crop vs whole-frame | **(b) whole frame, he crops social himself** | Default path never crops; only the opt-in social presets `fill` |
| 4 | Watermark | **No watermark** | Off by default; `--watermark` exists if ever needed |
| 5 | File naming | **Clientname-filenumber** | `--client NAME` → `NAME-001.jpg`; `--numbering keep` reuses the original frame number |
| 6 | WebP | **Good to have** | Off by default; `--webp` also emits full-res WebP copies |

**Net:** the everyday command is just
`python3 scripts/export_deliverables.py "<INPUT>" --client smithwedding`
→ full-res, client-named JPEGs in `_deliverables/full/`. Everything else is opt-in
for the web team.
