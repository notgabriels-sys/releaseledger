from __future__ import annotations

from pathlib import Path

import pytest


@pytest.fixture
def write_release(tmp_path: Path):
    def write_release_file(contents: str, name: str = "release.toml") -> Path:
        path = tmp_path / name
        path.write_text(contents, encoding="utf-8")
        return path

    return write_release_file

