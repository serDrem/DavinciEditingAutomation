# DaVinci Editing Automation

This repository contains support files for an AI-assisted DaVinci Resolve video-editing workflow. The workflow helps review footage, plan a shorter cut, assemble selected ranges, and prepare a reviewable export.

> This is a support bundle, not a standalone Claude skill: the supplied folder did not include a `SKILL.md` or the original skill's setup guide.

## What the workflow does

- Creates labelled contact sheets with one frame per second to support visual shot logging.
- Presents selected clips in a local review page, where an editor can approve clips and leave notes.
- Uses DaVinci Resolve timeline tools to assemble selected source ranges, add titles and transitions, level audio, and render a preview.
- Includes an optional HEVC compression helper for files that were not rendered by Resolve.
- Includes reference copies of the Resolve bridge scripts used to connect an MCP client to Resolve.

## Contents

- `.claude/scripts/edit-travel-video/scripts/persecond.py` — labelled one-frame-per-second contact sheets (requires Pillow).
- `.claude/scripts/edit-travel-video/scripts/compress_export.sh` — optional macOS HEVC re-encode and media checks; it does not delete the source file.
- `.claude/scripts/edit-travel-video/review/` — local clip-review server and interface, plus a synthetic example clip list.
- `.claude/scripts/resolve-bridge/` — reference copies of Resolve bridge scripts. These are not installed or run from this repository.
- `.claude/scripts/README.md` — notes on the reference copies and their intended use.

## Privacy and setup

Machine-specific MCP and launcher configuration, private project notes, real footage paths, and personal clip descriptions are intentionally not included. The bridge token configuration is also excluded; install the bridge using its upstream installer so it generates a fresh token. See the upstream DaVinci Resolve MCP project for installation and version requirements.

The review server is intended for local use only. Use synthetic or otherwise approved media metadata in examples, and keep actual footage and project files outside this repository.
