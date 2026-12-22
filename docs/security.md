# Security

Explanation page. What you can and cannot expect, the threats considered, and why the requirements are met.

## What you can expect

- Matching is done by the system `fnmatch()`. The package adds no matching code of its own.
- No memory is kept between calls, no file, network or process is used.
- A wrong or hostile pattern returns `false` or a normal result; it must not crash the program. The fuzz target checks this under AddressSanitizer and UndefinedBehaviorSanitizer on every pull request (180 s) and weekly on Buildbot (3600 s, Saturday 06:00 UTC).

## What you cannot expect

- A limit on the time a pattern takes. A pattern with many `*` can be slow on some libc: the cost is the libc's. Limit the length of patterns you do not trust.
- Handling of a NUL byte inside a string: it ends the string (the strings are C strings).
- The same answers on all systems for edge cases outside POSIX (`gfCaseFold`, `gfLeadingDir`).

## Attack surface and threats (threat model)

| Entry point | Who controls it | Threat | Measure |
|---|---|---|---|
| `pattern`, `text` arguments | the caller's data, possibly an attacker | crash or memory error in the wrapper or shim | no manual memory handling; fuzzing with ASan and UBSan; clang static analyzer on the shim |
| the same | the same | long run time (denial of service) | not prevented here; documented above |
| `flags` | the caller | undefined flag bits | flags are a Nim `set`; unknown platform flags are ignored |
| the C library | the system | a fault in `fnmatch()` | reported to the libc project; out of scope |
| build and release | the maintainer, GitHub Actions | a changed dependency or workflow | actions pinned by hash, read-only token, [dependency policy](dependencies.md), [secrets policy](secrets.md) |

## Assurance case

| Claim | Why it holds |
|---|---|
| The wrapper returns what `fnmatch()` returns | the shim passes the strings and mapped flags and returns the result; tests compare a table derived from the FreeBSD libc regression test |
| The wrapper does not corrupt memory on any input | the input is passed as `cstring` of a Nim string (always NUL-terminated); the fuzz target runs millions of inputs under ASan and UBSan with no finding (9.7 million runs on 2026-12-17) |
| The documents are true | a test runs the README try-it program and compares its output |
| A release is what the maintainer tagged | a release is a git tag signed with the maintainer's SSH key; a user checks it with `git tag -v` (see [releasing](releasing.md) and [SECURITY.md](../SECURITY.md#verifying-a-release)); the library is source only, so there is no file to build or sign |

Secure design principles that apply: least privilege (read-only CI token, no network, no files), economy of mechanism (about 100 lines of Nim and 70 of C), fail-safe defaults (an invalid pattern gives `false`), open design (all in the repository).
