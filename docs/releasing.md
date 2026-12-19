# Releasing and verifying a release

How-to page. State on 2026-12-19: the release workflow described here ran for the tag `v0.1.7` (run 50500477101, all steps green, release published 2026-12-19T14:44:46Z). A first run for the same tag, on commit `67a62b7`, failed at the SBOM attestation (the SBOM had no `serialNumber`); the tag was then moved to `e3730ea` after the fix, and no release was made from the first run. Tags up to v0.1.6 were made before the workflow existed and have no attestation. Tags are annotated, not signed.

## Make a release (the maintainer)

1. Update `version` in `posixglob.nimble` and add the section to `CHANGELOG.md` (what changed, including security fixes). The version is `MAJOR.MINOR.PATCH`.
2. Merge to `main` with green checks.
3. Tag `vX.Y.Z` on that commit and push the tag. A release is made only after the owner says so.

On a `v*` tag `release.yml`: runs the tests, builds the smoke binary, writes a CycloneDX software bill of materials (`tools/sbom.py`), attests the binary and the SBOM with GitHub artifact attestations, and creates the GitHub Release with the binary, `sbom.cdx.json`, the provenance bundle `posixglob-basic-linux-amd64.intoto.jsonl` (a Sigstore bundle; the OpenSSF Scorecard check Signed-Releases looks for a file with that ending), `LICENSE` and `NOTICE`. The bundle is an asset from release 0.1.8 (not run yet); for `v0.1.7` it was uploaded by hand on 2026-12-19: the file from `gh attestation download`, which holds the three attestations of that binary (the SBOM, and the provenance of the first and of the second run). The release identifier is the tag; every asset is named after it or attached to its release.

## Verify a release (a user)

The source: the tag's commit on GitHub is the release. The binary and the SBOM carry signed provenance:

```sh
gh attestation verify posixglob-basic-linux-amd64 --repo zystem/nim-posixglob
gh attestation verify sbom.cdx.json --repo zystem/nim-posixglob
```

A good result says the file was built by the workflow `.github/workflows/release.yml` of `zystem/nim-posixglob` from the tag. That statement names the person or process that authored the release: the workflow identity, not a person. Checked for `v0.1.7` on 2026-12-19: both commands above exit with code 0 (the binary, and the binary with `--predicate-type https://cyclonedx.org/bom` for the SBOM). The text that `gh attestation verify` prints was not captured (it prints nothing when it does not run in a terminal), so no output is recorded here. SHA-256 of `posixglob-basic-linux-amd64` in that release: `8f089a9888b2cb3bfb8950b4eb5c0eda77e5b9dc399b49be691e57a4d2e76704`. Not run: verification of the SBOM file itself as a subject, and any platform other than Linux x86-64.

Compare the SHA-256 of the file with `sha256sum`; the attestation contains the same digest.

The build is checked for repeatability in CI on every change (`tools/repeatable.py`): the smoke binary built three times, once from a copy in another folder, has one SHA-256 for one compiler. The binary is built with `--passL:-s` (symbols stripped): without it, Nim 2.2.4 puts the path from the project folder to the Nim library into the symbol names, and a build in another folder differs (found in CI on 2026-12-19). `v0.1.7` was built without `-s`; its SHA-256 is `8f089a98…` and two builds in CI from the tree of that commit gave the same file, but a build in another folder was not the same. A different Nim version gives a different file, so compare a downloaded release with the release's own digest, not with a local build. Not checked: other compilers (gcc versions), other platforms.
