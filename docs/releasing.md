# Releasing and verifying a release

How-to page. State on 2026-12-17: the release workflow described here **has not been run for a tag yet** (the last tag, v0.1.6, was made before it existed).

## Make a release (the maintainer)

1. Update `version` in `posixglob.nimble` and add the section to `CHANGELOG.md` (what changed, including security fixes). The version is `MAJOR.MINOR.PATCH`.
2. Merge to `main` with green checks.
3. Tag `vX.Y.Z` on that commit and push the tag. A release is made only after the owner says so.

On a `v*` tag `release.yml`: runs the tests, builds the smoke binary, writes a CycloneDX software bill of materials (`tools/sbom.py`), attests the binary and the SBOM with GitHub artifact attestations, and creates the GitHub Release with the binary, `sbom.cdx.json`, `LICENSE` and `NOTICE`. The release identifier is the tag; every asset is named after it or attached to its release.

## Verify a release (a user)

The source: the tag's commit on GitHub is the release. The binary and the SBOM carry signed provenance:

```sh
gh attestation verify posixglob-basic-linux-amd64 --repo zystem/nim-posixglob
gh attestation verify sbom.cdx.json --repo zystem/nim-posixglob
```

A good result says the file was built by the workflow `.github/workflows/release.yml` of `zystem/nim-posixglob` from the tag. That statement names the person or process that authored the release: the workflow identity, not a person. The output has not been recorded yet because no tag has been released with the workflow.

Compare the SHA-256 of the file with `sha256sum`; the attestation contains the same digest.
