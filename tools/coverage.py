#!/usr/bin/env python3
"""Statement coverage of the package: builds tests/all.nim with gcc and --coverage, runs it
in a temporary folder, reads the line counts from gcov's JSON output for the files under
src/ (the Nim module and the C shim) and writes build/junit/coverage.xml.

Usage: tools/coverage.py [--min PERCENT] [--junit FILE]

One test case per source file, with the properties lines, covered and percent. A file under
--min percent (default 80) is a failure, and so is a run of the tests that fails or leaves no
counts. Nim code is mapped back to the .nim lines with --lineDir:on. A line of a signature or
of generated code that gcov counts but the tests cannot run is in the count: the number is
what gcov says, not a rounded one.
"""
import argparse
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src"


def run(args, **kw):
    return subprocess.run(args, capture_output=True, text=True, **kw)


def measure(work):
    """Returns (error text or None, {file: {line: count}}) for the files under src/."""
    nimcache = work / "nimcache"
    binary = work / "tests_all"
    r = run(["nim", "c", "--cc:gcc", "--lineDir:on", "--hints:off", f"--nimcache:{nimcache}",
             "--path:src", "--passC:--coverage", "--passL:--coverage", f"--out:{binary}",
             "tests/all.nim"], cwd=ROOT)
    if r.returncode != 0:
        return "build failed:\n" + (r.stdout + r.stderr)[-4000:], {}
    # the tests read files of the repository (README), so they run from its root; their JUnit
    # files go to the folder of the run, not to build/
    r = run([str(binary)], cwd=ROOT, env={**os.environ, "POSIXGLOB_JUNIT_DIR": str(work / "junit")})
    if r.returncode != 0:
        return f"the tests failed (exit {r.returncode}):\n" + (r.stdout + r.stderr)[-4000:], {}
    counts = {}
    gcdas = sorted(nimcache.glob("*.gcda"))
    if not gcdas:
        return "no .gcda file: the tests left no counts", {}
    for gcda in gcdas:
        g = run(["gcov", "--json-format", "--stdout", str(gcda)], cwd=nimcache)
        if g.returncode != 0:
            return f"gcov failed on {gcda.name}:\n" + g.stderr[-2000:], {}
        for f in json.loads(g.stdout)["files"]:
            path = pathlib.Path(f["file"])
            if not path.is_absolute():
                path = (nimcache / path).resolve()
            try:
                rel = str(path.relative_to(ROOT))
            except ValueError:
                continue
            if not path.is_relative_to(SRC):
                continue
            lines = counts.setdefault(rel, {})
            for ln in f["lines"]:
                n = ln["line_number"]
                lines[n] = max(lines.get(n, 0), ln["count"])
    return None, counts


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--min", type=float, default=80.0)
    ap.add_argument("--junit", default=str(ROOT / "build" / "junit" / "coverage.xml"))
    a = ap.parse_args()
    with tempfile.TemporaryDirectory() as d:
        error, counts = measure(pathlib.Path(d))
    expected = ["src/posixglob.nim", "src/posixglob/fnmatch_shim.c"]
    suite = ET.Element("testsuite", name="coverage")
    ok = error is None
    results = []
    for name in expected:
        lines = counts.get(name, {})
        total, covered = len(lines), sum(1 for c in lines.values() if c > 0)
        pct = 100.0 * covered / total if total else 0.0
        failure = None
        if error:
            failure = error
        elif not total:
            failure = "no counts for this file"
        elif pct < a.min:
            failure = f"{pct:.1f} % of {total} lines is under {a.min:g} %; not run: " + \
                ",".join(str(n) for n, c in sorted(lines.items()) if c == 0)
        results.append((name, total, covered, pct, failure))
        ok = ok and failure is None
    suite.set("tests", str(len(results)))
    suite.set("failures", str(sum(1 for r in results if r[4])))
    for name, total, covered, pct, failure in results:
        tc = ET.SubElement(suite, "testcase", name=f"statement coverage {name}")
        props = ET.SubElement(tc, "properties")
        for k, v in (("lines", total), ("covered", covered), ("percent", f"{pct:.1f}")):
            ET.SubElement(props, "property", name=k, value=str(v))
        if failure:
            ET.SubElement(tc, "failure", message="failed").text = failure
    out = pathlib.Path(a.junit)
    out.parent.mkdir(parents=True, exist_ok=True)
    root = ET.Element("testsuites")
    root.append(suite)
    ET.ElementTree(root).write(out, encoding="utf-8", xml_declaration=True)
    for name, total, covered, pct, failure in results:
        print(("FAIL " if failure else "ok   ") + f"{name}: {covered}/{total} lines, {pct:.1f} %")
        if failure:
            print(failure)
    all_total = sum(r[1] for r in results)
    all_cov = sum(r[2] for r in results)
    if all_total:
        print(f"all: {all_cov}/{all_total} lines, {100.0 * all_cov / all_total:.1f} %")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
