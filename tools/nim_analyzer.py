#!/usr/bin/env python3
"""Runs nim-analyzer on the library and checks its own results.

The image is the FROM line of tools/nim-analyzer/Dockerfile. The analyser writes
SARIF and JUnit XML into build/nim-analyzer/. Exit 0 only when the analyser
exited 0 and both files are there, parse, and say that nothing was found:
a missing or unreadable result file is a failure even when the exit code is 0.
"""
import os
import pathlib
import subprocess
import sys
import xml.etree.ElementTree as ET
import json

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCKERFILE = ROOT / "tools" / "nim-analyzer" / "Dockerfile"
OUT = ROOT / "build" / "nim-analyzer"
TARGET = "src/posixglob.nim"


def image():
    for line in DOCKERFILE.read_text().splitlines():
        if line.startswith("FROM "):
            ref = line.split()[1]
            if "@sha256:" not in ref:
                raise SystemExit(f"{DOCKERFILE}: the image is not pinned by digest: {ref}")
            return ref
    raise SystemExit(f"{DOCKERFILE}: no FROM line")


def check_results(out):
    """Returns a list of problems; empty when the results are clean."""
    problems = []
    xml_path, sarif_path = out / "nim-analyzer.xml", out / "nim-analyzer.sarif"
    try:
        suite = ET.parse(xml_path).getroot()
        if suite.tag == "testsuites":
            suite = suite.find("testsuite")
        tests = int(suite.get("tests", "0"))
        bad = int(suite.get("failures", "0")) + int(suite.get("errors", "0"))
        if tests == 0:
            problems.append(f"{xml_path.name}: no test cases")
        if bad:
            problems.append(f"{xml_path.name}: {bad} failing or erroring cases")
    except (OSError, ET.ParseError, AttributeError, ValueError) as e:
        problems.append(f"{xml_path.name}: cannot be read: {e}")
    try:
        sarif = json.loads(sarif_path.read_text())
        if sarif.get("version") != "2.1.0":
            problems.append(f"{sarif_path.name}: version is {sarif.get('version')!r}, not 2.1.0")
        n = sum(len(r.get("results", [])) for r in sarif.get("runs", []))
        if n:
            problems.append(f"{sarif_path.name}: {n} findings")
    except (OSError, ValueError) as e:
        problems.append(f"{sarif_path.name}: cannot be read: {e}")
    return problems


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for f in OUT.glob("nim-analyzer.*"):
        f.unlink()
    uid, gid = os.getuid(), os.getgid()
    cmd = ["docker", "run", "--rm", "--tmpfs", "/tmp", "-e", "HOME=/tmp",
           "--user", f"{uid}:{gid}", "-v", f"{ROOT}:/src:ro", "-v", f"{OUT}:/out",
           image(), "--sarif:/out/nim-analyzer.sarif", "--junit:/out/nim-analyzer.xml", TARGET]
    print("run:", " ".join(cmd[:-4]), "...", TARGET, flush=True)
    code = subprocess.run(cmd, cwd=ROOT).returncode
    problems = check_results(OUT)
    if code != 0:
        problems.insert(0, f"nim-analyzer exited with {code} (1: findings, 2: usage or the project does not compile)")
    for p in problems:
        print("FAIL", p)
    if not problems:
        print("ok   nim-analyzer: no findings in", TARGET)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
