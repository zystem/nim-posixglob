#!/usr/bin/env python3
"""Static checks: clang static analyzer on the C shim, and nimpretty format
check on every Nim file. Writes build/junit/static.xml. Exit 0 only if all pass.
"""
import json
import pathlib
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import junit  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent


def run(args):
    return subprocess.run(args, cwd=ROOT, capture_output=True, text=True)


def check_sbom():
    """tools/sbom.py output must have what the attest action requires:
    bomFormat, specVersion and a serialNumber that is a urn:uuid."""
    with tempfile.TemporaryDirectory() as d:
        out = pathlib.Path(d) / "sbom.cdx.json"
        r = run([sys.executable, "-I", "tools/sbom.py", str(out), "v0.0.0", "0" * 7])
        if r.returncode != 0:
            return "tools/sbom.py failed: " + r.stderr
        a = run([sys.executable, "-I", "tools/sbom.py", str(out) + "2", "v0.0.0", "0" * 7])
        bom = json.loads(out.read_text())
        again = json.loads(pathlib.Path(str(out) + "2").read_text())
    if bom.get("bomFormat") != "CycloneDX" or not bom.get("specVersion"):
        return "bomFormat or specVersion is missing"
    if not re.fullmatch(r"urn:uuid:[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}",
                        str(bom.get("serialNumber", ""))):
        return "serialNumber is missing or not a urn:uuid"
    if a.returncode != 0 or bom != again:
        return "the same release gave different files"
    return None


def main():
    cases = []
    r = run(["clang", "--analyze", "-Xclang", "-analyzer-werror",
             "-Xclang", "-analyzer-checker=core,security,unix,deadcode",
             "-Xclang", "-analyzer-output=text",
             "src/posixglob/fnmatch_shim.c", "-o", "/dev/null"])
    cases.append(("clang static analyzer: fnmatch_shim.c",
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
    cases.append(("sbom: fields that actions/attest needs", check_sbom()))
    junit.write(ROOT / "build" / "junit" / "static.xml", "static", cases)
    for name, failure in cases:
        print(("FAIL " if failure else "ok   ") + name)
        if failure:
            print(failure)
    return 0 if all(f is None for _, f in cases) else 1


if __name__ == "__main__":
    sys.exit(main())
