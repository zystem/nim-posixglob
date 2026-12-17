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

Dependabot opens a pull request when a pinned action has a new release (`.github/dependabot.yml`). It does not read nimble; there is no Nim dependency to track. The `requires` line in `posixglob.nimble` is the machine-readable list.

## Policy for findings (vulnerabilities and licences)

- A known vulnerability in a build or CI dependency with severity high or critical is fixed or removed within 14 days; medium within 60 days. No release is made while a known high or critical finding is open.
- A dependency must have a licence that allows use in an MIT project. A finding on a licence is handled before the release.
- A finding that does not apply (the vulnerable function is not used) is written down with the reason in the pull request that closes it.
- Static analysis (SAST) findings: a finding of the clang static analyzer fails CI (`tools/static.py`) and is fixed, never suppressed. A finding is fixed within 14 days when it is high severity.
- The OpenSSF Scorecard workflow runs weekly; a check that falls is looked at in the same week.
