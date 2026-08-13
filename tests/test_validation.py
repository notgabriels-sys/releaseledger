from __future__ import annotations

from datetime import date

from releaseledger.models import Release, Track
from releaseledger.validation import validate_release


def test_validate_release_accepts_consistent_declared_metadata() -> None:
    release = Release(
        artist="Example Artist",
        title="Example Release",
        catalog_number="EX001",
        label="Example Label",
        release_date=date(2026, 8, 13),
        kind="EP",
        tracks=(
            Track(1, "Opening Signal", "05:42", "USABC2600001"),
            Track(2, "Closing Signal", "07:05"),
        ),
    )

    assert validate_release(release).errors == ()


def test_validate_release_reports_metadata_that_cannot_be_handed_off() -> None:
    release = Release(
        artist="  ",
        title="Example Release",
        catalog_number="EX001",
        label="Example Label",
        release_date="2026-02-30",
        tracks=(
            Track(1, "Opening   Signal", "05:79", "not-an-isrc"),
            Track(3, "opening signal", "07:05"),
        ),
    )

    assert validate_release(release).errors == (
        "release.artist must not be blank",
        "release_date must be a valid ISO 8601 date (YYYY-MM-DD)",
        "track positions must be contiguous from 1; found 1, 3",
        "track title is duplicated after normalization: 'opening signal'",
        "track 1 duration must use MM:SS or HH:MM:SS with seconds from 00 to 59",
        "track 1 ISRC must use the 12-character CCXXXYYNNNNN form",
    )


def test_validate_release_requires_at_least_one_track() -> None:
    release = Release(
        artist="Example Artist",
        title="Example Release",
        catalog_number="EX001",
        label="Example Label",
        tracks=(),
    )

    assert validate_release(release).errors == (
        "at least one [[tracks]] entry is required",
    )
