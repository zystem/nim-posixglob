# Security policy

## Supported versions

Only the latest tag (`vX.Y.Z`) gets fixes.

## Report a vulnerability

Use GitHub private vulnerability reporting: <https://github.com/zystem/nim-posixglob/security/advisories/new>. Do not open a public issue for a vulnerability.

Include the version, the system (libc), the pattern and the text. Expect a first answer within 7 days. A fix is released as a new tag, and the advisory is published after it.

## Scope

This package passes patterns and texts to the system `fnmatch()`. A fault in the libc itself is reported to its project; a fault in the Nim wrapper or the C shim is in scope here. The cost of a pattern is the libc's: limit the length of patterns you do not trust.
