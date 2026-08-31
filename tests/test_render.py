from __future__ import annotations

from datetime import date
from html.parser import HTMLParser

from releaseledger.models import Release, Track
from releaseledger.render import render_release_evidence_html


class _HTMLAudit(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.attributes: list[tuple[str, str | None]] = []
        self.tags: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.tags.append(tag)
        self.attributes.extend(attrs)


def test_render_release_evidence_html_shows_declared_metadata_tracks_and_gates() -> None:
    evidence_html = render_release_evidence_html(_release())

    assert evidence_html.startswith("<!doctype html>")
    assert "DECLARED METADATA INTERNALLY CONSISTENT" in evidence_html
    assert "Example Artist" in evidence_html
    assert "Example Release" in evidence_html
    assert "EX001" in evidence_html
    assert "Opening Signal" in evidence_html
    assert "Technical QC" in evidence_html
    assert "Public availability" in evidence_html
    assert evidence_html.count("UNVERIFIED") == 6
    assert "does not prove technical QC, portal saves, uploads, processing, publication, or public availability" in evidence_html
    assert "http://" not in evidence_html
    assert "https://" not in evidence_html
    assert "<script" not in evidence_html


def test_render_release_evidence_html_escapes_dynamic_metadata_and_tracks() -> None:
    release = Release(
        artist='Artist </title><img src=x onerror=alert(1)> & "quoted"',
        title="Release <script>alert(1)</script>",
        catalog_number="CAT<iframe src=https://example.invalid></iframe>",
        label='Label <a href="https://example.invalid">unsafe</a>',
        kind="EP <strong>not markup</strong>",
        tracks=(
            Track(
                1,
                'Track <img src=x onerror=alert(1)> & "quoted"',
                "05:<em>42</em>",
                "US<code>ABC</code>",
            ),
        ),
    )

    evidence_html = render_release_evidence_html(release)
    parser = _HTMLAudit()
    parser.feed(evidence_html)

    assert "Artist &lt;/title&gt;&lt;img src=x onerror=alert(1)&gt; &amp; &quot;quoted&quot;" in evidence_html
    assert "Release &lt;script&gt;alert(1)&lt;/script&gt;" in evidence_html
    assert "Track &lt;img src=x onerror=alert(1)&gt; &amp; &quot;quoted&quot;" in evidence_html
    assert "<script>alert(1)</script>" not in evidence_html
    assert "<img src=x onerror=alert(1)>" not in evidence_html
    assert "<iframe src=https://example.invalid></iframe>" not in evidence_html
    assert "<a href=\"https://example.invalid\">unsafe</a>" not in evidence_html
    assert not {
        "script",
        "img",
        "iframe",
        "object",
        "embed",
        "link",
        "base",
        "form",
        "a",
    }.intersection(parser.tags)
    assert not {"src", "href", "onerror", "onclick"}.intersection(
        name for name, _ in parser.attributes
    )


def _release() -> Release:
    return Release(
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
