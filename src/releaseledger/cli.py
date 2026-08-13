"""Command-line entry point for Releaseledger."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Sequence

from .build import OutputDirectoryExistsError, build_dossier
from .parser import ReleaseFormatError, load_release
from .validation import ValidationReport, validate_release


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command and return an explicit process status."""

    parser = _build_parser()
    arguments = parser.parse_args(argv)

    try:
        release = load_release(arguments.release_file)
    except ReleaseFormatError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2

    report = validate_release(release)
    if arguments.command == "check":
        return _run_check(release, report, as_json=arguments.json)

    if not report.is_valid:
        _print_validation_errors(report)
        return 1

    try:
        result = build_dossier(release, arguments.release_file, arguments.output)
    except OutputDirectoryExistsError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2

    print(f"Built release dossier: {result.output}")
    return 0


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="releaseledger",
        description="Validate declared release metadata and build an offline handoff dossier.",
    )
    subcommands = parser.add_subparsers(dest="command", required=True)

    check_parser = subcommands.add_parser(
        "check", help="validate a release.toml file without writing output"
    )
    check_parser.add_argument("release_file", type=Path)
    check_parser.add_argument("--json", action="store_true", help="emit a JSON validation result")

    build_parser = subcommands.add_parser(
        "build", help="validate and write a new release handoff directory"
    )
    build_parser.add_argument("release_file", type=Path)
    build_parser.add_argument(
        "--output", type=Path, required=True, help="new directory for generated handoff files"
    )
    return parser


def _run_check(release, report: ValidationReport, *, as_json: bool) -> int:
    if as_json:
        payload = {
            "errors": list(report.errors),
            "ok": report.is_valid,
            "release": {
                "artist": release.artist,
                "catalog_number": release.catalog_number,
                "title": release.title,
                "tracks": len(release.tracks),
            },
        }
        print(json.dumps(payload, ensure_ascii=False, sort_keys=True))
    elif report.is_valid:
        print(f"OK: declared metadata is internally consistent ({len(release.tracks)} tracks).")
    else:
        _print_validation_errors(report)
    return 0 if report.is_valid else 1


def _print_validation_errors(report: ValidationReport) -> None:
    for error in report.errors:
        print(f"INVALID: {error}", file=sys.stderr)


if __name__ == "__main__":  # pragma: no cover - exercised by installed-command smoke test.
    raise SystemExit(main())
