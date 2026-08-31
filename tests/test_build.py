from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import pytest

from releaseledger.build import OutputDirectoryExistsError, ValidationFailedError, build_dossier
from releaseledger.models import Release, Track
from releaseledger.parser import load_release


def test_build_dossier_writes_a_portable_declared_metadata_handoff(write_release) -> None:
    source = write_release(
        """
[release]
artist = "Example Artist"
title = "Example Release"
catalog_number = "EX001"
label = "Example Label"
release_date = "2026-08-13"
kind = "EP"

[[tracks]]
number = 1
title = "Opening Signal"
duration = "05:42"
isrc = "USABC2600001"

[[tracks]]
number = 2
title = "Closing Signal"
duration = "07:05"
""".strip()
    )
    output = source.parent / "example-release-dossier"

    result = build_dossier(load_release(source), source, output)

    assert result.output == output
    assert [path.name for path in result.files] == [
        "PLATFORM_CHECKLIST.md",
        "RELEASE.md",
        "RELEASE_EVIDENCE.html",
        "manifest.json",
        "tracks.csv",
    ]
    assert (output / "RELEASE.md").read_text(encoding="utf-8") == (
        "# Example Artist - Example Release\n"
        "\n"
        "## Declared metadata\n"
        "\n"
        "| Field | Value |\n"
        "| --- | --- |\n"
        "| Artist | Example Artist |\n"
        "| Title | Example Release |\n"
        "| Catalog number | EX001 |\n"
        "| Label | Example Label |\n"
        "| Release date | 2026-08-13 |\n"
        "| Kind | EP |\n"
        "\n"
        "## Tracks\n"
        "\n"
        "| # | Title | Duration | ISRC |\n"
        "| --- | --- | --- | --- |\n"
        "| 1 | Opening Signal | 05:42 | USABC2600001 |\n"
        "| 2 | Closing Signal | 07:05 |  |\n"
        "\n"
        "## Evidence boundary\n"
        "\n"
        "This dossier records locally declared metadata only. It does not prove technical QC, portal saves, uploads, processing, publication, or public availability.\n"
    )

    evidence_html = (output / "RELEASE_EVIDENCE.html").read_text(encoding="utf-8")
    assert "DECLARED METADATA INTERNALLY CONSISTENT" in evidence_html
    assert "Opening Signal" in evidence_html
    assert "Technical QC" in evidence_html
    assert "does not prove technical QC, portal saves, uploads, processing, publication, or public availability" in evidence_html
    assert str(source.parent) not in evidence_html

    with (output / "tracks.csv").open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    assert rows == [
        {
            "number": "1",
            "title": "Opening Signal",
            "duration": "05:42",
            "isrc": "USABC2600001",
            "artist": "Example Artist",
            "release_title": "Example Release",
            "catalog_number": "EX001",
            "label": "Example Label",
        },
        {
            "number": "2",
            "title": "Closing Signal",
            "duration": "07:05",
            "isrc": "",
            "artist": "Example Artist",
            "release_title": "Example Release",
            "catalog_number": "EX001",
            "label": "Example Label",
        },
    ]

    manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["schema_version"] == 1
    assert manifest["source"] == {
        "filename": "release.toml",
        "sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
    }
    assert manifest["release"]["release_date"] == "2026-08-13"
    assert manifest["tracks"][1]["title"] == "Closing Signal"
    assert manifest["files"] == [
        "PLATFORM_CHECKLIST.md",
        "RELEASE.md",
        "RELEASE_EVIDENCE.html",
        "manifest.json",
        "tracks.csv",
    ]

    checklist = (output / "PLATFORM_CHECKLIST.md").read_text(encoding="utf-8")
    assert "| Technical QC | UNVERIFIED |  |  |" in checklist
    assert "| Public availability | UNVERIFIED |  |  |" in checklist
    assert source.read_text(encoding="utf-8").startswith("[release]")


def test_build_dossier_refuses_to_replace_an_existing_directory(tmp_path: Path) -> None:
    output = tmp_path / "existing-dossier"
    output.mkdir()
    release = _valid_release()

    with pytest.raises(OutputDirectoryExistsError, match="refusing to replace existing output"):
        build_dossier(release, tmp_path / "release.toml", output)


def test_build_dossier_does_not_create_output_for_invalid_metadata(tmp_path: Path) -> None:
    output = tmp_path / "invalid-dossier"
    release = Release(
        artist="Example Artist",
        title="Example Release",
        catalog_number="EX001",
        label="Example Label",
        tracks=(Track(2, "Only Track", "05:42"),),
    )

    with pytest.raises(ValidationFailedError, match="track positions must be contiguous"):
        build_dossier(release, tmp_path / "release.toml", output)

    assert not output.exists()


def _valid_release() -> Release:
    return Release(
        artist="Example Artist",
        title="Example Release",
        catalog_number="EX001",
        label="Example Label",
        tracks=(Track(1, "Opening Signal", "05:42"),),
    )
