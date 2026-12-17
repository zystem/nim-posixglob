# Changelog

## Unreleased

- CI moved from Woodpecker to GitHub Actions: tests, short fuzz on pull requests, weekly one-hour fuzz, release, OpenSSF Scorecard, Dependabot for Actions. Renovate configuration removed.
- Fuzz target `fuzz/fuzz_globmatch.nim` (libFuzzer, clang, ASan and UBSan) with a seed corpus and `tools/fuzz.py`.
- Test results are written as JUnit XML (`build/junit/`) and checked after the run.
- A test runs the README try-it program and compares its output.
- Documents added: reference, troubleshooting and FAQ, supported versions, security policy, contributing.

## 0.1.6 (2026-07-03)

- Pattern list helpers: `parseGlobPatterns`, `globMatchAny`.

## 0.1.5 (2026-07-03)

- First public library release.
