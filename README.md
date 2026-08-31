# Releaseledger

Releaseledger is an offline release-metadata checker and handoff generator for
artists and independent labels. Put the facts you intend to use in a single
`release.toml`, validate them before copying anything into release platforms,
then build a compact dossier for review or handoff.

It is deliberately local-only. It does not log in anywhere, upload artwork or
audio, schedule a release, publish a release, or verify public availability.

## What it checks

- Required release fields: artist, title, catalog number, and label.
- Optional ISO date, release kind, track duration, and ISRC fields.
- One or more tracks, numbered contiguously from `1`.
- Duplicate track titles after whitespace and case normalisation.

## Install from a checkout

```sh
uv venv .venv
uv pip install --python .venv/bin/python -e '.[dev]'
```

Or install the command for regular use:

```sh
uv tool install --editable .
```

## Use

Start with [examples/release-example.toml](examples/release-example.toml).

```sh
releaseledger check examples/release-example.toml
releaseledger check examples/release-example.toml --json
releaseledger build examples/release-example.toml --output ./delivery/example-release
```

`check` is read-only. `build` refuses to overwrite an existing output directory
and creates these files only after validation succeeds:

- `RELEASE.md` - readable declared-metadata dossier.
- `RELEASE_EVIDENCE.html` - self-contained, browser-readable offline brief for
  reviewing the declared metadata and its unverified external gates.
- `tracks.csv` - one canonical track row per line.
- `manifest.json` - source fingerprint and machine-readable metadata.
- `PLATFORM_CHECKLIST.md` - blank external-evidence log.

The generated checklist begins with all gates marked `UNVERIFIED`. A successful
local check proves internal consistency, not technical QC, saved portal fields,
uploads, processing, publication, or public availability.

`RELEASE_EVIDENCE.html` is static and self-contained: it has no external
assets, scripts, analytics, or platform connection. It is a review aid, not
evidence that a release exists outside the declared local metadata.

## Input format

```toml
[release]
artist = "Example Artist"
title = "Example Release"
catalog_number = "EX001"
label = "Example Label"
release_date = "2026-08-13" # optional
kind = "EP"                 # optional

[[tracks]]
number = 1
title = "Opening Signal"
duration = "05:42"          # optional: MM:SS or HH:MM:SS
isrc = "USABC2600001"       # optional: CCXXXYYNNNNN
```

## Development

```sh
.venv/bin/python -m pytest -q
```

The project intentionally has no runtime dependencies outside Python 3.11+
and the standard library.

---

<!-- catalog-footer -->
Part of **Gabriel Tools + Code** — a public catalog of audio products, studio utilities, design systems, software and repositories by Gabriel García Alonso:

**[Open the full catalog →](https://gabriel-tools-and-code.notgabriels960914.chatgpt.site)**

Related free tools: [theme-contrast](https://github.com/notgabriels-sys/theme-contrast) · [htmlshot](https://github.com/notgabriels-sys/htmlshot) · [50 dark themes for Claude Code](https://github.com/notgabriels-sys/claude-code-50-dark-themes).
