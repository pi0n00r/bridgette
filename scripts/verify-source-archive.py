# AI-NOTICE:Schema-Version=0.1
# AI-NOTICE:License=AGPL-3.0-or-later
# AI-NOTICE:Project=Bridgette
"""Check the Bridgette source archive root and member containment."""

import posixpath
import sys
import tarfile
from pathlib import Path

ROOT = "nextcloud-mcp-server"
REQUIRED = {"README.md", "LICENSE", "AGENTS.md", "pyproject.toml", "uv.lock"}


def verify(path: Path) -> None:
    names: set[str] = set()
    with tarfile.open(path, "r:gz") as archive:
        for member in archive:
            name = member.name
            parts = name.rstrip("/").split("/")
            if (
                not name
                or name.startswith("/")
                or chr(92) in name
                or any(part in ("", ".", "..") for part in parts)
                or parts[0] != ROOT
                or not (member.isdir() or member.isfile() or member.issym())
            ):
                raise ValueError(f"Unsafe or misplaced archive member: {name!r}")
            if member.issym():
                target = member.linkname
                resolved = posixpath.normpath(
                    posixpath.join(posixpath.dirname(name), target)
                )
                if (
                    not target
                    or target.startswith("/")
                    or chr(92) in target
                    or (resolved != ROOT and not resolved.startswith(ROOT + "/"))
                ):
                    raise ValueError(f"Escaping archive link: {name!r} -> {target!r}")
            names.add(name.rstrip("/"))
    if ROOT not in names:
        raise ValueError(f"Missing archive root: {ROOT}/")
    missing = {f"{ROOT}/{name}" for name in REQUIRED} - names
    if missing:
        raise ValueError(f"Missing required source files: {sorted(missing)}")


if __name__ == "__main__":
    try:
        verify(Path(sys.argv[1]))
    except (IndexError, OSError, tarfile.TarError, ValueError) as exc:
        print(f"Source archive verification failed: {exc}", file=sys.stderr)
        sys.exit(1)
