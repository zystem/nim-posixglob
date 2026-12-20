# Contributing

Be kind: see the [code of conduct](CODE_OF_CONDUCT.md). Roles and decisions: [GOVERNANCE.md](GOVERNANCE.md).

Scope: this package is a thin wrapper of the system `fnmatch()`. Extensions (`**`, braces, extglob) are out of scope.

## Requirements for an acceptable contribution

- The change is in scope (see [the roadmap](docs/roadmap.md)) and comes as a pull request from a branch.
- Every commit is signed off (`git commit -s`): you assert the [Developer Certificate of Origin](https://developercertificate.org/), that you have the right to contribute the change under the MIT licence. CI fails a pull request whose commits lack `Signed-off-by:` (`tools/check_signoff.py`; `dependabot[bot]` is exempt).
- **Coding standard:** Nim code is formatted by `nimpretty` and checked by CI (`python3 -I tools/static.py`); the C shim must pass the clang static analyzer. Keep the style of the surrounding code. A finding is fixed, never suppressed.
- **Tests:** a major new function or behaviour comes with a test in the same change (automated, in `tests/`); a bug fix comes with a regression test. A test is never skipped or loosened to get green.
- Documents stay true: a new proc, flag or behaviour needs its line in `docs/reference.md`.
- Security reports go through [SECURITY.md](SECURITY.md), not a public issue.

## Build and test

```sh
nimble test
```

It compiles and runs all tests, writes JUnit XML to `build/junit/all.xml`, and checks that file (missing, not closed, no test, or a failed test fails the run). A test is never skipped or loosened to get green; fix the code or the test.

Fuzzing: `python3 -I tools/fuzz.py --seconds 60 --corpus build/fuzz-corpus --crashes build/fuzz-crashes --junit build/junit/fuzz.xml` (the same flags in every repository) builds the libFuzzer target `fuzz/fuzz_globmatch.nim` with clang, replays `fuzz/corpus/` and `fuzz/crashes/`, fuzzes with the corpus in `--corpus` (seeded from `fuzz/corpus/` when empty, merged at the end), and writes `build/junit/fuzz.xml` with one case per target (`seconds_requested`, `seconds_measured`, `execs`, `corpus_files`). It exits 0 only when nothing failed and the run measured at least 90 % of the seconds asked. A crash it finds goes to `--crashes`; it is mended in the code and its input is copied into `fuzz/crashes/` as a regression case. CI runs a short fuzz on every pull request; `fuzz-long.yml` runs one hour every week, until the long run moves to Buildbot.

Repeatable build: `python3 -I tools/repeatable.py` builds the release smoke binary three times (twice from this tree, once from a copy in another folder) and fails if the SHA-256 differs; it writes `build/junit/repeatable.xml`. CI runs it in the `test` job.

Other tasks: `nimble testBasic`, `nimble testFreebsd`, `nimble buildRelease` (`nimble tasks` lists them).

## Release

The version is in `posixglob.nimble` and the tag is `v<version>`. A release is made only by the owner. On a `v*` tag the GitHub Actions workflow `release.yml` runs the tests, builds the smoke binary and creates the GitHub Release.
