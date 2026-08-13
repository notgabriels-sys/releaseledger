# Releaseledger design

## Purpose

Releaseledger is an offline, deterministic release-metadata handoff tool for
artists and independent labels. It turns one checked `release.toml` file into
a small, portable dossier that can be reviewed before information is copied to
release platforms, press material, or delivery folders.

It complements rather than overlaps with the existing artwork tools:

- Coverforge checks and exports artwork derivatives.
- Sleeveproof makes visual review sheets.
- Releaseledger makes declared release metadata internally consistent and
  produces review-ready handoff files.

## Scope

The first version provides two commands:

```text
releaseledger check RELEASE_TOML [--json]
releaseledger build RELEASE_TOML --output OUTPUT_DIRECTORY
```

`check` is read-only. It validates required release fields, optional ISO dates,
track numbering, duplicate titles, durations, and optional ISRC syntax.

`build` validates first and then creates a new output directory containing:

- `RELEASE.md` — a readable declared-metadata dossier.
- `tracks.csv` — canonical track rows for spreadsheet or portal copy/paste.
- `manifest.json` — a machine-readable record of source and generated files.
- `PLATFORM_CHECKLIST.md` — a blank external-evidence checklist.

## Evidence boundary

The tool never connects to a distributor, DSP, Bandcamp, SoundCloud, or any
other account. It never uploads, schedules, publishes, or makes claims about
public availability.

Every platform gate in the generated checklist begins as `UNVERIFIED`. A clean
local metadata check is useful evidence of internal consistency only; it is not
evidence of technical QC, saved portal metadata, processing, publication, or
public access.

## Input shape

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
title = "First Track"
duration = "05:42"          # optional, MM:SS or HH:MM:SS
isrc = "USAAA2600001"       # optional
```

Track positions must be unique and contiguous from `1`. Track titles must be
unique after whitespace and case normalisation. Durations and ISRCs are checked
only when supplied.

## Deliberate exclusions

- No artwork or audio rendering: other focused tools cover those jobs.
- No platform-spec database: platform requirements drift and need separate
  verification at the point of delivery.
- No billing, rights, ownership, or split calculations in the first version.
- No database or cloud dependency: a release folder remains portable and
  inspectable without an account.
