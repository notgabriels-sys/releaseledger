# Releaseledger HTML Evidence Brief Design

## Purpose

Releaseledger already turns a valid `release.toml` into a portable Markdown
dossier, CSV rows, a manifest, and a blank platform checklist. Add one
self-contained HTML document so an artist, label, distributor contact, or
collaborator can read the declared release facts and the still-unverified
external gates in a browser without installing an app or accessing a service.

This is a review surface for one locally declared metadata record. It does not
turn Releaseledger into a portal, an editable database, or a release-status
authority.

## Chosen approach

Add `RELEASE_EVIDENCE.html` to a successful `releaseledger build` output. A
pure `render_release_evidence_html(release: Release) -> str` function will
create the document from validated release metadata. `build_dossier` will write
it inside the existing temporary sibling directory before the existing atomic
directory replacement.

The document will contain:

- A header with artist, title, catalog number, label, and any declared date or
  release kind.
- A clear local-only status: `DECLARED METADATA INTERNALLY CONSISTENT`.
- A declared track table with number, title, duration, and ISRC.
- An external-verification table containing the existing six platform gates,
  each labelled `UNVERIFIED` with blank evidence and checked-at fields.
- A visible boundary stating that the document does not prove technical QC,
  saved portal fields, upload, processing, publication, or public availability.

## Non-goals

- No web server, JavaScript, remote font, image, analytics, URL, link, form,
  editable state, account, browser storage, API, platform login, upload,
  notification, release action, or release-status lookup.
- No new validation rule, metadata field, platform requirement, audio check,
  artwork check, rights claim, ISRC verification, or delivery claim.
- No automatic coupling to Mastergate, Coverforge, Handoffpack, or an external
  account. The generated document remains an ordinary portable file that can
  later be included in an explicitly declared Handoffpack inventory.

## Safety and evidence boundary

All dynamic text must be escaped with `html.escape(str(value), quote=True)`
before it enters markup. Dynamic fields are artist, title, catalog number,
label, release date, kind, track number, track title, duration, and ISRC. The
HTML must use only static markup and inline CSS. It must contain no executable
or externally loaded elements.

The HTML must not show absolute machine paths. It has no reason to show the
source file at all. The existing JSON manifest remains responsible for the
source basename and source SHA-256; it must list the new HTML filename.

`build_dossier` must keep its current guard order and behavior:

1. Validate metadata before creating any output.
2. Refuse an existing output directory.
3. Write every generated file inside a fresh temporary sibling directory.
4. Atomically replace the requested output path only once all writes succeed.
5. Remove the temporary directory if any write fails.

The build may create the HTML only after internal metadata validation passes.
It must never interpret a valid local dossier as evidence that a platform gate
has happened.

## File changes

- `src/releaseledger/render.py`: add the HTML renderer, compact HTML helpers,
  and a shared tuple of platform verification gate names so the Markdown and
  HTML surfaces cannot drift.
- `src/releaseledger/build.py`: add `RELEASE_EVIDENCE.html` to the atomic output
  file list and write sequence.
- `tests/test_render.py`: add direct document, escape, source-path, and
  no-active-markup regressions.
- `tests/test_build.py`: assert the fifth output, manifest file list, boundary,
  and existing invalid/overwrite behavior.
- `tests/test_cli.py`: assert a successful public CLI build creates the HTML
  brief.
- `README.md`: document the fifth file and the browser brief's exact limits.

## Verification

- Focused renderer tests first fail because the public renderer does not yet
  exist, then pass after implementation.
- The entire pytest suite passes.
- `python -m compileall -q src` passes.
- A built wheel is installed into a fresh temporary virtual environment and
  used to create a dossier from a synthetic `release.toml`; exactly five output
  files must be present.
- An adversarial local render with markup-shaped metadata and track fields is
  parsed with Python's `html.parser` to confirm no active or external element
  is generated.
- A diff-scoped security review covers the renderer and atomic-build integration
  before the feature is pushed as a draft PR.
