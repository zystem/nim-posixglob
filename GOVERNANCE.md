# Governance

State on 2026-12-20.

## Roles

| Role | Who | Can | Responsibilities |
|---|---|---|---|
| Owner and maintainer | `zystem` (GitHub) | merge to `main`, create tags and releases, change repository settings, handle security reports | keep the package a thin wrapper of `fnmatch()`, keep tests and CI green, answer reports, publish releases |
| Second maintainer | `Juliesergienko` (GitHub), write access since 2026-12-20 | merge a pull request whose checks pass, push a tag, create and close issues | the same as the owner except the settings of the repository and private security reports |
| Contributor | anyone | open issues and pull requests | follow [CONTRIBUTING.md](CONTRIBUTING.md) and the [code of conduct](CODE_OF_CONDUCT.md) |

## Members with access to sensitive resources

Sensitive resources are the repository settings, the release process and private vulnerability reports.

- `zystem`: administrator (owner) of the repository.
- `Juliesergienko`: write access (a personal repository has no role between write and owner).
- No other person has access. GitHub Actions runs with the read-only default token; a job gets more rights only where its workflow file says so.

## How decisions are made

The maintainer decides. A change is proposed as a pull request or an issue, discussed in public there, and merged when the checks pass. The scope rule decides most questions: extensions to `fnmatch()` are out of scope (see [the roadmap](docs/roadmap.md)).

A new person gets elevated access only after the maintainer has reviewed their contributions over time. No such person exists now.

## If one maintainer cannot go on

The project must be able to answer issues, accept changes and release a version within a week of the loss of either maintainer. The bus factor is still 1 for the code (nearly all of it is written by one person); the access is shared. What each task needs, and who can do it:

| Task | What it needs | Who can do it |
|---|---|---|
| create and close issues, label and answer | write access | either |
| review and merge a pull request | write access; the checks pass (the ruleset on `main`) | either |
| make a release | write access to push a tag; the steps in [docs/releasing.md](docs/releasing.md); the tag is signed with an SSH key | either; the tag is signed with the key of whoever makes it, and the key of the second maintainer is already the second line of `docs/allowed_signers` (not yet used for a tag) |
| update the dependencies | Renovate opens the pull requests; merge them | either |
| change the settings of the repository, the rulesets, the security settings, give or take access | admin | the owner only |
| read private vulnerability reports | admin or security manager | the owner only; see [SECURITY.md](SECURITY.md) |

Nothing else is needed: the CI keeps no secret that a person could lose (the signing key of a release stays with the person who owns it), there is no domain name, and the licence (MIT) lets anyone who has the repository fork and continue.

If the **owner** is the one who cannot go on, the second maintainer carries on with write access as above. Taking over the settings and the badge entry needs the owner's account to be handed over or the repository to be transferred (Settings → Transfer ownership); the owner keeps the arrangement for that in a place the second maintainer can reach. Moving the project to an organisation with two owners would remove this single point; it is on the [roadmap](docs/roadmap.md).
