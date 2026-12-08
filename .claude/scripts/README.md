# Script and bridge reference copies

These are reference copies of scripts used by a DaVinci Resolve editing workflow. Nothing in this directory is installed or run automatically from this repository; use the relevant upstream installer or local skill setup for operational copies.

## `edit-travel-video/`

- `scripts/persecond.py` creates labelled one-frame-per-second contact sheets.
- `scripts/compress_export.sh` re-encodes a completed video to HEVC and reports media checks. It is an optional helper, not a replacement for Resolve rendering.
- `review/server.py` and `review/index.html` provide a local clip-review page. The JSON example uses placeholder media paths and synthetic descriptions.

## `resolve-bridge/`

Reference copies of the DaVinci Resolve bridge scripts installed by the upstream MCP package. Do not copy a `bridge.json` into this repository: it contains an authentication token. Reinstall the bridge with its upstream installer to create a fresh configuration and token.
