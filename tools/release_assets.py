#!/usr/bin/env python3
"""Usage: release_assets.py bundle FILE BUNDLE

Copy the attestation BUNDLE (the `bundle-path` output of actions/attest-build-provenance)
next to FILE as FILE.intoto.jsonl. The OpenSSF Scorecard check Signed-Releases looks for a
release asset with that ending. The same step is in nim-kubeclient, godepot and hsmgate.
The release job verifies the file with `gh attestation verify` afterwards."""
import shutil
import sys
from pathlib import Path


def main(argv):
    if len(argv) != 4 or argv[1] != "bundle":
        print(__doc__, file=sys.stderr)
        return 2
    dst = Path(argv[2] + ".intoto.jsonl")
    shutil.copyfile(argv[3], dst)
    print(dst)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
