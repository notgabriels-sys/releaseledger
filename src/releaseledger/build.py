"""Safe, all-or-nothing construction of a release handoff directory."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
from pathlib import Path
import shutil
import tempfile

from .models import Release
from .render import (
    render_manifest,
    render_platform_checklist,
    render_release_evidence_html,
    render_release_markdown,
    render_tracks_csv,
)
from .validation import ValidationReport, validate_release


class OutputDirectoryExistsError(FileExistsError):
    """Raised when a build would replace a directory that already exists."""


class ValidationFailedError(ValueError):
    """Raised when an invalid release is passed to the build command."""

    def __init__(self, report: ValidationReport) -> None:
        self.report = report
        super().__init__("\n".join(report.errors))


@dataclass(frozen=True)
class BuildResult:
    """The directory and files created by a successful dossier build."""

    output: Path
    files: tuple[Path, ...]


def build_dossier(release: Release, source: str | Path, output: str | Path) -> BuildResult:
    """Validate then atomically create a new release handoff directory.

    Existing output directories are never replaced. Files are written to a
    temporary sibling directory first, so a failed write cannot leave a partial
    dossier at the requested destination.
    """

    report = validate_release(release)
    if not report.is_valid:
        raise ValidationFailedError(report)

    source_path = Path(source)
    output_path = Path(output)
    if output_path.exists():
        raise OutputDirectoryExistsError(
            f"refusing to replace existing output directory: {output_path}"
        )

    source_hash = hashlib.sha256(source_path.read_bytes()).hexdigest()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = Path(
        tempfile.mkdtemp(prefix=f".{output_path.name}.", dir=output_path.parent)
    )
    filenames = (
        "PLATFORM_CHECKLIST.md",
        "RELEASE.md",
        "RELEASE_EVIDENCE.html",
        "manifest.json",
        "tracks.csv",
    )

    try:
        (temporary_path / "RELEASE.md").write_text(
            render_release_markdown(release), encoding="utf-8"
        )
        (temporary_path / "RELEASE_EVIDENCE.html").write_text(
            render_release_evidence_html(release), encoding="utf-8"
        )
        (temporary_path / "tracks.csv").write_text(
            render_tracks_csv(release), encoding="utf-8", newline=""
        )
        (temporary_path / "PLATFORM_CHECKLIST.md").write_text(
            render_platform_checklist(), encoding="utf-8"
        )
        (temporary_path / "manifest.json").write_text(
            render_manifest(release, source_path, source_hash), encoding="utf-8"
        )
        temporary_path.replace(output_path)
    except BaseException:
        shutil.rmtree(temporary_path, ignore_errors=True)
        raise

    return BuildResult(
        output=output_path,
        files=tuple(output_path / filename for filename in filenames),
    )
