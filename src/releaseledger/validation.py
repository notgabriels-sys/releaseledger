"""Semantic validation for a release dossier."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
import re

from .models import Release, Track


_DURATION_PATTERN = re.compile(r"^(?:\d{2}:)?\d{2}:[0-5]\d$")
_ISRC_PATTERN = re.compile(r"^[A-Z]{2}[A-Z0-9]{3}\d{7}$")


@dataclass(frozen=True)
class ValidationReport:
    """The deterministic result of local metadata validation."""

    errors: tuple[str, ...] = ()

    @property
    def is_valid(self) -> bool:
        return not self.errors


def validate_release(release: Release) -> ValidationReport:
    """Return all local consistency errors without altering the release."""

    errors: list[str] = []

    for field_name, value in (
        ("artist", release.artist),
        ("title", release.title),
        ("catalog_number", release.catalog_number),
        ("label", release.label),
    ):
        if not isinstance(value, str) or not value.strip():
            errors.append(f"release.{field_name} must not be blank")

    if release.release_date is not None and not _is_valid_date(release.release_date):
        errors.append("release_date must be a valid ISO 8601 date (YYYY-MM-DD)")

    if not release.tracks:
        errors.append("at least one [[tracks]] entry is required")
        return ValidationReport(tuple(errors))

    valid_positions = [track.number for track in release.tracks if _is_positive_integer(track.number)]
    if len(valid_positions) != len(release.tracks):
        errors.append("every track number must be a positive integer")
    elif sorted(valid_positions) != list(range(1, len(release.tracks) + 1)):
        found = ", ".join(str(number) for number in sorted(valid_positions))
        errors.append(f"track positions must be contiguous from 1; found {found}")

    seen_titles: set[str] = set()
    for track in release.tracks:
        normalized_title = _normalize(track.title)
        if not normalized_title:
            errors.append(f"track {track.number} title must not be blank")
        elif normalized_title in seen_titles:
            errors.append(
                "track title is duplicated after normalization: "
                f"'{normalized_title}'"
            )
        else:
            seen_titles.add(normalized_title)

    for track in release.tracks:
        if track.duration is not None and not _is_valid_duration(track.duration):
            errors.append(
                f"track {track.number} duration must use MM:SS or HH:MM:SS with seconds from 00 to 59"
            )

        if track.isrc is not None and not _is_valid_isrc(track.isrc):
            errors.append(
                f"track {track.number} ISRC must use the 12-character CCXXXYYNNNNN form"
            )

    return ValidationReport(tuple(errors))


def _is_positive_integer(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def _is_valid_date(value: object) -> bool:
    if isinstance(value, datetime):
        return False
    if isinstance(value, date):
        return True
    if not isinstance(value, str):
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def _is_valid_duration(value: object) -> bool:
    return isinstance(value, str) and bool(_DURATION_PATTERN.fullmatch(value))


def _is_valid_isrc(value: object) -> bool:
    return isinstance(value, str) and bool(_ISRC_PATTERN.fullmatch(value))


def _normalize(value: object) -> str:
    if not isinstance(value, str):
        return ""
    return " ".join(value.split()).casefold()
