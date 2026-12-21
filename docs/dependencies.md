# Dependencies

Policy and state on 2026-12-17.

## Runtime

None. The package uses the Nim standard library and the system C library only.

## Build and CI

| Dependency | How it is chosen | Where it is listed |
|---|---|---|
| Nim (`>= 1.6.0`), nimble | the Nim release of the user; CI uses 2.2.4 | `posixglob.nimble`, `.github/workflows/*.yml` |
| clang (fuzz, static analysis) | the runner's packaged version | `tools/fuzz.py`, `tools/static.py` |
| GitHub Actions | pinned by commit hash | `.github/workflows/*.yml` |

## How dependencies are tracked

Renovate (the GitHub app, configured in `renovate.json`) opens a pull request on Mondays before 06:00 UTC when a pinned action has a new release, and keeps the actions pinned by commit hash (`helpers:pinGitHubActionDigests`); the maintainer merges it after the checks pass. Dependabot version updates are not used any more (it does not read nimble either; there is no Nim dependency to track, and Renovate found none in `posixglob.nimble`). GitHub's own vulnerability alerts and security updates stay on as a repository setting. Renovate also tracks the Nim version CI uses (`nim-version` in the workflows and `ARG NIM_VERSION` in `tools/fuzz/Dockerfile`, by regex managers of `renovate.json`) and opens one "Nim" pull request; the `NIM_SHA256` next to it is changed by hand in that pull request, and the image build fails until it is. The runner label `ubuntu-24.04` is not updated by Renovate. Not run yet: Renovate on this configuration. The `requires` line in `posixglob.nimble` is the machine-readable list.

## Policy for findings (vulnerabilities and licences)

- A known vulnerability in a build or CI dependency with severity high or critical is fixed or removed within 14 days; medium within 60 days. No release is made while a known high or critical finding is open.
- A dependency must have a licence that allows use in an MIT project. A finding on a licence is handled before the release.
- A finding that does not apply (the vulnerable function is not used) is written down with the reason in the pull request that closes it.
- Static analysis (SAST) findings: a finding of the clang static analyzer fails CI (`tools/static.py`) and is fixed, never suppressed. A finding is fixed within 14 days when it is high severity.
- The OpenSSF Scorecard workflow runs weekly; a check that falls is looked at in the same week.
