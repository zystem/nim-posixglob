# Troubleshooting and FAQ

## By symptom

| You see | Meaning | Do |
|---|---|---|
| `posixglob requires a POSIX-like system with fnmatch().` at compile time | the target has no `fnmatch()` (Windows) | use another package on that system |
| `*` matches `a/b` | `gfPathName` is not set | pass `{gfPathName}` |
| `*` does not match `.env` | `gfPeriod` is set | use a pattern that starts with `.`, or leave the flag out |
| `src/**/x.nim` does not match `src/x.nim`, and with `gfPathName` does not match `src/a/b/x.nim` | `**` is two `*` here, not recursive | see the FAQ below |
| `{a,b}` or `@(a\|b)` never matches | not supported | split the alternatives yourself (`globMatchAny`) |
| `gfCaseFold` has no effect | the system lacks `FNM_CASEFOLD` | check `supports(gfCaseFold)` |
| `false` for a pattern that looks right | a bad pattern (for example an open `[`) gives `false` | fix the pattern |
| Result differs between Linux and macOS | `fnmatch()` is the system's own: edge cases differ | stay in the POSIX subset; see [supported versions](supported-versions.md) |

## FAQ

**Does it support `**`?** No. `fnmatch()` has no `**`. Without `gfPathName` it is two `*`; with `gfPathName` it is the same as `*` and does not cross `/`.

**Why is `*` matching `/` by default?** That is the behaviour of `fnmatch()` without `FNM_PATHNAME`. Set `gfPathName` for path matching.

**Can it walk a directory?** No. It matches one string.

**Why a C file?** `FNM_*` values are macros that differ between systems; the shim maps stable Nim flags to them.

**Is a pattern from a user safe?** The pattern is passed to the system `fnmatch()`; this package adds no limit on its cost. Limit the length of untrusted patterns yourself.
