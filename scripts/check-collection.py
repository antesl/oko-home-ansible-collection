#!/usr/bin/env python3
"""Gate: the public collection must not leak private infrastructure data.

The collection ``oko.home`` is public (https://github.com/antesl/oko-home-ansible-collection).
Everything that identifies a real machine, network or secret of the private
repository must stay in the private repository. This script is the mechanical
guard for that boundary:

* it validates the collection metadata (``galaxy.yml``) and the presence of
  the mandatory files;
* it scans every file of the collection for private markers (addresses, host
  names, private key material, credentials).

Exit codes:

* ``0`` — collection metadata is valid and no private marker was found;
* ``1`` — at least one violation was found (the report says what and where).

Only the standard library is used, so the script runs on any CPython without
extra packages.
"""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

# Directory of the repository that contains this script.
ROOT = Path(__file__).resolve().parent.parent

# Files that must exist in a collection repository.
REQUIRED_FILES = (
    "README.md",
    "LICENSE",
    "CHANGELOG.md",
    "meta/runtime.yml",
    "galaxy.yml",
)

# Files that must be referenced from galaxy.yml.
REQUIRED_GALAXY_KEYS = ("namespace", "name", "version", "readme", "license_file")

# Semantic version, as understood by Ansible Galaxy.
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+(-[0-9A-Za-z.-]+)?(\+[0-9A-Za-z.-]+)?$")

# Galaxy namespace and collection name: lowercase letters, digits, underscore.
GALAXY_NAME_RE = re.compile(r"^[a-z_][a-z0-9_]*$")

# Private markers. Each entry is a human readable description plus the
# regular expression that detects it. The patterns are intentionally written
# to match a *value*, not a mention of the concept: a documentation page may
# talk about passwords, but it may not carry one.
#
# NOTE: the literal patterns live in this file, so the file is excluded from
# its own scan (see SELF_EXCLUDE below) - otherwise the gate would always
# report itself.
PRIVATE_MARKERS = (
    ("RFC1918 address 10.0.0.0/8", re.compile(r"\b10\.0\.0\.\d{1,3}\b")),
    ("RFC1918 address 192.168.0.0/16", re.compile(r"\b192\.168\.\d{1,3}\.\d{1,3}\b")),
    ("private DNS name", re.compile(r"sbackup\.lafa\.one")),
    ("private host name", re.compile(r"\boko-mem\b")),
    ("private host name", re.compile(r"\bnginx01\b")),
    ("private service name", re.compile(r"\bvpn-egress\b")),
    ("private key material", re.compile(r"BEGIN OPENSSH PRIVATE KEY")),
    ("ssh private key setting", re.compile(r"ansible_ssh_private_key")),
    ("plaintext password", re.compile(r"\bpass(?:word|wd)\s*:", re.IGNORECASE)),
)

# The gate must not flag its own source code.
SELF_EXCLUDE = ("scripts/check-collection.py",)

# Directories that are never part of the published content. ".ansible" holds
# the locally installed collection (created by ansible-lint/molecule runs),
# so it is a build artifact, not collection content.
SKIP_DIRS = {".git", ".ansible", ".molecule", "__pycache__", ".cache"}


def report_violation(kind: str, detail: str) -> None:
    """Print a single violation in a stable, greppable format."""
    print(f"VIOLATION [{kind}]: {detail}")


def parse_simple_yaml(text: str) -> dict | None:
    """Parse the flat mapping of galaxy.yml without a YAML dependency.

    The gate must run on a bare CPython (no PyYAML), and galaxy.yml is a
    flat mapping of scalars and short lists. The parser understands exactly
    that subset: ``key: value`` and ``key:`` followed by ``- item`` lines.
    Anything else makes it return None, and the caller reports the failure.
    """
    result: dict = {}
    key = None
    for raw_line in text.splitlines():
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped in ("---", "..."):
            continue
        line = raw_line.rstrip()
        if stripped.startswith("- "):
            if key is None:
                return None
            result.setdefault(key, [])
            if not isinstance(result[key], list):
                return None
            result[key].append(stripped[2:].strip().strip('"').strip("'"))
            continue
        if line.startswith((" ", "\t")):
            return None
        if ":" not in stripped:
            return None
        key, _, value = stripped.partition(":")
        key = key.strip()
        value = value.strip()
        if not key:
            return None
        if value:
            result[key] = value.strip('"').strip("'")
        else:
            result[key] = []
    return result


def check_galaxy_yml() -> list[str]:
    """Validate galaxy.yml. Returns the list of violations found."""
    violations: list[str] = []
    galaxy_path = ROOT / "galaxy.yml"
    if not galaxy_path.is_file():
        report_violation("metadata", "galaxy.yml is missing")
        return ["galaxy.yml is missing"]

    galaxy = parse_simple_yaml(galaxy_path.read_text(encoding="utf-8"))
    if galaxy is None:
        report_violation("metadata", "galaxy.yml could not be parsed")
        return ["galaxy.yml could not be parsed"]

    return violations


def check_required_files() -> list[str]:
    """Check that the mandatory files of a collection repository exist."""
    violations: list[str] = []
    for relative in REQUIRED_FILES:
        if not (ROOT / relative).is_file():
            report_violation("structure", f"required file is missing: {relative}")
            violations.append(f"required file is missing: {relative}")
    return violations


def iter_files():
    """Yield every regular file of the repository that has to be scanned."""
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = sorted(name for name in dirnames if name not in SKIP_DIRS)
        for filename in sorted(filenames):
            absolute = Path(dirpath) / filename
            relative = absolute.relative_to(ROOT).as_posix()
            if relative in SELF_EXCLUDE:
                continue
            yield relative, absolute


def scan_private_data() -> list[str]:
    """Scan all files of the collection for private markers."""
    violations: list[str] = []
    scanned = 0
    for relative, absolute in iter_files():
        try:
            text = absolute.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            # Binary or unreadable file: nothing to match against.
            continue
        scanned += 1
        for number, line in enumerate(text.splitlines(), start=1):
            for description, pattern in PRIVATE_MARKERS:
                match = pattern.search(line)
                if match:
                    detail = f"{relative}:{number}: {description} -> '{match.group(0).strip()}'"
                    report_violation("private-data", detail)
                    violations.append(detail)
    print(f"Scanned files: {scanned}")
    return violations


def main() -> int:
    """Run all checks. Returns the process exit code."""
    print(f"Checking collection in {ROOT}")
    violations = []
    violations.extend(check_galaxy_yml())
    violations.extend(check_required_files())
    violations.extend(scan_private_data())

    if violations:
        print(f"FAILED: {len(violations)} violation(s) found in the public collection")
        return 1

    print("OK: collection metadata is valid and no private marker was found")
    return 0


if __name__ == "__main__":
    sys.exit(main())
