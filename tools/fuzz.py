#!/usr/bin/env python3
"""Build and run the globMatch fuzz target (clang + libFuzzer), write JUnit XML.

Usage: tools/fuzz.py [--seconds N] [--junit FILE] [--artifacts DIR]

Runs the seed corpus and the saved crashes first (they must pass), then fuzzes
for N seconds (default 60). Exit code 0 only when every step passed.
The time that really ran is read from libFuzzer's own "Done N runs in S
second(s)" line and written to the XML.
"""
import argparse
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"
BINARY = BUILD / "fuzz_globmatch"


def run(args, **kw):
    return subprocess.run(args, cwd=ROOT, capture_output=True, text=True, **kw)


def build():
    out = run([
        "nim", "c", "--cc:clang", "--noMain:on", "--mm:orc", "-d:useMalloc",
        "-d:danger", "--panics:on", "--nimcache:build/nimcache/fuzz",
        "--path:src",
        "--passC:-fsanitize=fuzzer-no-link,address,undefined -g",
        "--passL:-fsanitize=fuzzer,address,undefined",
        "--hints:off", "--verbosity:0", f"--out:{BINARY}",
        "fuzz/fuzz_globmatch.nim",
    ])
    return out.returncode == 0, out.stdout + out.stderr


def fuzz(seconds, artifacts, crashes):
    artifacts.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as work:
        corpus = pathlib.Path(work) / "corpus"
        shutil.copytree(ROOT / "fuzz" / "corpus", corpus)
        started = time.monotonic()
        out = run([
            str(BINARY), f"-max_total_time={seconds}", "-max_len=128",
            "-timeout=5", f"-artifact_prefix={artifacts}/",
            str(corpus), str(crashes),
        ])
        wall = time.monotonic() - started
        # keep what the run found that is new
        for f in corpus.iterdir():
            shutil.copy(f, artifacts / ("corpus-" + f.name))
    text = out.stdout + out.stderr
    m = re.search(r"Done (\d+) runs in (\d+) second", text)
    runs, ran = (int(m.group(1)), int(m.group(2))) if m else (0, 0)
    return out.returncode == 0 and m is not None, text, runs, ran, wall


def replay(files):
    """Run the target once over each file; any non-zero exit is a failure."""
    bad = []
    for f in files:
        r = run([str(BINARY), "-runs=1", str(f)])
        if r.returncode != 0:
            bad.append((f.name, r.stdout + r.stderr))
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seconds", type=int, default=60)
    ap.add_argument("--junit", default=str(BUILD / "junit" / "fuzz.xml"))
    ap.add_argument("--artifacts", default=str(BUILD / "fuzz-artifacts"))
    a = ap.parse_args()
    BUILD.mkdir(exist_ok=True)
    cases = []  # (name, failure text or None, seconds)

    ok, log = build()
    cases.append(("build", None if ok else log, 0))
    if ok:
        crashes = ROOT / "fuzz" / "crashes"
        crashes.mkdir(exist_ok=True)
        saved = sorted(p for p in crashes.iterdir()
                       if p.is_file() and not p.name.startswith("."))
        seeds = sorted((ROOT / "fuzz" / "corpus").iterdir())
        for name, files in (("replay seed corpus", seeds), ("replay saved crashes", saved)):
            bad = replay(files)
            cases.append((f"{name} ({len(files)} files)",
                          None if not bad else "\n".join(f"{n}\n{t}" for n, t in bad), 0))
        passed, text, runs, ran, wall = fuzz(a.seconds, pathlib.Path(a.artifacts), crashes)
        cases.append((f"fuzz {runs} runs in {ran} s (asked {a.seconds} s)",
                      None if passed else text[-4000:], wall))

    suite = ET.Element("testsuite", name="fuzz_globmatch", tests=str(len(cases)),
                       failures=str(sum(1 for _, f, _ in cases if f)))
    for name, failure, secs in cases:
        tc = ET.SubElement(suite, "testcase", name=name, time=f"{secs:.3f}")
        if failure:
            ET.SubElement(tc, "failure", message="failed").text = failure
    root = ET.Element("testsuites")
    root.append(suite)
    path = pathlib.Path(a.junit)
    path.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)
    for name, failure, _ in cases:
        print(("FAIL " if failure else "ok   ") + name)
    return 0 if all(f is None for _, f, _ in cases) else 1


if __name__ == "__main__":
    sys.exit(main())
