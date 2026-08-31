from __future__ import annotations

import json
from pathlib import Path

from releaseledger.cli import main


def test_check_reports_a_valid_release_to_humans(write_release, capsys) -> None:
    source = write_release(_valid_toml())

    assert main(["check", str(source)]) == 0

    captured = capsys.readouterr()
    assert captured.err == ""
    assert captured.out == "OK: declared metadata is internally consistent (2 tracks).\n"


def test_check_can_return_a_machine_readable_result(write_release, capsys) -> None:
    source = write_release(_valid_toml())

    assert main(["check", str(source), "--json"]) == 0

    payload = json.loads(capsys.readouterr().out)
    assert payload == {
        "errors": [],
        "ok": True,
        "release": {
            "artist": "Example Artist",
            "catalog_number": "EX001",
            "title": "Example Release",
            "tracks": 2,
        },
    }


def test_check_returns_nonzero_for_invalid_declared_metadata(write_release, capsys) -> None:
    source = write_release(_valid_toml().replace('artist = "Example Artist"', 'artist = "  "'))

    assert main(["check", str(source)]) == 1

    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == "INVALID: release.artist must not be blank\n"


def test_build_creates_the_dossier_after_a_successful_check(write_release, tmp_path: Path, capsys) -> None:
    source = write_release(_valid_toml())
    output = tmp_path / "example-dossier"

    assert main(["build", str(source), "--output", str(output)]) == 0

    captured = capsys.readouterr()
    assert captured.err == ""
    assert captured.out == f"Built release dossier: {output}\n"
    assert (output / "RELEASE.md").is_file()
    assert (output / "RELEASE_EVIDENCE.html").is_file()
    assert (output / "tracks.csv").is_file()
    assert (output / "manifest.json").is_file()
    assert (output / "PLATFORM_CHECKLIST.md").is_file()


def _valid_toml() -> str:
    return """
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
