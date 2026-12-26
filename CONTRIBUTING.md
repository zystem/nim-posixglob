# Contributing

Be kind: see the [code of conduct](CODE_OF_CONDUCT.md). Roles and decisions: [GOVERNANCE.md](GOVERNANCE.md).

Scope: this package is a thin wrapper of the system `fnmatch()`. Extensions (`**`, braces, extglob) are out of scope.

## Requirements for an acceptable contribution

- The change is in scope (see [the roadmap](docs/roadmap.md)) and comes as a pull request from a branch.
- Every commit is signed off (`git commit -s`): you assert the [Developer Certificate of Origin](https://developercertificate.org/), that you have the right to contribute the change under the MIT licence. CI fails a pull request whose commits lack `Signed-off-by:` (the shared workflow `dco.yml` of [zystem/ci](https://github.com/zystem/ci); bots are exempt).
- **Coding standard:** Nim code is formatted by `nimpretty` and checked by CI (`python3 -I tools/static.py`); the C shim must pass the clang static analyzer and compile without a warning under clang and gcc (`-Wall -Wextra -Wpedantic -Wshadow -Wconversion -Werror`). Every Nim warning is an error in this repository (`nim.cfg`). Keep the style of the surrounding code. A finding is fixed, never suppressed.
- **nim-analyzer:** CI runs [nim-analyzer](https://github.com/zystem/nim-analyzer) on `src/posixglob.nim` (`python3 -I tools/nim_analyzer.py`, needs Docker; the image is pinned by digest in `tools/nim-analyzer/Dockerfile` and holds its own Nim 2.4.2). It writes SARIF (sent to code scanning) and JUnit XML to `build/nim-analyzer/`, and the job `nim-analyzer` is a required check. A finding is mended in the code, never switched off; a wrong finding is a bug of the analyser. Run on 2026-12-26 with image 0.2.0: no finding, 14 cases pass.
- **Tests:** a major new function or behaviour comes with a test in the same change (automated, in `tests/`); a bug fix comes with a regression test. A test is never skipped or loosened to get green.
- Documents stay true: a new proc, flag or behaviour needs its line in `docs/reference.md`.
- Security reports go through [SECURITY.md](SECURITY.md), not a public issue.

## Build and test

```sh
nimble test
```

It compiles and runs all tests, writes JUnit XML to `build/junit/all.xml`, and checks that file (missing, not closed, no test, or a failed test fails the run). A test is never skipped or loosened to get green; fix the code or the test.

Coverage: `python3 -I tools/coverage.py` builds the tests with gcc and `--coverage`, runs them and fails when a file under `src/` has less than 80 % of its lines run; it needs `gcc` and `gcov`, and writes `build/junit/coverage.xml`. A new line of code comes with a test that runs it.

Fuzzing: `python3 -I tools/fuzz.py --seconds 60 --corpus build/fuzz-corpus --crashes build/fuzz-crashes --cache build/fuzz-cache --junit build/junit/fuzz.xml` (the same flags in every repository; `--cache` holds only the Nim compiler cache and may be wiped at any time) builds the libFuzzer target `fuzz/fuzz_globmatch.nim` with clang, replays `fuzz/corpus/` and `fuzz/crashes/`, fuzzes with the corpus in `--corpus` (seeded from `fuzz/corpus/` when empty, merged at the end), and writes `build/junit/fuzz.xml` with one case per target (`seconds_requested`, `seconds_measured`, `execs`, `corpus_files`). It exits 0 only when nothing failed and the run measured at least 90 % of the seconds asked. A crash it finds goes to `--crashes`; it is mended in the code and its input is copied into `fuzz/crashes/` as a regression case. CI runs a short fuzz on every pull request; the one-hour run every week is on Buildbot (Saturday 06:00 UTC, the same `tools/fuzz.py`); `fuzz-long.yml` is left for a run by hand.

Other tasks: `nimble testBasic`, `nimble testFreebsd` (`nimble tasks` lists them).

## Release

The version is in `posixglob.nimble` and the tag is `v<version>`. A release is made only by the owner (or the second maintainer, with the owner's yes): a git tag signed with an SSH key, nothing else; the steps are in [docs/releasing.md](docs/releasing.md).
