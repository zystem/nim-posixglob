#!/usr/bin/env python3
"""Static checks: clang static analyzer on the C shim, and nimpretty format
check on every Nim file. Writes build/junit/static.xml. Exit 0 only if all pass.
"""
import pathlib
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import junit  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent


def run(args):
    return subprocess.run(args, cwd=ROOT, capture_output=True, text=True)


def main():
    cases = []
    r = run(["clang", "--analyze", "-Xclang", "-analyzer-werror",
             "-Xclang", "-analyzer-checker=core,security,unix,deadcode",
             "-Xclang", "-analyzer-output=text",
             "src/posixglob/fnmatch_shim.c", "-o", "/dev/null"])
    cases.append(("clang static analyzer: fnmatch_shim.c",
                  None if r.returncode == 0 else r.stdout + r.stderr))
    for cc in ("clang", "gcc"):
        r = run([cc, "-std=c11", "-fsyntax-only", "-Wall", "-Wextra", "-Wpedantic", "-Werror",
                 "-Wshadow", "-Wconversion", "src/posixglob/fnmatch_shim.c"])
        cases.append((f"{cc} -Wall -Wextra -Wpedantic -Werror: fnmatch_shim.c",
                      None if r.returncode == 0 else r.stdout + r.stderr))
    files = sorted(p for d in ("src", "tests", "fuzz", "examples")
                   for p in (ROOT / d).rglob("*.nim"))
    for f in files:
        rel = f.relative_to(ROOT)
        r = run(["nimpretty", "--backup:off", "--output:/dev/stdout", str(rel)])
        if r.returncode != 0:
            cases.append((f"nimpretty: {rel}", r.stderr or "nimpretty failed"))
        elif r.stdout != f.read_text():
            cases.append((f"nimpretty: {rel}", "not formatted: run nimpretty --backup:off " + str(rel)))
        else:
            cases.append((f"nimpretty: {rel}", None))
    junit.write(ROOT / "build" / "junit" / "static.xml", "static", cases)
    for name, failure in cases:
        print(("FAIL " if failure else "ok   ") + name)
        if failure:
            print(failure)
    return 0 if all(f is None for _, f in cases) else 1


if __name__ == "__main__":
    sys.exit(main())
