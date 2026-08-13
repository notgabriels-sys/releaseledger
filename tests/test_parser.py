from __future__ import annotations

from datetime import date

from releaseledger.models import Release, Track
from releaseledger.parser import load_release


def test_load_release_parses_declared_fields_and_tracks(write_release) -> None:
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

    assert load_release(source) == Release(
        artist="Example Artist",
        title="Example Release",
        catalog_number="EX001",
        label="Example Label",
        release_date=date(2026, 8, 13),
        kind="EP",
        tracks=(
            Track(
                number=1,
                title="Opening Signal",
                duration="05:42",
                isrc="USABC2600001",
            ),
            Track(number=2, title="Closing Signal", duration="07:05"),
        ),
    )

