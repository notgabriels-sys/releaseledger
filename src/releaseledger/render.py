"""Deterministic text and data renderers for a validated release."""

from __future__ import annotations

import csv
from datetime import date
import html
from io import StringIO
import json
from pathlib import Path

from .models import Release


_PLATFORM_CHECKLIST_GATES = (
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


def render_release_evidence_html(release: Release) -> str:
    """Render an offline HTML review brief for declared release metadata."""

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

    metadata_table_rows = "\n".join(
        _html_metadata_row(label, value) for label, value in metadata_rows
    )
    track_table_rows = "\n".join(
        _html_track_row(track) for track in sorted(release.tracks, key=lambda track: track.number)
    )
    gate_table_rows = "\n".join(
        _html_gate_row(gate) for gate in _PLATFORM_CHECKLIST_GATES
    )

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Releaseledger dossier — {_html(release.artist)} / {_html(release.title)}</title>
  <style>
    :root {{
      color: #171715;
      background: #ece9e1;
      font-family: ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; background: #ece9e1; }}
    main {{ max-width: 72rem; margin: 0 auto; padding: 2rem 1rem 3rem; }}
    article {{ background: #fffefa; border: 1px solid #d4d0c5; box-shadow: 0 1rem 3rem rgba(23, 23, 21, 0.08); }}
    header, section, footer {{ padding: 1.5rem; }}
    header {{ background: #171715; color: #fffefa; }}
    h1, h2, p {{ margin-top: 0; }}
    h1 {{ margin-bottom: 0.45rem; font-size: clamp(1.8rem, 5vw, 3rem); letter-spacing: -0.04em; }}
    h2 {{ font-size: 1rem; letter-spacing: 0.08em; text-transform: uppercase; }}
    .eyebrow {{ color: #c7aa76; font-size: 0.78rem; font-weight: 700; letter-spacing: 0.14em; text-transform: uppercase; }}
    .lede {{ max-width: 56rem; line-height: 1.55; }}
    .status {{ display: inline-block; margin-bottom: 0.7rem; padding: 0.45rem 0.65rem; background: #dfeedd; color: #1e4a22; font-size: 0.8rem; font-weight: 800; letter-spacing: 0.08em; }}
    .table-wrap {{ overflow-x: auto; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 0.9rem; }}
    th, td {{ padding: 0.7rem; border-bottom: 1px solid #dcd8ce; text-align: left; vertical-align: top; }}
    th {{ background: #f3f0e9; font-size: 0.75rem; letter-spacing: 0.07em; text-transform: uppercase; }}
    .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; overflow-wrap: anywhere; }}
    .unverified {{ color: #6b1717; font-weight: 800; letter-spacing: 0.06em; }}
    footer {{ border-top: 1px solid #dcd8ce; color: #56534d; font-size: 0.85rem; line-height: 1.5; }}
    @media print {{
      :root, body {{ background: #ffffff; }}
      main {{ max-width: none; padding: 0; }}
      article {{ border: 0; box-shadow: none; }}
      header, section, footer {{ padding: 1rem 0; }}
    }}
  </style>
</head>
<body>
  <main>
    <article>
      <header>
        <p class="eyebrow">Offline declared metadata dossier</p>
        <h1>{_html(release.title)}</h1>
        <p class="lede">Artist: {_html(release.artist)}</p>
      </header>
      <section>
        <p class="status">DECLARED METADATA INTERNALLY CONSISTENT</p>
        <p class="lede">This locally validated dossier records declared metadata only. It does not prove technical QC, portal saves, uploads, processing, publication, or public availability.</p>
      </section>
      <section>
        <h2>Declared release metadata</h2>
        <div class="table-wrap">
          <table>
            <tbody>
{metadata_table_rows}
            </tbody>
          </table>
        </div>
      </section>
      <section>
        <h2>Declared tracks</h2>
        <div class="table-wrap">
          <table>
            <thead>
              <tr><th>#</th><th>Title</th><th>Duration</th><th>ISRC</th></tr>
            </thead>
            <tbody>
{track_table_rows}
            </tbody>
          </table>
        </div>
      </section>
      <section>
        <h2>External verification gates</h2>
        <p class="lede">Every platform gate starts unverified until direct external evidence is recorded separately.</p>
        <div class="table-wrap">
          <table>
            <thead>
              <tr><th>Gate</th><th>Status</th><th>Evidence</th><th>Checked at</th></tr>
            </thead>
            <tbody>
{gate_table_rows}
            </tbody>
          </table>
        </div>
      </section>
      <footer>Generated locally from declared metadata. No platform action, release state, rights, approval, or recipient acceptance is established by this document.</footer>
    </article>
  </main>
</body>
</html>
"""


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
    lines.extend(
        f"| {gate} | UNVERIFIED |  |  |" for gate in _PLATFORM_CHECKLIST_GATES
    )
    return "\n".join(lines) + "\n"


def render_manifest(release: Release, source: Path, source_sha256: str) -> str:
    """Render a portable manifest without machine-specific absolute paths."""

    manifest = {
        "files": [
            "PLATFORM_CHECKLIST.md",
            "RELEASE.md",
            "RELEASE_EVIDENCE.html",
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


def _html_metadata_row(label: str, value: object) -> str:
    return f"              <tr><th>{_html(label)}</th><td>{_html(value)}</td></tr>"


def _html_track_row(track) -> str:
    return "\n".join(
        (
            "              <tr>",
            f"                <td>{_html(track.number)}</td>",
            f"                <td>{_html(track.title)}</td>",
            f"                <td>{_html(track.duration or '')}</td>",
            f'                <td class="mono">{_html(track.isrc or "")}</td>',
            "              </tr>",
        )
    )


def _html_gate_row(gate: str) -> str:
    return "\n".join(
        (
            "              <tr>",
            f"                <td>{_html(gate)}</td>",
            '                <td class="unverified">UNVERIFIED</td>',
            "                <td></td>",
            "                <td></td>",
            "              </tr>",
        )
    )


def _html(value: object) -> str:
    return html.escape(str(value), quote=True)


def _markdown_cell(value: object) -> str:
    return str(value).replace("|", "\\|").replace("\n", "<br>")
