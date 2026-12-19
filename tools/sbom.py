#!/usr/bin/env python3
"""Write a CycloneDX 1.5 software bill of materials for the package.
Usage: sbom.py OUTPUT.json VERSION COMMIT
The package has no runtime dependency; the build tools are listed as such."""
import json
import pathlib
import sys
import uuid


def main():
    if len(sys.argv) != 4:
        print(__doc__)
        return 2
    out, version, commit = sys.argv[1:]
    bom = {
        "bomFormat": "CycloneDX",
        "specVersion": "1.5",
        # actions/attest accepts a CycloneDX file only with a serialNumber.
        # The number is derived from the tag and the commit, so the same
        # release gives the same file.
        "serialNumber": "urn:uuid:" + str(uuid.uuid5(
            uuid.NAMESPACE_URL, f"https://github.com/zystem/nim-posixglob/{version}/{commit}")),
        "version": 1,
        "metadata": {
            "component": {
                "type": "library",
                "name": "posixglob",
                "version": version,
                "licenses": [{"license": {"id": "MIT"}}],
                "purl": f"pkg:github/zystem/nim-posixglob@{commit}",
            },
            "properties": [{"name": "commit", "value": commit}],
        },
        "components": [
            {"type": "application", "name": "nim", "description": "build tool; version of the builder"},
            {"type": "application", "name": "nimble", "description": "build tool"},
        ],
        "dependencies": [{"ref": "posixglob", "dependsOn": []}],
    }
    pathlib.Path(out).write_text(json.dumps(bom, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
