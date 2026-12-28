# Changelog

## Unreleased

- The weekly long fuzz run is on CiNim only; Buildbot was removed from the cluster on 2026-12-27 and its corpus (62 files) is kept in S3. First CiNim run, run `s1_1k3gcv2gcrp`, ended 2026-12-26 14:48 UTC: target `globmatch`, 3601 of 3600 s measured, about 207 M execs, no crash, 62 corpus files restored and 60 saved (the merge keeps the smallest set with the same coverage); read from the report of the CiNim session, not run by this repository. `CONTRIBUTING.md`, `docs/security.md` and the comment of `fuzz-long.yml` say CiNim instead of Buildbot. Not run: a second weekly run.
- The calls of the common workflows move from zystem/ci v0.1.2 to v0.1.3 (`65abc5d`, pinned by hash, tag checked with `git ls-remote` on 2026-12-26). The new workflows `nph.yml` and `nim-analyzer.yml` of v0.1.3 are not used here yet. Not run: `release.yml` on a real tag.
- The jobs `test` and `static` and `fuzz-long.yml` take Nim from the mirror image too: `tools/install_nim.py` reads the first `FROM … AS nim` line of `tools/fuzz/Dockerfile` and copies `/opt/nim` out of the image, so `setup-nim-action` and nim-lang.org are not used any more. CI now runs Nim 2.4.2 (was 2.2.4, which is no longer tested; the mirror has only 2.4.*). Run locally on 2026-12-26 with that Nim: `nimble test` (16 tests), `tools/coverage.py` (src/posixglob.nim 91.0 %, the C shim 100 %; 95.2 % was measured with 2.2.4) and `tools/static.py` pass; the jobs `test` and `static` passed on GitHub on 2026-12-27 (PR 33).
- The image of the short fuzz run (`tools/fuzz/Dockerfile`) takes Nim 2.4.2 from the owner's mirror `ghcr.io/zystem/nim-upstream`, pinned by digest, instead of downloading it from nim-lang.org (which answered 522 on 2026-12-25); `ARG NIM_VERSION` and `ARG NIM_SHA256` are gone, Renovate moves the image. The fuzz target is built with Nim 2.4.2. Run locally on 2026-12-26: the image builds, `fuzz.py --seconds 20` ran 3,161,070 times with no failure. Not run: Renovate on the new Dockerfile.
- `SECURITY.md` and `docs/releasing.md` say that `v0.1.8` is a signed tag, checked with `git tag -v` on 2026-12-25 (`Good "git" signature`, key `SHA256:lW4afK66UsIcTD4xXiwz2vutEsLvEYqYk+pTx+MuPHo`); the GitHub release by `release.yml` is still not run.
- CI has the job `nim-analyzer`: `tools/nim_analyzer.py` runs nim-analyzer 0.2.0 (image pinned by digest in `tools/nim-analyzer/Dockerfile`, tracked by Renovate) on `src/posixglob.nim`, keeps SARIF and JUnit XML in `build/nim-analyzer/`, uploads SARIF to code scanning and fails on a missing or unreadable result file, a failing case or any finding. Run on 2026-12-26 locally and on GitHub (pull request 30 and the push to `main` passed; code scanning has the analysis `nim-analyzer` with 0 results): no finding. Since 2026-12-26 the job is a required check of `main`, with `test`, `static`, `fuzz / tools/fuzz.py` and `dco / Signed-off-by`.
- The calls of the common workflows move from zystem/ci v0.1.1 to v0.1.2 (`39804df`, pinned by hash): the fuzz cache key is made by `tools/cache_key.py`, the short fuzz run sets `vm.mmap_rnd_bits=28`, the Scorecard artifact is `scorecard-results`. Not run: `release.yml` on a real tag.
- The weekly long fuzz run moves from GitHub to Buildbot (the user's own runner, with the corpus kept on the worker), after its first run through `tools/fuzz.py` passed on 2026-12-21: build 1, 3601 of 3600 s measured, 162,701,624 execs, 62 corpus files, no crash. `fuzz-long.yml` has no `schedule:` any more and stays for a run by hand (`workflow_dispatch`); the short run on every pull request stays.
- Dependency updates move from Dependabot to Renovate (`renovate.json`; `.github/dependabot.yml` is removed).
- `renovate.json` takes the shape shared with the other Nim projects (`config:best-practices` and the preset `github>zystem/renovatebot:nim`): the runner label `ubuntu-24.04` is kept, and the Nim version is tracked in the workflows (`nim-version:`) and in `tools/fuzz/Dockerfile` (one `ARG NIM_VERSION`), in one "Nim" pull request; `NIM_SHA256` is written in it by the preset's `tools/nim_sha.py`. The own regex managers and rules are removed. Not run: the preset in a real Renovate run.
- The common workflows are not copied here any more: they are called from [zystem/ci](https://github.com/zystem/ci) v0.1.1 (`cb5dca8`, pinned by hash): `dco.yml` replaces the `signoff` job and `tools/check_signoff.py` (removed), `fuzz-pr-libfuzzer.yml` replaces the `fuzz` job (it runs `tools/fuzz.py` in the image of the new `tools/fuzz/Dockerfile`: clang, libFuzzer, Nim 2.2.4), `scorecard.yml` replaces the own Scorecard job, and the new `release.yml` calls `release-library.yml` on a tag `vX.Y.Z` (checks the signed tag and makes the release with no files). The check names of CI change to `fuzz / tools/fuzz.py` and `dco / Signed-off-by`. `release.yml` has not run on a real release yet.
- Every Nim warning is an error in the code of this repository (`nim.cfg`: tests, fuzz target, example; the installed package is not affected). `tests/junit_support.nim` uses `addExitProc` (the old call was deprecated). `tools/static.py` compiles the C shim with `-Wall -Wextra -Wpedantic -Wshadow -Wconversion -Werror` under clang and gcc.
- `tools/coverage.py` builds the tests with gcc and `--coverage`, reads gcov's JSON, and fails when a file under `src/` has less than 80 % of its lines run (2026-12-20: `src/posixglob.nim` 91.0 % on Nim 2.4.0 and 95.2 % on Nim 2.2.4, which CI uses; the C shim 100 %); CI runs it, and it writes `build/junit/coverage.xml`. New tests: flag names, the platform answer for each flag, case folding and leading directory where the platform has them, an invalid pattern, an empty list.
- `tools/fuzz.py` takes the fifth flag of the contract, `--cache DIR` (optional, default `build/fuzz-cache`): the Nim compiler cache of each target lives in `DIR/nimcache/<target>/` and may be wiped at any time. CI and the weekly workflow pass it.

## 0.1.8 (2026-12-20)

- A release is now only a git tag signed with the maintainer's SSH key (from 0.1.8): `release.yml`, the smoke binary, the SBOM, the attestations, `tools/sbom.py`, `tools/release_assets.py`, `tools/repeatable.py` and `nimble buildRelease` are removed, and the public key is in `docs/allowed_signers`. `v0.1.7` keeps its files.
- `GOVERNANCE.md` names the second maintainer (`Juliesergienko`, write access) and has the table "If one maintainer cannot go on".
- `tools/fuzz.py` now takes the one contract of all repositories: `--seconds N --corpus DIR --crashes DIR --junit FILE`. The corpus lives in `DIR/<target>/` (seeded from `fuzz/corpus/` when empty, merged at the end), crashes go to `--crashes`, and the JUnit file has one case per target with `seconds_requested`, `seconds_measured`, `execs`, `corpus_files`. It exits 1 when a target measured less than 90 % of the seconds asked. The old `--artifacts` flag is gone; the CI and the weekly workflow pass the new flags.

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
