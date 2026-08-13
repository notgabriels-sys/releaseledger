"""TOML loading with useful structural errors."""

from __future__ import annotations

from datetime import date, datetime
from pathlib import Path
from typing import Any
import tomllib

from .models import Release, Track


class ReleaseFormatError(ValueError):
    """Raised when a source file cannot be interpreted as release metadata."""


def load_release(path: str | Path) -> Release:
    """Load a `release.toml` file without mutating it.

    Semantic checks deliberately live in :func:`releaseledger.validation.validate_release`.
    This loader only ensures that the TOML has the expected shape and types.
    """

    source = Path(path)
    try:
        data = tomllib.loads(source.read_text(encoding="utf-8"))
    except FileNotFoundError as error:
        raise ReleaseFormatError(f"release file does not exist: {source}") from error
    except tomllib.TOMLDecodeError as error:
        raise ReleaseFormatError(f"could not parse TOML in {source}: {error}") from error

    release_table = data.get("release")
    if not isinstance(release_table, dict):
        raise ReleaseFormatError("release.toml must contain a [release] table")

    tracks_table = data.get("tracks", [])
    if not isinstance(tracks_table, list):
        raise ReleaseFormatError("tracks must be declared with [[tracks]] tables")

    tracks = tuple(_load_track(entry, position) for position, entry in enumerate(tracks_table, 1))
    return Release(
        artist=_required_string(release_table, "artist", "release"),
        title=_required_string(release_table, "title", "release"),
        catalog_number=_required_string(release_table, "catalog_number", "release"),
        label=_required_string(release_table, "label", "release"),
        release_date=_optional_date(release_table.get("release_date")),
        kind=_optional_string(release_table.get("kind"), "release.kind"),
        tracks=tracks,
    )


def _load_track(entry: Any, position: int) -> Track:
    if not isinstance(entry, dict):
        raise ReleaseFormatError(f"tracks entry {position} must be a TOML table")

    number = entry.get("number")
    if isinstance(number, bool) or not isinstance(number, int):
        raise ReleaseFormatError(f"tracks entry {position}.number must be an integer")

    return Track(
        number=number,
        title=_required_string(entry, "title", f"tracks entry {position}"),
        duration=_optional_string(entry.get("duration"), f"tracks entry {position}.duration"),
        isrc=_optional_string(entry.get("isrc"), f"tracks entry {position}.isrc"),
    )


def _required_string(table: dict[str, Any], name: str, context: str) -> str:
    value = table.get(name)
    if not isinstance(value, str):
        raise ReleaseFormatError(f"{context}.{name} must be a string")
    return value


def _optional_string(value: Any, field_name: str) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str):
        raise ReleaseFormatError(f"{field_name} must be a string")
    return value


def _optional_date(value: Any) -> date | str | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        raise ReleaseFormatError("release.release_date must be a date, not a date-time")
    if isinstance(value, date):
        return value
    if not isinstance(value, str):
        raise ReleaseFormatError("release.release_date must be an ISO 8601 date string")
    try:
        return date.fromisoformat(value)
    except ValueError:
        return value
