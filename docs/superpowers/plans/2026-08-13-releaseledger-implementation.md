# Releaseledger implementation plan

> **Implementation note:** Complete each task with test-first development and
> commit the finished, verified work on an isolated branch.

## Task 1: Foundation and validation

**Files:**

- Create: `pyproject.toml`
- Create: `src/releaseledger/__init__.py`
- Create: `src/releaseledger/models.py`
- Create: `src/releaseledger/parser.py`
- Create: `src/releaseledger/validation.py`
- Create: `tests/test_parser.py`
- Create: `tests/test_validation.py`

1. Write failing tests for valid TOML loading and concise validation failures.
2. Run the focused tests to demonstrate the initial failure.
3. Implement immutable release and track models, TOML loading, and validation.
4. Run focused tests, then the full suite.
5. Commit the completed foundation.

## Task 2: Deterministic dossier files

**Files:**

- Create: `src/releaseledger/render.py`
- Create: `src/releaseledger/build.py`
- Create: `tests/test_build.py`

1. Write failing tests for `RELEASE.md`, `tracks.csv`, `manifest.json`, and the
   all-unverified platform checklist.
2. Run the test to demonstrate it fails before implementation.
3. Implement deterministic rendering and safe build-directory creation.
4. Re-run the focused tests, then the full suite.
5. Commit the completed build behavior.

## Task 3: Command line and documentation

**Files:**

- Create: `src/releaseledger/cli.py`
- Create: `tests/test_cli.py`
- Create: `examples/release-example.toml`
- Create: `README.md`

1. Write failing command-line tests for successful checks, JSON output,
   invalid input, and builds.
2. Implement `check` and `build` commands without external mutations.
3. Add a deliberately generic example and concise run instructions.
4. Run the complete suite and an installed-command smoke test.
5. Commit the finished CLI and docs.

## Task 4: Publish the reviewable result

1. Inspect the final diff and test results.
2. Create the GitHub repository, push `main`, then push the feature branch.
3. Open a pull request, inspect checks and mergeability, then merge it.
4. Verify remote `main` against a fresh clone or archive.
5. Start the next independent tool rather than treating one completed project
   as the end of the requested work.
