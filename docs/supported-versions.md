# Supported versions

State on 2026-12-17.

| Item | Declared | Run |
|---|---|---|
| Nim | `nim >= 1.6.0` (`posixglob.nimble`) | tests run on Nim 2.4.0 (a developer machine, 2026-12-17) and on Nim 2.2.4 (GitHub Actions, `ubuntu-24.04`; the release run of 2026-12-19 passed the tests). Nim 1.6 and 2.0: not run |
| Linux, glibc | yes | run (Nim 2.4.0, 2026-12-17; CI image) |
| Linux, musl (Alpine) | yes | not run |
| FreeBSD, OpenBSD, NetBSD | yes | not run |
| macOS | yes | not run |
| Windows | no | not applicable |

The package is released as git tags `vX.Y.Z`; only the latest tag gets fixes. The version is in `posixglob.nimble`.
