#!/usr/bin/env python3
"""Repeatable build check: the release smoke binary, built three times, has one SHA-256.

The builds use the command of `nimble buildRelease` (`nim c -d:release --passL:-s`; keep the
two in step), each with its own empty nimcache: twice from this tree, once from a copy of `src`, `examples` and the nimble
file in another folder (a path must not get into the file). The nimble file is part of the
copy because Nim takes the package name from it and puts a hash of it into the symbol names
that stay in the binary: a copy without it has another SHA-256 (seen on 2026-12-19). `-s`
strips those names: on Nim 2.2.4 they also hold the path from the project folder to the Nim
library, so without `-s` a build in another folder has another SHA-256 (seen in CI on
2026-12-19; Nim 2.4.0 does not have this). Writes build/junit/repeatable.xml. Exit 0 only
if the three SHA-256 are equal. The compiler is the one on PATH; its version is printed."""
import hashlib
import pathlib
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import junit  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent


def build(tree, work, name):
    out = work / name
    r = subprocess.run(
        ["nim", "c", "-d:release", "--passL:-s", "--hints:off", "--warnings:off",
         f"--nimcache:{work / (name + '-cache')}", "--path:src", f"--out:{out}",
         "examples/basic.nim"],
        cwd=tree, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"build {name} failed:\n{r.stdout}{r.stderr}")
    return hashlib.sha256(out.read_bytes()).hexdigest()


def main():
    version = subprocess.run(["nim", "--version"], capture_output=True, text=True).stdout.splitlines()[0]
    print(version)
    with tempfile.TemporaryDirectory() as d:
        work = pathlib.Path(d)
        copy = work / "other-folder"
        for sub in ("src", "examples"):
            shutil.copytree(ROOT / sub, copy / sub)
        shutil.copyfile(ROOT / "posixglob.nimble", copy / "posixglob.nimble")
        try:
            sums = {
                "same tree, build 1": build(ROOT, work, "b1"),
                "same tree, build 2": build(ROOT, work, "b2"),
                "copy in another folder": build(copy, work, "b3"),
            }
        except RuntimeError as e:
            cases = [("repeatable build", str(e))]
        else:
            for name, h in sums.items():
                print(f"{h}  {name}")
            cases = [("repeatable build: three builds, one SHA-256",
                      None if len(set(sums.values())) == 1 else
                      "different SHA-256: " + ", ".join(f"{n}={h[:12]}" for n, h in sums.items()))]
    junit.write(ROOT / "build" / "junit" / "repeatable.xml", "repeatable", cases)
    for name, failure in cases:
        print(("FAIL " if failure else "ok   ") + name)
        if failure:
            print(failure)
    return 0 if all(f is None for _, f in cases) else 1


if __name__ == "__main__":
    sys.exit(main())
