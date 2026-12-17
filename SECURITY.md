# Security policy

## Supported versions

Only the latest tag (`vX.Y.Z`) gets fixes.

## Report a vulnerability

Use GitHub private vulnerability reporting: <https://github.com/zystem/nim-posixglob/security/advisories/new>. Do not open a public issue for a vulnerability.

Include the version, the system (libc), the pattern and the text. Expect a first answer within 7 days (the project's target; the badge criterion allows 14).

## How a report is handled (coordinated disclosure)

1. The maintainer confirms or rejects the report in the private advisory within 7 days.
2. A fix is prepared in a private fork of the advisory, with a regression test.
3. The fix is released as a new tag within 60 days of the report (earlier for a critical finding). The reporter may publish after the release or after 90 days, whichever is first.
4. The advisory is published with the fixed version, and the reporter is credited unless they ask not to be.

## Published vulnerability data

Fixed vulnerabilities are published as GitHub security advisories: <https://github.com/zystem/nim-posixglob/security/advisories>. None has been published so far (2026-12-17).

## Scope

This package passes patterns and texts to the system `fnmatch()`. A fault in the libc itself is reported to its project; a fault in the Nim wrapper or the C shim is in scope here. The cost of a pattern is the libc's: limit the length of patterns you do not trust.
