"""Deterministic text and data renderers for a validated release."""

from __future__ import annotations

import csv
from datetime import date
from io import StringIO
import json
from pathlib import Path

from .models import Release


_CHECKLIST_GATES = (
    "Technical QC",
    "Metadata saved in portal",
    "Upload transferred",
    "Processing succeeded",
    "Publication confirmed",
    "Public availability",
)


def render_release_markdown(release: Release) -> str:
    """Render a readable dossier without asserting any external state."""

    metadata_rows = [
        ("Artist", release.artist),
        ("Title", release.title),
        ("Catalog number", release.catalog_number),
        ("Label", release.label),
    ]
    if release.release_date is not None:
        metadata_rows.append(("Release date", _date_text(release.release_date)))
    if release.kind is not None:
        metadata_rows.append(("Kind", release.kind))

    lines = [
        f"# {_markdown_cell(release.artist)} - {_markdown_cell(release.title)}",
        "",
        "## Declared metadata",
        "",
        "| Field | Value |",
        "| --- | --- |",
    ]
    lines.extend(
        f"| {_markdown_cell(label)} | {_markdown_cell(value)} |"
        for label, value in metadata_rows
    )
    lines.extend(
        [
            "",
            "## Tracks",
            "",
            "| # | Title | Duration | ISRC |",
            "| --- | --- | --- | --- |",
        ]
    )
    lines.extend(
        "| {number} | {title} | {duration} | {isrc} |".format(
            number=track.number,
            title=_markdown_cell(track.title),
            duration=_markdown_cell(track.duration or ""),
            isrc=_markdown_cell(track.isrc or ""),
        )
        for track in sorted(release.tracks, key=lambda track: track.number)
    )
    lines.extend(
        [
            "",
            "## Evidence boundary",
            "",
            "This dossier records locally declared metadata only. It does not prove technical QC, portal saves, uploads, processing, publication, or public availability.",
        ]
    )
    return "\n".join(lines) + "\n"


def render_tracks_csv(release: Release) -> str:
    """Render canonical track rows in a spreadsheet-friendly CSV format."""

    fieldnames = (
        "number",
        "title",
        "duration",
        "isrc",
        "artist",
        "release_title",
        "catalog_number",
        "label",
    )
    destination = StringIO(newline="")
    writer = csv.DictWriter(destination, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    for track in sorted(release.tracks, key=lambda track: track.number):
        writer.writerow(
            {
                "number": track.number,
                "title": track.title,
                "duration": track.duration or "",
                "isrc": track.isrc or "",
                "artist": release.artist,
                "release_title": release.title,
                "catalog_number": release.catalog_number,
                "label": release.label,
            }
        )
    return destination.getvalue()


def render_platform_checklist() -> str:
    """Render a blank evidence log; it makes no claim about any platform."""

    lines = [
        "# Platform verification checklist",
        "",
        "Local metadata validation is not evidence of external delivery. Record direct evidence separately after each gate is actually completed.",
        "",
        "| Gate | Status | Evidence | Checked at |",
        "| --- | --- | --- | --- |",
    ]
    lines.extend(f"| {gate} | UNVERIFIED |  |  |" for gate in _CHECKLIST_GATES)
    return "\n".join(lines) + "\n"


def render_manifest(release: Release, source: Path, source_sha256: str) -> str:
    """Render a portable manifest without machine-specific absolute paths."""

    manifest = {
        "files": [
            "PLATFORM_CHECKLIST.md",
            "RELEASE.md",
            "manifest.json",
            "tracks.csv",
        ],
        "release": {
            "artist": release.artist,
            "catalog_number": release.catalog_number,
            "kind": release.kind,
            "label": release.label,
            "release_date": _date_text(release.release_date)
            if release.release_date is not None
            else None,
            "title": release.title,
        },
        "schema_version": 1,
        "source": {"filename": source.name, "sha256": source_sha256},
        "tracks": [
            {
                "duration": track.duration,
                "isrc": track.isrc,
                "number": track.number,
                "title": track.title,
            }
            for track in sorted(release.tracks, key=lambda track: track.number)
        ],
    }
    return json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def _date_text(value: date | str) -> str:
    return value.isoformat() if isinstance(value, date) else value


def _markdown_cell(value: object) -> str:
    return str(value).replace("|", "\\|").replace("\n", "<br>")
