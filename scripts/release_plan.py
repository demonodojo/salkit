"""Decide whether a tested main commit introduces an unpublished SemVer version."""

import re
import sys
import tomllib
from pathlib import Path

# No build metadata: Sal's release tags identify the package version directly.
SEMVER = re.compile(
    r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)"
    r"(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?"
)


def version_key(version):
    match = SEMVER.fullmatch(version)
    if not match:
        raise ValueError(f"Invalid release version: {version}")
    major, minor, patch = (int(match[i]) for i in (1, 2, 3))
    pre = match[4]
    identifiers = []
    if pre is not None:
        for part in pre.split("."):
            if part.isascii() and part.isdigit():
                if len(part) > 1 and part.startswith("0"):
                    raise ValueError(f"Invalid numeric prerelease identifier: {part}")
                identifiers.append((0, int(part)))
            else:
                identifiers.append((1, part))
    # Stable versions sort after all prereleases with the same core.
    return major, minor, patch, pre is None, tuple(identifiers)


def plan(version, published_tags):
    current = version_key(version)
    tag = f"v{version}"
    published = set(published_tags)
    if tag in published:
        return {"publish": "false"}
    for existing in published:
        if not existing.startswith("v"):
            continue
        try:
            key = version_key(existing[1:])
        except ValueError:
            continue
        if current <= key:
            # An old rerun or downgrade must not publish a historical version.
            return {"publish": "false"}
    return {
        "publish": "true",
        "tag": tag,
        "prerelease": str(not current[3]).lower(),
    }


def main():
    manifest = tomllib.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    tags = Path(sys.argv[2]).read_text(encoding="utf-8").splitlines()
    for key, value in plan(manifest["package"]["version"], tags).items():
        print(f"{key}={value}")


if __name__ == "__main__":
    main()
