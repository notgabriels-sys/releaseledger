# Releaseledger HTML Evidence Brief Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a self-contained offline HTML metadata dossier to every successful Releaseledger build.

**Architecture:** Retain the current validated-release and atomic-output model. Add a pure renderer in `src/releaseledger/render.py` for one portable document derived only from `Release`, then write it inside `build_dossier`'s existing temporary sibling directory before its final atomic replacement. The document presents declared metadata and external gates without asserting any platform action.

**Tech Stack:** Python 3.11+, Python standard library (`html`, `datetime`, `pathlib`, `tempfile`), pytest, Hatchling.

## Global Constraints

- Add exactly one new successful-build artifact named `RELEASE_EVIDENCE.html`.
- Keep runtime dependencies limited to the Python standard library.
- Emit one self-contained HTML document with inline static CSS and no JavaScript, external asset, network URL, link, form, browser storage, analytics, or request behavior.
- Escape every dynamic HTML value using `html.escape(str(value), quote=True)`.
- Render declared metadata and tracks only; do not show an absolute source or output path.
- Reuse one shared tuple of platform-gate names for Markdown and HTML output so the two review surfaces cannot drift.
- Display `DECLARED METADATA INTERNALLY CONSISTENT` only for a release that has already passed `validate_release` through the existing build path.
- Display all platform gates as `UNVERIFIED`; never imply technical QC, saved portal data, upload, processing, publication, public availability, rights, approval, or recipient receipt.
- Preserve existing invalid-release refusal, existing-output refusal, temporary-directory cleanup, and final atomic directory replacement exactly.

## File Structure

- Modify: `src/releaseledger/render.py` — pure HTML renderer, escaping helper, HTML rows, and shared platform-gate tuple.
- Modify: `src/releaseledger/build.py` — add the fifth dossier file within the existing success-only atomic output flow.
- Create: `tests/test_render.py` — direct HTML structure, escaping, gate, portability, and active-markup regression tests.
- Modify: `tests/test_build.py` — assert the fifth output and updated portable manifest file list.
- Modify: `tests/test_cli.py` — assert public `releaseledger build` creates the HTML dossier.
- Modify: `README.md` — document the browser brief and its evidence boundary.

---

### Task 1: Specify the HTML dossier with failing tests

**Files:**
- Create: `tests/test_render.py`
- Modify: `tests/test_build.py`
- Modify: `tests/test_cli.py`

**Interfaces:**
- Consumes: immutable `Release` and `Track` models from `releaseledger.models`.
- Produces: regression tests for `render_release_evidence_html(release: Release) -> str` and a five-file successful dossier.

- [ ] **Step 1: Write a direct renderer test for declared metadata, tracks, gates, and boundary text**

Create `tests/test_render.py` using a two-track `Release` with date and kind. Test the missing public renderer:

```python
evidence_html = render_release_evidence_html(release)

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
```

- [ ] **Step 2: Add an escaping and active-markup regression test**

Create a `Release` whose artist, title, catalog number, label, kind, track title,
duration, and ISRC contain markup-shaped text including `<script>`, `<img>`,
ampersands, and quotes. Parse the resulting document with `html.parser.HTMLParser`.
Assert the text is entity escaped; raw hostile tags are absent; parsed tags do not
include `script`, `img`, `iframe`, `object`, `embed`, `link`, `base`, `form`, or
`a`; and parsed attributes do not include `src`, `href`, `onerror`, or `onclick`.

- [ ] **Step 3: Extend the build test before implementation**

In `tests/test_build.py`, make the exact `BuildResult.files` order and manifest
file list include the new artifact:

```python
[
    "PLATFORM_CHECKLIST.md",
    "RELEASE.md",
    "RELEASE_EVIDENCE.html",
    "manifest.json",
    "tracks.csv",
]
```

Read the generated HTML and assert the local consistency status, both a track
title and a platform gate, and the explicit external-evidence boundary. Leave
the existing invalid-metadata and existing-output assertions unchanged.

- [ ] **Step 4: Extend the CLI integration test before implementation**

In `tests/test_cli.py`, add:

```python
assert (output / "RELEASE_EVIDENCE.html").is_file()
```

to the already-successful `build` test, keeping the expected command-line text
unchanged.

- [ ] **Step 5: Run focused tests to verify the expected failure**

Run: `python -m pytest tests/test_render.py tests/test_build.py tests/test_cli.py -q`

Expected: collection fails because `render_release_evidence_html` is not yet
exported from `releaseledger.render`; build and CLI expectations cannot pass
until the fifth file is added.

- [ ] **Step 6: Commit the test specification**

```bash
git add tests/test_render.py tests/test_build.py tests/test_cli.py
git commit -m "test: specify Releaseledger HTML dossier"
```

### Task 2: Implement a safe local-only HTML renderer

**Files:**
- Modify: `src/releaseledger/render.py`
- Test: `tests/test_render.py`

**Interfaces:**
- Consumes: `Release`, `Track`, the existing date formatter, and one shared tuple of platform-gate names.
- Produces: `render_release_evidence_html(release: Release) -> str` with no external dependency or active content.

- [ ] **Step 1: Share the platform-gate source of truth**

Keep the current gate sequence in one module-level tuple named
`_PLATFORM_CHECKLIST_GATES`. Change `render_platform_checklist` to iterate over
that tuple. The HTML renderer must use the same tuple and generate one static
`UNVERIFIED` row for each gate.

- [ ] **Step 2: Add the HTML escaping helper**

Import the standard-library `html` module and add:

```python
def _html(value: object) -> str:
    return html.escape(str(value), quote=True)
```

Every dynamic value must be passed through `_html` at the interpolation boundary.
Use the existing `_date_text` first for a declared date, then escape its result.

- [ ] **Step 3: Implement the pure renderer**

Add:

```python
def render_release_evidence_html(release: Release) -> str:
    """Render an offline HTML review brief for declared release metadata."""
```

Return a complete lowercase-doctype HTML document with static inline CSS, a
UTF-8 meta declaration, responsive table overflow, readable system fonts,
high-contrast neutral colors, print-safe page margins, and no external assets.
Use only static element and class names. Do not create links, images, scripts,
forms, data attributes, or remote references.

Render a header, a declared metadata table, a declared tracks table, an external
verification table, and a footer boundary. The metadata table always contains
artist, title, catalog number, and label, adding date and kind only when
declared. The track table is ordered by `Track.number` and displays blank cells
for absent duration or ISRC. The external-verification table shows each shared
gate with `UNVERIFIED` and blank evidence/checked-at cells.

- [ ] **Step 4: Render the non-overclaiming status and footer exactly**

Use this visible status text:

```text
DECLARED METADATA INTERNALLY CONSISTENT
```

Use a visible sentence that a locally validated dossier records declared metadata
only and does not prove technical QC, portal saves, uploads, processing,
publication, or public availability. End with a static footer that says no
platform action, release state, rights, approval, or recipient acceptance is
established by the document.

- [ ] **Step 5: Run direct renderer regressions**

Run: `python -m pytest tests/test_render.py -q`

Expected: PASS. If hostile metadata creates an active parsed tag or attribute,
apply `_html` at the string interpolation point rather than weakening the test.

- [ ] **Step 6: Commit the renderer**

```bash
git add src/releaseledger/render.py tests/test_render.py
git commit -m "feat: render Releaseledger HTML dossier"
```

### Task 3: Add the HTML artifact to the atomic dossier and documentation

**Files:**
- Modify: `src/releaseledger/build.py`
- Modify: `README.md`
- Test: `tests/test_build.py`
- Test: `tests/test_cli.py`

**Interfaces:**
- Consumes: `render_release_evidence_html(release: Release) -> str`.
- Produces: a validated five-file Releaseledger dossier with the HTML brief included in `BuildResult.files` and `manifest.json`.

- [ ] **Step 1: Wire the renderer into the existing temporary directory**

Import `render_release_evidence_html` in `src/releaseledger/build.py`. Add
`RELEASE_EVIDENCE.html` immediately after `RELEASE.md` in the immutable
`filenames` tuple. After writing `RELEASE.md`, write:

```python
(temporary_path / "RELEASE_EVIDENCE.html").write_text(
    render_release_evidence_html(release), encoding="utf-8"
)
```

Do not alter validation, output-exists refusal, temporary cleanup, or
`temporary_path.replace(output_path)`.

- [ ] **Step 2: Update the manifest and README**

In `render_manifest`, include `RELEASE_EVIDENCE.html` after `RELEASE.md` in the
static `files` list. In `README.md`, add the HTML brief to the successful build
output list and state that it is self-contained, local-only, and reports all
external gates as `UNVERIFIED`; it is not evidence of release processing or
public availability.

- [ ] **Step 3: Run build and CLI regressions**

Run: `python -m pytest tests/test_build.py tests/test_cli.py -q`

Expected: PASS. Confirm invalid releases still create no output and existing
output directories remain untouched.

- [ ] **Step 4: Commit packaging and documentation**

```bash
git add src/releaseledger/build.py src/releaseledger/render.py README.md tests/test_build.py tests/test_cli.py
git commit -m "feat: include HTML dossier in release builds"
```

### Task 4: Verify distribution behavior and publish the reviewed draft PR

**Files:**
- Verify: `src/releaseledger/render.py`
- Verify: `src/releaseledger/build.py`
- Verify: `tests/test_render.py`
- Verify: `tests/test_build.py`
- Verify: `tests/test_cli.py`
- Verify: `README.md`

**Interfaces:**
- Consumes: the five-file successful dossier and package configuration in `pyproject.toml`.
- Produces: a normal-pushed branch and one draft pull request. No merge, release, publishing, tracking, account action, user-data processing, or platform change occurs.

- [ ] **Step 1: Run the complete suite and static checks**

Run:

```bash
python -m pytest -q
python -m compileall -q src
git diff --check main..HEAD
```

Expected: all tests pass, source compiles, and Git reports no whitespace errors.

- [ ] **Step 2: Exercise a built wheel in a fresh virtual environment**

Build a dependency-free wheel, install it into a new temporary virtual
environment, create a synthetic `release.toml`, run the installed
`releaseledger build`, and assert the exact five output names. Parse the HTML
using `html.parser.HTMLParser` and verify the status text, all six `UNVERIFIED`
gates, no forbidden active tags or attributes, and no output-directory path.

- [ ] **Step 3: Perform a diff-scoped security review**

Review the exact branch diff for markup injection, host-path disclosure,
external resource loading, unsafe file writes, manifest drift, and weakening of
the validation/atomic-build boundary. Confirm every dynamic HTML interpolation
uses `html.escape(str(value), quote=True)` and only the existing validated
release model reaches the HTML build path. Resolve any concrete finding before
push.

- [ ] **Step 4: Push normally and open a draft pull request**

Push `codex/releaseledger-html-brief` normally. Create a draft PR against
`main` titled `feat: add offline Releaseledger HTML dossier`. Include the five
artifact names, local-only boundary, test result, wheel-smoke result, and
security-review result. Do not merge it, mark it ready, publish a package, or
claim release completion.

- [ ] **Step 5: Verify literal GitHub state**

Record the PR URL, `OPEN` state, `isDraft: true`, base `main`, exact head ref
and SHA, mergeability when GitHub provides it, and workflow status. Report only
the observed draft-PR state.

## Plan Self-Review

- Spec coverage: Task 1 fixes user-visible behavior in tests. Task 2 implements
  escaped offline rendering and unchanged platform-gate semantics. Task 3 adds
  the fifth file within the existing validated atomic build and documents it.
  Task 4 verifies source, distribution, security, and GitHub draft state.
- No-placeholder review: every task provides concrete paths, names, exact
  status text, commands, expected behavior, and security boundaries.
- Type consistency: `render_release_evidence_html(release: Release) -> str` is
  defined in Task 2, exercised directly in Task 1, consumed by Task 3, and
  verified through the built package in Task 4.
