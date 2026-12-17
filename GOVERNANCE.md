# Governance

State on 2026-12-17.

## Roles

| Role | Who | Can | Responsibilities |
|---|---|---|---|
| Maintainer | `zystem` (GitHub), the only maintainer | merge to `main`, create tags and releases, change repository settings, handle security reports | keep the package a thin wrapper of `fnmatch()`, keep tests and CI green, answer reports, publish releases |
| Contributor | anyone | open issues and pull requests | follow [CONTRIBUTING.md](CONTRIBUTING.md) and the [code of conduct](CODE_OF_CONDUCT.md) |

## Members with access to sensitive resources

Sensitive resources are the repository settings, the release process and private vulnerability reports.

- `zystem`: administrator of the repository.
- No other person has access. GitHub Actions runs with the read-only default token; a job gets more rights only where its workflow file says so.

## How decisions are made

The maintainer decides. A change is proposed as a pull request or an issue, discussed in public there, and merged when the checks pass. The scope rule decides most questions: extensions to `fnmatch()` are out of scope (see [the roadmap](docs/roadmap.md)).

A new person gets elevated access only after the maintainer has reviewed their contributions over time. No such person exists now.

## Continuity

This is a one-maintainer project: its bus factor is 1 and nobody else can create a release or change the settings. It is stated so on purpose. The licence (MIT) lets anyone fork and continue, and the repository has no secret that a fork would need. A second administrator has not been named; naming one is on the [roadmap](docs/roadmap.md).
