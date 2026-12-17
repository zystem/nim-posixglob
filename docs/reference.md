# Reference

Module `posixglob`. Every proc returns a plain value; none raises. Matching is by the system `fnmatch()`.

## Procs

| Proc | Returns | Notes |
|---|---|---|
| `globMatch(pattern, text, flags = {})` | `bool` | `true` when `text` matches `pattern`. A bad pattern and a non-match both give `false`. |
| `match(pattern, text, flags = {})` | `bool` | Alias of `globMatch`. |
| `parseGlobPatterns(patterns, separator = ',')` | `seq[string]` | Splits a list, strips each item, drops empty items. Not glob syntax. |
| `globMatchAny(patterns, text, flags = {})` | `bool` | `true` when at least one pattern matches. An empty list gives `false`. |
| `supports(flag)` | `bool` | `true` when this system defines the matching `FNM_*` macro. |
| `supportedFlags()` | `set[GlobFlag]` | All flags for which `supports` is `true`. |

## Flags

Default: no flag. Then `*` and `?` match `/` and a leading `.`, a backslash escapes the next character, and the match is case-sensitive.

| Flag | `fnmatch()` flag | Effect | Portable |
|---|---|---|---|
| `gfNoEscape` | `FNM_NOESCAPE` | backslash is an ordinary character | POSIX |
| `gfPathName` | `FNM_PATHNAME` | `/` is matched only by a literal `/` | POSIX |
| `gfPeriod` | `FNM_PERIOD` | a leading `.` is matched only by a literal `.` | POSIX |
| `gfCaseFold` | `FNM_CASEFOLD` | case-insensitive | no: libc extension |
| `gfLeadingDir` | `FNM_LEADING_DIR` | a pattern that matches a leading directory part matches | no: libc extension |

A flag that the system does not define is ignored without an error. Check with `supports()` before relying on `gfCaseFold` or `gfLeadingDir`.

## Behaviour and limits

- Strings are bytes. A NUL byte in a pattern or text ends it (the strings are passed to C as `cstring`).
- Patterns are not compiled or cached: each call calls `fnmatch()`.
- Time and memory are those of the system `fnmatch()`. A pattern with many `*` can be slow on some libc: this package adds no limit.
- Not supported, by design: `**`, `{a,b}`, `@(...)`, `!(...)`. They are matched as ordinary characters or as repeated `*`.
- Thread safety: no global state in this package.
- Systems without `fnmatch()` (Windows) fail at compile time.
