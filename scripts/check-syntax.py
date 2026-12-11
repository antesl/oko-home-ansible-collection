#!/usr/bin/env python3
"""Gate: every role and every playbook of the collection must be syntactically valid.

``ansible-playbook --syntax-check`` only accepts playbooks, so a role is
checked through a generated wrapper playbook that pulls the role in. The
script walks the collection, generates one wrapper per role, checks the
playbooks of ``playbooks/`` and removes the temporary files afterwards.

The collection itself is put on the collection search path, so the FQCN
``oko.home.<role>`` resolves to the working tree - the check therefore covers
the code that is about to be committed, not an installed copy.

Exit codes:

* ``0`` - every role and every playbook is syntactically valid;
* ``1`` - at least one check failed.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COLLECTION_NAMESPACE = "oko"
COLLECTION_NAME = "home"

# Environment for the child ansible-playbook calls. The collection search
# path is filled in at runtime: it has to point to a directory that contains
# "ansible_collections/<namespace>/<name>", and the working tree is linked
# into such a layout by link_collection().
CHILD_ENV = {
    "ANSIBLE_ROLES_PATH": str(ROOT / "roles"),
    "ANSIBLE_RETRY_FILES_ENABLED": "False",
}


def link_collection(target: Path) -> Path:
    """Link the working tree into an ansible_collections layout and return it.

    Ansible resolves the FQCN "oko.home.<role>" through the collection search
    path, so the collection directory has to be reachable as
    <path>/ansible_collections/oko/home. A symlink keeps the check bound to
    the working tree - the code that is about to be committed.
    """
    collection_root = target / "ansible_collections" / COLLECTION_NAMESPACE
    collection_root.mkdir(parents=True, exist_ok=True)
    link = collection_root / COLLECTION_NAME
    if link.is_symlink() or link.exists():
        link.unlink()
    link.symlink_to(ROOT)
    return target


def roles() -> list[str]:
    """Return the names of the roles of the collection."""
    roles_dir = ROOT / "roles"
    if not roles_dir.is_dir():
        return []
    return sorted(
        path.name
        for path in roles_dir.iterdir()
        if path.is_dir() and (path / "tasks").is_dir() and not path.name.startswith("_")
    )


def playbooks() -> list[Path]:
    """Return the playbook files of the collection."""
    playbooks_dir = ROOT / "playbooks"
    if not playbooks_dir.is_dir():
        return []
    return sorted(path for path in playbooks_dir.glob("*.yml") if path.is_file())


def syntax_check(playbook: Path, env: dict[str, str]) -> tuple[bool, str]:
    """Run ansible-playbook --syntax-check on a playbook file."""
    command = ["ansible-playbook", "--syntax-check", "-i", "localhost,", str(playbook)]
    result = subprocess.run(command, capture_output=True, text=True, env={**os.environ, **env})
    return result.returncode == 0, result.stdout + result.stderr


def check_role(role: str, workdir: Path, env: dict[str, str]) -> tuple[bool, str]:
    """Check one role through a generated wrapper playbook."""
    wrapper = workdir / f"check-{role}.yml"
    wrapper.write_text(
        "---\n"
        "- name: Syntax check wrapper\n"
        "  hosts: localhost\n"
        "  gather_facts: false\n"
        "  roles:\n"
        f"    - role: {COLLECTION_NAMESPACE}.{COLLECTION_NAME}.{role}\n",
        encoding="utf-8",
    )
    ok, output = syntax_check(wrapper, env)
    return ok, output


def main() -> int:
    """Run all syntax checks. Returns the process exit code."""
    role_names = roles()
    playbook_files = playbooks()
    failures = 0

    print(f"Collection: {COLLECTION_NAMESPACE}.{COLLECTION_NAME}")
    print(f"Roles found: {len(role_names)}")
    print(f"Playbooks found: {len(playbook_files)}")

    with tempfile.TemporaryDirectory(prefix="check-syntax-") as tmp:
        workdir = Path(tmp)
        collections_path = link_collection(workdir / "collections")
        child_env = {**CHILD_ENV, "ANSIBLE_COLLECTIONS_PATH": str(collections_path)}
        for role in role_names:
            ok, output = check_role(role, workdir, child_env)
            print(f"[{'OK' if ok else 'FAIL'}] role {COLLECTION_NAMESPACE}.{COLLECTION_NAME}.{role}")
            if not ok:
                failures += 1
                print(output)

        for playbook in playbook_files:
            ok, output = syntax_check(playbook, child_env)
            print(f"[{'OK' if ok else 'FAIL'}] playbook {playbook.relative_to(ROOT)}")
            if not ok:
                failures += 1
                print(output)

    if failures:
        print(f"FAILED: {failures} syntax check(s) failed")
        return 1

    print("OK: all roles and playbooks are syntactically valid")
    return 0


if __name__ == "__main__":
    sys.exit(main())
