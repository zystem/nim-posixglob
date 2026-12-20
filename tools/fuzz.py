#!/usr/bin/env python3
"""Build and run the fuzz targets (clang + libFuzzer), write JUnit XML.

Usage: tools/fuzz.py --seconds N --corpus DIR --crashes DIR [--cache DIR] --junit FILE

The same contract in every repository. For each target (one: globmatch):
  - DIR/<target>/ of --corpus holds the corpus that outlives the run. When it is
    empty, the seed corpus of the repository (fuzz/corpus/) is copied in. At the
    end the corpus is merged (libFuzzer -merge=1) so that it does not grow forever.
  - DIR/<target>/ of --crashes gets every failing input.
  - The seed corpus and the saved crashes of the repository (fuzz/crashes/) are
    replayed first; they must pass.
  - --cache DIR (optional, default build/fuzz-cache) is a folder that outlives the run but
    may be wiped at any time: the Nim compiler cache of each target lives in DIR/nimcache/<target>/,
    nothing else (the package has no dependencies to fetch). A wiped cache only makes the next
    run slower. Nothing is put into --corpus or HOME.
  - The JUnit file has one test case per target, with the properties
    seconds_requested, seconds_measured, execs and corpus_files. A crash is a
    failure; a target that did not run is an error.
Exit code 0 only when no target failed and each one measured at least 90 % of the
seconds asked. The measured time is read from libFuzzer's own "Done N runs in S
second(s)" line. Before the ASan build it stops when vm.mmap_rnd_bits is above 28.
No network and no secret is used; nothing is kept outside the given folders and build/.
"""
import argparse
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"
MIN_SHARE = 0.9
MAX_MMAP_RND_BITS = 28

# target name -> (Nim source, binary)
TARGETS = {"globmatch": ("fuzz/fuzz_globmatch.nim", BUILD / "fuzz_globmatch")}


def run(args, **kw):
    return subprocess.run(args, cwd=ROOT, capture_output=True, text=True, **kw)


def check_mmap_rnd_bits():
    """Old libasan crashes at start now and then when the value is above 28."""
    try:
        bits = int(pathlib.Path("/proc/sys/vm/mmap_rnd_bits").read_text())
    except (OSError, ValueError):
        print("note: vm.mmap_rnd_bits is not readable here, not checked", file=sys.stderr)
        return True
    if bits > MAX_MMAP_RND_BITS:
        print(f"error: vm.mmap_rnd_bits is {bits}, above {MAX_MMAP_RND_BITS}: an ASan "
              "binary crashes at start. Ask the owner to set it to 28.", file=sys.stderr)
        return False
    return True


def build(source, binary, nimcache):
    out = run([
        "nim", "c", "--cc:clang", "--noMain:on", "--mm:orc", "-d:useMalloc",
        "-d:danger", "--panics:on", f"--nimcache:{nimcache}",
        "--path:src",
        "--passC:-fsanitize=fuzzer-no-link,address,undefined -g",
        "--passL:-fsanitize=fuzzer,address,undefined",
        "--hints:off", "--verbosity:0", f"--out:{binary}", source,
    ])
    return out.returncode == 0, out.stdout + out.stderr


def replay(binary, files):
    """Run the target once over each file; any non-zero exit is a failure."""
    bad = []
    for f in files:
        r = run([str(binary), "-runs=1", str(f)])
        if r.returncode != 0:
            bad.append(f"{f.name}\n{r.stdout}{r.stderr}")
    return bad


def files_in(d):
    return sorted(p for p in d.iterdir() if p.is_file() and not p.name.startswith("."))


def fuzz_target(name, source, binary, seconds, corpus_root, crashes_root, cache_root):
    """Returns (failure text or None, error text or None, execs, measured, corpus_files)."""
    corpus = corpus_root / name
    crashes = crashes_root / name
    corpus.mkdir(parents=True, exist_ok=True)
    crashes.mkdir(parents=True, exist_ok=True)
    seeds_dir = ROOT / "fuzz" / "corpus"
    if not files_in(corpus):
        for f in files_in(seeds_dir):
            shutil.copy(f, corpus / f.name)

    nimcache = cache_root / "nimcache" / name
    nimcache.mkdir(parents=True, exist_ok=True)
    ok, log = build(source, binary, nimcache)
    if not ok:
        return None, "build failed:\n" + log[-4000:], 0, 0, 0

    saved_dir = ROOT / "fuzz" / "crashes"
    saved_dir.mkdir(exist_ok=True)
    bad = replay(binary, files_in(seeds_dir)) + replay(binary, files_in(saved_dir))
    if bad:
        return "replay failed:\n" + "\n".join(bad), None, 0, 0, len(files_in(corpus))

    r = run([str(binary), f"-max_total_time={seconds}", "-max_len=128", "-timeout=5",
             f"-artifact_prefix={crashes}/", str(corpus), str(saved_dir)])
    text = r.stdout + r.stderr
    m = re.search(r"Done (\d+) runs in (\d+) second", text)
    execs, measured = (int(m.group(1)), int(m.group(2))) if m else (0, 0)
    if r.returncode != 0 or m is None:
        return text[-4000:], None, execs, measured, len(files_in(corpus))

    # merge: keep only the inputs that add coverage, so the corpus does not grow forever
    with tempfile.TemporaryDirectory(dir=corpus_root) as tmp:
        merged = pathlib.Path(tmp) / "merged"
        merged.mkdir()
        r = run([str(binary), "-merge=1", str(merged), str(corpus)])
        if r.returncode != 0:
            return "merge failed:\n" + (r.stdout + r.stderr)[-4000:], None, execs, measured, \
                len(files_in(corpus))
        kept = files_in(merged)
        for f in files_in(corpus):
            f.unlink()
        for f in kept:
            shutil.copy(f, corpus / f.name)
    return None, None, execs, measured, len(files_in(corpus))


def write_junit(path, results, seconds):
    suites = ET.Element("testsuites")
    suite = ET.SubElement(suites, "testsuite", name="fuzz", tests=str(len(results)),
                          failures=str(sum(1 for r in results if r["failure"])),
                          errors=str(sum(1 for r in results if r["error"])))
    for r in results:
        tc = ET.SubElement(suite, "testcase", name=r["name"], time=str(r["measured"]))
        props = ET.SubElement(tc, "properties")
        for k, v in (("seconds_requested", seconds), ("seconds_measured", r["measured"]),
                     ("execs", r["execs"]), ("corpus_files", r["corpus_files"])):
            ET.SubElement(props, "property", name=k, value=str(v))
        if r["failure"]:
            ET.SubElement(tc, "failure", message="failed").text = r["failure"]
        if r["error"]:
            ET.SubElement(tc, "error", message="did not run").text = r["error"]
    out = pathlib.Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(suites).write(out, encoding="utf-8", xml_declaration=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--seconds", type=int, required=True)
    ap.add_argument("--corpus", required=True, help="folder that outlives the run")
    ap.add_argument("--crashes", required=True, help="folder for failing inputs")
    ap.add_argument("--cache", default=str(BUILD / "fuzz-cache"),
                    help="folder that outlives the run and may be wiped (compiler caches only)")
    ap.add_argument("--junit", required=True)
    a = ap.parse_args()
    if a.seconds < 1:
        ap.error("--seconds must be at least 1")
    if not check_mmap_rnd_bits():
        return 1
    BUILD.mkdir(exist_ok=True)
    corpus_root = pathlib.Path(a.corpus).resolve()
    crashes_root = pathlib.Path(a.crashes).resolve()
    cache_root = pathlib.Path(a.cache).resolve()
    corpus_root.mkdir(parents=True, exist_ok=True)
    crashes_root.mkdir(parents=True, exist_ok=True)
    cache_root.mkdir(parents=True, exist_ok=True)

    share = max(1, a.seconds // len(TARGETS))
    results = []
    for name, (source, binary) in TARGETS.items():
        failure, error, execs, measured, files = fuzz_target(
            name, source, binary, share, corpus_root, crashes_root, cache_root)
        if not failure and not error and measured < MIN_SHARE * share:
            failure = f"measured {measured} s of {share} s asked: less than {MIN_SHARE:.0%}"
        results.append({"name": name, "failure": failure, "error": error, "execs": execs,
                        "measured": measured, "corpus_files": files})
    write_junit(a.junit, results, a.seconds)
    for r in results:
        status = "ERROR" if r["error"] else "FAIL " if r["failure"] else "ok   "
        print(f"{status} {r['name']}: {r['execs']} runs in {r['measured']} s "
              f"(asked {a.seconds} s), corpus {r['corpus_files']} files")
        for t in (r["failure"], r["error"]):
            if t:
                print(t)
    return 0 if all(not r["failure"] and not r["error"] for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
