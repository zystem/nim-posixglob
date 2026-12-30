# Security policy

## Supported versions

Only the latest tag (`vX.Y.Z`) gets fixes.

## Report a vulnerability

Use GitHub private vulnerability reporting: <https://github.com/zystem/nim-posixglob/security/advisories/new>. Do not open a public issue for a vulnerability.

Include the version, the system (libc), the pattern and the text. Expect a first answer within 7 days (the project's target; the badge criterion allows 14).

## How a report is handled (coordinated disclosure)

1. The maintainer confirms or rejects the report in the private advisory within 7 days.
2. A fix is prepared in a private fork of the advisory, with a regression test.
3. The fix is released as a new tag within 60 days of the report (earlier for a critical finding). The reporter may publish after the release or after 90 days, whichever is first.
4. The advisory is published with the fixed version, and the reporter is credited unless they ask not to be.

## Verifying a release

Release tags are signed with the maintainer's SSH key (`git tag -s`), from `v0.1.8`; the tags `v0.1.0` to `v0.1.7` are not signed (`v0.1.8` is the first signed tag; checked on 2026-12-25 with the command below: `Good "git" signature` with the fingerprint printed here; `v0.1.9` (2026-12-30) is the first tag for which `.github/workflows/release.yml` made a GitHub release, with no files, and GitHub shows it as verified; a tag signed with the second maintainer's key: **not run**). The library is distributed as source: a tag is the release, and there is no binary to sign. The public key is in [docs/allowed_signers](docs/allowed_signers) (key type ed25519, fingerprint `SHA256:lW4afK66UsIcTD4xXiwz2vutEsLvEYqYk+pTx+MuPHo`) and in the maintainer's GitHub account (Settings → SSH and GPG keys, as a signing key), so GitHub shows "Verified" on the tag. To check one yourself:

```
git clone https://github.com/zystem/nim-posixglob && cd nim-posixglob
git -c gpg.ssh.allowedSignersFile=docs/allowed_signers tag -v vX.Y.Z
```

The output must say `Good "git" signature` and show the fingerprint above; compare the fingerprint with the one on the maintainer's GitHub profile, since the file in the repository is only as trustworthy as the repository. The file has a second line, the key of the second maintainer, Juliesergienko (`SHA256:CJ6sDaGpNVxXxgfEprcfe2dzmDGtEaJmmhc2vsnVSgU`), written with the principal `*` (any name) so that no personal address is in a public file, and with `namespaces="git"` so that the key is accepted only for git signatures; a tag signed with it must say `Good "git" signature` with that fingerprint. No tag has been signed with it yet: **not run**, and the first one is checked with the command above before it is relied on. A change of the key is announced in the release notes and made in a commit that the previous key signed.

## Published vulnerability data

Fixed vulnerabilities are published as GitHub security advisories: <https://github.com/zystem/nim-posixglob/security/advisories>. None has been published so far (2026-12-17).

## Scope

This package passes patterns and texts to the system `fnmatch()`. A fault in the libc itself is reported to its project; a fault in the Nim wrapper or the C shim is in scope here. The cost of a pattern is the libc's: limit the length of patterns you do not trust.
