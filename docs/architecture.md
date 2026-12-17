# Architecture

Explanation page. The package has three parts and one external actor.

```text
caller (Nim program)
   |  globMatch(pattern, text, flags)
   v
src/posixglob.nim            maps GlobFlag values to stable bits, builds cstrings
   |  pg_fnmatch(pattern, text, bits)
   v
src/posixglob/fnmatch_shim.c maps the bits to the system's FNM_* macros
   |  fnmatch(pattern, text, native flags)
   v
the system C library         does the matching
```

## Actors and actions

| Actor | Action |
|---|---|
| Caller | calls `globMatch`, `match`, `globMatchAny`, `parseGlobPatterns`, `supports`, `supportedFlags` |
| `posixglob.nim` | translates flags, passes the strings to the shim, turns the C result into a `bool` |
| Shim | calls `fnmatch()` and returns its result |
| C library | matches; the only code that looks inside a pattern |
| Maintainer / CI | build, test, fuzz, release (see [CONTRIBUTING.md](../CONTRIBUTING.md)) |

## Why it is built so

`FNM_*` constants are macros whose values differ between systems, so a Nim `importc` of the numbers would be wrong on some of them. The shim is compiled with the caller's program (no library to install). The package keeps no state, opens no file and no socket, and starts no process.

The external interface is documented in the [reference](reference.md).
