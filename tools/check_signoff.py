#!/usr/bin/env python3
"""Developer Certificate of Origin check: every commit in BASE..HEAD must have a
"Signed-off-by:" line. Commits by dependabot[bot] and renovate[bot] are exempt (a bot
cannot assert the DCO; the maintainer who merges its pull request does).
Usage: check_signoff.py BASE HEAD    Writes build/junit/signoff.xml.
"""
import pathlib
import re
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import junit  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    base, head = sys.argv[1:]
    r = subprocess.run(["git", "log", "--format=%H%x00%an%x00%B%x01", f"{base}..{head}"],
                       cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr)
        return 2
    cases = []
    for rec in r.stdout.split("\x01"):
        rec = rec.strip("\n")
        if not rec:
            continue
        sha, author, body = rec.split("\x00", 2)
        name = f"{sha[:12]} {author}"
        if author in ("dependabot[bot]", "renovate[bot]"):
            cases.append((name + " (bot, exempt)", None))
        elif re.search(r"^Signed-off-by: .+ <.+>$", body, re.M):
            cases.append((name, None))
        else:
            cases.append((name, "no Signed-off-by line (use git commit -s)"))
    if not cases:
        cases.append(("no commits in range", None))
    junit.write(ROOT / "build" / "junit" / "signoff.xml", "signoff", cases)
    for n, f in cases:
        print(("FAIL " if f else "ok   ") + n)
    return 0 if all(f is None for _, f in cases) else 1


if __name__ == "__main__":
    sys.exit(main())
