# Changelog

## Unreleased

- `tools/fuzz.py` now takes the one contract of all repositories: `--seconds N --corpus DIR --crashes DIR --junit FILE`. The corpus lives in `DIR/<target>/` (seeded from `fuzz/corpus/` when empty, merged at the end), crashes go to `--crashes`, and the JUnit file has one case per target with `seconds_requested`, `seconds_measured`, `execs`, `corpus_files`. It exits 1 when a target measured less than 90 % of the seconds asked. The old `--artifacts` flag is gone; the CI and the weekly workflow pass the new flags.
- `tools/repeatable.py` builds the release smoke binary three times (twice from this tree, once from a copy in another folder) and fails if the SHA-256 differs; CI runs it. The smoke binary is now built with `--passL:-s`: on Nim 2.2.4 the symbol names held the path from the project folder to the Nim library, so a build in another folder had another SHA-256 (found by this check in CI). Nim also puts a hash of the package name (from the nimble file) into the symbol names, so the copy carries `posixglob.nimble`.
- A release carries the provenance bundle as an asset, `posixglob-basic-linux-amd64.intoto.jsonl` (`tools/release_assets.py`, the same step as in the other projects); the OpenSSF Scorecard check Signed-Releases looks for it. Not run for a release yet.
## 0.1.7 (2026-12-19)

- The SBOM has a `serialNumber` (derived from the tag and the commit), which the attest action needs; `tools/static.py` checks it. The first release run, for `v0.1.7` on `67a62b7`, failed on this at the SBOM attestation step; the tag was moved to the fixed commit.
- The C shim is built with `-fstack-protector-strong` and, when optimizing, `_FORTIFY_SOURCE=2`. OpenSSF Best Practices and Scorecard badges in the README.
- Governance, code of conduct, roadmap, architecture, security model, dependency, secrets, support and releasing documents; DCO sign-off check; clang static analyzer and `nimpretty` check in CI; release workflow writes an SBOM and attests the binary and the SBOM.
- CI moved from Woodpecker to GitHub Actions: tests, short fuzz on pull requests, weekly one-hour fuzz, release, OpenSSF Scorecard, Dependabot for Actions. Renovate configuration removed.
- Fuzz target `fuzz/fuzz_globmatch.nim` (libFuzzer, clang, ASan and UBSan) with a seed corpus and `tools/fuzz.py`.
- Test results are written as JUnit XML (`build/junit/`) and checked after the run.
- A test runs the README try-it program and compares its output.
- Documents added: reference, troubleshooting and FAQ, supported versions, security policy, contributing.

## 0.1.6 (2026-07-03)

- Pattern list helpers: `parseGlobPatterns`, `globMatchAny`.

## 0.1.5 (2026-07-03)

- First public library release.
