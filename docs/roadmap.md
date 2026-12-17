# Roadmap

State on 2026-12-17. For about the next 12 months.

## Will do

- Keep the package a thin wrapper of the system `fnmatch()`: same flags, same results as the libc.
- Run the tests on more systems (musl, FreeBSD, macOS), as far as CI runners exist. Today only Linux/glibc is run; see [supported versions](supported-versions.md).
- Measure and publish test coverage of the Nim and C code.
- Name a second administrator, so that a release does not depend on one person.
- Keep dependencies of the build current (see [dependencies](dependencies.md)).

## Will not do

- Extensions that `fnmatch()` does not have: `**`, `{a,b}`, `@(...)`, `!(...)`. A separate package is the place for them.
- Windows support.
- Walking directories.
