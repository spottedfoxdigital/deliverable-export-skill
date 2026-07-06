# deliverable-export

Batch-export finished photos into client deliverables, built as a [Claude Code](https://claude.com/claude-code) skill for the Spotted Fox Digital photo team. Takes a folder of developed JPEG/TIFF/PNG exports (e.g. Lightroom output) and produces full-resolution, renamed deliverables (`client-001.jpg`, `client-002.jpg`, ...), with opt-in WebP and web/social presets. Non-destructive — originals are never modified.

## Install (macOS)

```
xcode-select --install
git clone https://github.com/spottedfoxdigital/deliverable-export-skill.git ~/.claude/skills/deliverable-export
python3 -m pip install --user Pillow
```

The first command installs Apple's command-line tools (provides `git` and `python3`) — a dialog pops up, let it finish before continuing. Skip it if `git --version` already works.

## Install (Windows)

```
git clone https://github.com/spottedfoxdigital/deliverable-export-skill.git %USERPROFILE%\.claude\skills\deliverable-export
py -m pip install Pillow
```

## Use

The everyday command (full-res, client-named JPEGs into `_deliverables/full/`):

```
python3 scripts/export_deliverables.py "<EXPORTS_FOLDER>" --client smithwedding
```

Or just ask Claude Code to "export these for delivery". All defaults follow the photo team's locked decisions — see [DECISIONS.md](DECISIONS.md). Full options: [SKILL.md](SKILL.md).

## Update

```
git -C ~/.claude/skills/deliverable-export pull
```
