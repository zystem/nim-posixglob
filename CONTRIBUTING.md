# Contributing

Scope: this package is a thin wrapper of the system `fnmatch()`. Extensions (`**`, braces, extglob) are out of scope.

## Build and test

```sh
nimble test
```

It compiles and runs all tests, writes JUnit XML to `build/junit/all.xml`, and checks that file (missing, not closed, no test, or a failed test fails the run). A test is never skipped or loosened to get green; fix the code or the test.

Fuzzing: `python3 -I tools/fuzz.py --seconds 60` builds the libFuzzer target `fuzz/fuzz_globmatch.nim` with clang, replays `fuzz/corpus/` and `fuzz/crashes/`, fuzzes, and writes `build/junit/fuzz.xml`. A crash it finds is mended in the code and its input is copied into `fuzz/crashes/` as a regression case. CI runs a short fuzz on every pull request; `fuzz-long.yml` runs one hour every week.

Other tasks: `nimble testBasic`, `nimble testFreebsd`, `nimble buildRelease` (`nimble tasks` lists them).

A new proc, flag or behaviour needs its line in `docs/reference.md` and a test in the same change.

## Release

The version is in `posixglob.nimble` and the tag is `v<version>`. A release is made only by the owner. On a `v*` tag the GitHub Actions workflow `release.yml` runs the tests, builds the smoke binary and creates the GitHub Release.
