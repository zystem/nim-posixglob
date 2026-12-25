# Releasing and verifying a release

How-to page. Rule from 2026-12-20: a release of this library is a git tag signed with the maintainer's SSH key, and nothing else. It is distributed as source (nimble takes the tag from the repository), so there is no binary, archive, SBOM or attestation to make. Tags from `v0.1.8` on are signed. `v0.1.7` stays as it was released on 2026-12-19: an unsigned annotated tag with a GitHub Release that holds a smoke binary, its SBOM, the provenance bundle and `LICENSE` and `NOTICE`; those files were made by a workflow that no longer exists. Tags up to `v0.1.6` have no files and are not signed. `v0.1.8` (2026-12-20) is the first signed tag: on 2026-12-25 `git tag -v v0.1.8` said `Good "git" signature` with the ED25519 key `SHA256:lW4afK66UsIcTD4xXiwz2vutEsLvEYqYk+pTx+MuPHo`. It has no GitHub release, because the workflow of step 5 did not exist then; steps 1 to 4 were run for it (GitHub shows the tag as verified: the API said `verified: true`, reason `valid`, on 2026-12-25), step 5 is **not run**.

## Make a release (the maintainer, or the second maintainer)

A release is made only after the owner says so. Whoever makes it needs write access and a key listed in `docs/allowed_signers` (a second maintainer adds their own key there in a pull request first).

1. Update `version` in `posixglob.nimble` and add the section to `CHANGELOG.md` (what changed, including security fixes). The version is `MAJOR.MINOR.PATCH`.
2. Merge to `main` with green checks (`nimble test`, the fuzz, static and DCO checks).
3. Sign and push the tag on that commit (the local `git config` of this repository has `gpg.format ssh`, `user.signingkey` and `tag.gpgsign true`):

```sh
git checkout main && git pull --ff-only
git tag -s vX.Y.Z -m "vX.Y.Z"
git tag -v vX.Y.Z
git push origin vX.Y.Z
```

4. Check that GitHub shows "Verified" on the tag (the public key is a signing key of the maintainer's account).
5. The workflow `.github/workflows/release.yml` starts on the tag: it runs CI, then the shared workflow `release-library.yml` of [zystem/ci](https://github.com/zystem/ci) (pinned by hash) fails unless the tag is annotated, SSH-signed by a key of `docs/allowed_signers` and on the default branch, and makes the GitHub release with the notes of `CHANGELOG.md` and **no files**. This workflow is **not run** on a real release of this repository yet (it ran on zystem/ci v0.1.0 and v0.1.1); after the next release check that the release page exists and has no assets.

No GitHub Release object with files is made.

## Verify a release (a user)

See [SECURITY.md](../SECURITY.md#verifying-a-release): `git tag -v` with `docs/allowed_signers` must say `Good "git" signature` and show the fingerprint printed there.
