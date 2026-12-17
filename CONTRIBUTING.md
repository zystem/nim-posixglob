# Contributing

Scope: this package is a thin wrapper of the system `fnmatch()`. Extensions (`**`, braces, extglob) are out of scope.

## Build and test

```sh
nimble test
```

It compiles and runs all tests, writes JUnit XML to `build/junit/all.xml`, and checks that file (missing, not closed, no test, or a failed test fails the run). A test is never skipped or loosened to get green; fix the code or the test.

Other tasks: `nimble testBasic`, `nimble testFreebsd`, `nimble buildRelease` (`nimble tasks` lists them).

A new proc, flag or behaviour needs its line in `docs/reference.md` and a test in the same change.

## Release

The version is in `posixglob.nimble` and the tag is `v<version>`. A release is made only by the owner. On a `v*` tag Woodpecker runs the tests, builds the smoke binary and creates the GitHub Release (see `WOODPECKER.md`).
