"""Installs the Nim of CI on a runner from the nim-pkg mirror image, not from nim-lang.org.

The image is the first `FROM ... AS nim` line of tools/fuzz/Dockerfile (ghcr.io/zystem/nim-upstream,
the mirror of zystem/nim-pkg, pinned by tag and digest; Renovate moves both), so the fuzz image and the jobs use one Nim. nim-lang.org
answered 522 on 2026-12-25 and failed the jobs. The Nim in the image is in /opt/nim; it is copied out
of a container that is never started, and its bin/ directory is put on the PATH of the later steps
of the job (GITHUB_PATH).

Only what Python cannot do runs as a program: docker, with an argument list and no shell.
Docker comes with the GitHub runners.
"""
import os
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCKERFILE = ROOT / "tools" / "fuzz" / "Dockerfile"
FROM = re.compile(r"^FROM\s+(\S+:(\d+\.\d+\.\d+)@sha256:[0-9a-f]{64})\s+AS\s+nim\s*$", re.MULTILINE)


def docker(*args):
    return subprocess.run(["docker", *args], check=True, capture_output=True, text=True).stdout.strip()


def main():
    temp, github_path = os.environ.get("RUNNER_TEMP"), os.environ.get("GITHUB_PATH")
    if not temp or not github_path:
        print("install_nim: RUNNER_TEMP and GITHUB_PATH must be set (this runs in CI)", file=sys.stderr)
        return 2
    m = FROM.search(DOCKERFILE.read_text())
    if not m:
        print(f"install_nim: no 'FROM <image>:<version>@sha256:<digest> AS nim' line in {DOCKERFILE}",
              file=sys.stderr)
        return 2
    image, version = m.group(1), m.group(2)
    target = pathlib.Path(temp) / f"nim-{version}"
    if target.exists():
        print(f"install_nim: {target} exists already", file=sys.stderr)
        return 2
    docker("pull", "--quiet", image)
    container = docker("create", image)
    try:
        docker("cp", f"{container}:/opt/nim", str(target))
    finally:
        docker("rm", container)
    bindir = target / "bin"
    for tool in ("nim", "nimble", "nimpretty"):
        if not (bindir / tool).is_file():
            print(f"install_nim: {bindir / tool} is missing", file=sys.stderr)
            return 1
    banner = subprocess.run([str(bindir / "nim"), "--version"], check=True,
                            capture_output=True, text=True).stdout
    if f"Version {version} " not in banner:
        print(f"install_nim: nim says {banner.splitlines()[0]!r}, expected {version}", file=sys.stderr)
        return 1
    with open(github_path, "a", encoding="utf-8") as f:
        f.write(f"{bindir}\n")
    print(f"install_nim: Nim {version} in {bindir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
