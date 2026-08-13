"""Immutable domain models for a declared release dossier."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Track:
    """One declared track in a release sequence."""

    number: int
    title: str
    duration: str | None = None
    isrc: str | None = None


@dataclass(frozen=True)
class Release:
    """Declared metadata that is locally checked before external handoff."""

    artist: str
    title: str
    catalog_number: str
    label: str
    release_date: date | str | None = None
    kind: str | None = None
    tracks: tuple[Track, ...] = ()
