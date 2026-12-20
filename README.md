# posixglob

[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/18308/badge)](https://www.bestpractices.dev/projects/18308)
[![OpenSSF Scorecard](https://api.securityscorecards.dev/projects/github.com/zystem/nim-posixglob/badge)](https://scorecard.dev/viewer/?uri=github.com/zystem/nim-posixglob)

Match a string against a POSIX shell-style glob pattern in Nim, using the system `fnmatch()`.

## When to use it, and when not

Use it when you need exactly what the C library's `fnmatch()` does (`*`, `?`, `[abc]`, `[a-z]`, `[!abc]`) and you want the same answer as the shell on that system.

Do **not** use it when you need:

- `**`, `{a,b}`, `@(a|b)`, `!(a)` or other Bash/Git extensions. They are not in `fnmatch()` and this package will not add them. Use a package with its own matcher.
- Windows. There is no `fnmatch()` there.
- Walking directories. This package only matches one string against one pattern.

## How it is built

```text
your Nim code --> posixglob.nim --> fnmatch_shim.c --> libc fnmatch()
  (globMatch)      (flags set)      (FNM_* macros)      (the match)
```

The C shim exists because `FNM_*` are macros, not symbols, and their values differ between systems. Nim compiles the shim together with your program. There is no library to install.

## Try it

Needs only Nim (2.x) and a POSIX system. From a checkout:

```sh
nim c -r --path:src examples/basic.nim
```

It prints (compiler lines are cut with `--hints:off --verbosity:0`):

<!-- try-it-output -->
```text
true
false
false
true
```

The four lines answer, in order: `*.nim` against `main.nim`; `src/*.nim` against `src/app/main.nim` with `gfPathName`; `[!0-9]*.nim` against `1main.nim`; a parsed list `dev-*, ops-*` against `ops-tool`. The tests run this program and compare its output with the block above.

Next: [usage](#usage), then the [reference](docs/reference.md).

## Install

| Way | For | Command |
|---|---|---|
| Nimble from Git | your project (production) | `nimble install https://github.com/zystem/nim-posixglob` |
| Nimble from a checkout | development and tests | `nimble install` in the checkout |
| Source copy | not recommended | copy `src/posixglob.nim` and `src/posixglob/` together |

Pin a version in your `.nimble` file (`requires "posixglob == 0.1.8"`); see [supported versions](docs/supported-versions.md).

## Usage

```nim
import posixglob

if globMatch("*.nim", "main.nim"):
  echo "match"
```

With flags:

```nim
import posixglob

# Slash must be matched explicitly.
doAssert globMatch("src/*.nim", "src/main.nim", {gfPathName})
doAssert not globMatch("src/*.nim", "src/app/main.nim", {gfPathName})

# Leading dot must be matched explicitly.
doAssert not globMatch("*", ".env", {gfPeriod})
doAssert globMatch(".*", ".env", {gfPeriod})
```

`gfCaseFold` and `gfLeadingDir` are libc extensions. Ask first:

```nim
if supports(gfCaseFold):
  doAssert globMatch("a", "A", {gfCaseFold})
```

A comma-separated list is application syntax, not glob syntax. `parseGlobPatterns()` splits it (items are stripped, empty items dropped) and `globMatchAny()` tests all of them:

```nim
let patterns = parseGlobPatterns("dev-*,ops-*,repo-?")
doAssert globMatchAny(patterns, "ops-tool")
```

## Glossary

- **glob / pattern**: a string with wildcards such as `*.nim`.
- **fnmatch()**: the C library function that matches a string against a glob.
- **FNM_\* flags**: options of `fnmatch()`. Here they are the `GlobFlag` values.
- **shim**: the small C file that maps the Nim flags to the system's `FNM_*` values.

## Documents

| I want to... | Read |
|---|---|
| know what every proc, flag and default does | [Reference](docs/reference.md) |
| fix a surprising result | [Troubleshooting and FAQ](docs/troubleshooting.md) |
| know which Nim and systems are covered, and what was run | [Supported versions](docs/supported-versions.md) |
| see what changed | [Changelog](CHANGELOG.md) |
| report a vulnerability | [Security policy](SECURITY.md) |
| contribute and run the tests | [Contributing](CONTRIBUTING.md), [Governance](GOVERNANCE.md) |
| understand the design and the security model | [Architecture](docs/architecture.md), [Security](docs/security.md), [Roadmap](docs/roadmap.md) |
| make or verify a release | [Releasing](docs/releasing.md), [Support](docs/support.md) |
| see how dependencies and secrets are handled | [Dependencies](docs/dependencies.md), [Secrets](docs/secrets.md) |
| see which kind of page each document is | [Index](docs/README.md) |

## License

MIT for the package code. The FreeBSD-derived test cases are BSD-2-Clause and are used only as test data (see `NOTICE`).
