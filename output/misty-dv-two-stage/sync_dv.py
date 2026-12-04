#!/usr/bin/env python3
"""Run from the DE workspace root: python3 .repo/dv-manifest/sync_dv.py.
Update .repo/dv-manifest with git pull --ff-only before running.
Requires Python 3.6+ and repo with --no-manifest-update.
"""
import os
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET


def validate_dv(data):
    root = ET.fromstring(data)
    if root.tag != "manifest" or root.attrib:
        raise ValueError("Expected a plain manifest root.")
    if not list(root):
        raise ValueError("Empty DV list; refusing to sync.")
    names, paths = set(), []
    for project in root:
        if project.tag != "project" or list(project):
            raise ValueError("Only flat DV project entries are allowed.")
        name, path = project.get("name", ""), project.get("path", "")
        if not name.startswith("MISTY/dv/") or name == "MISTY/dv/manifest":
            raise ValueError("Not a DV code repository: " + name)
        if (not path.startswith("dv/")
                or any(p in ("", ".", "..") for p in path.split("/"))
                or any(c.isspace() for c in path) or "\\" in path):
            raise ValueError("Invalid DV path: " + path)
        if any(p in ("", ".", "..") for p in name.split("/")):
            raise ValueError("Invalid repository name: " + name)
        if project.get("remote") != "origin" or not project.get("revision"):
            raise ValueError("Specify origin remote and revision on every project.")
        if name in names or path in paths:
            raise ValueError("Duplicate DV repository or path: " + name)
        if any(path.startswith(p + "/") or p.startswith(path + "/") for p in paths):
            raise ValueError("Nested DV paths are not supported.")
        names.add(name)
        paths.append(path)
    return paths


def main():
    workspace = Path.cwd().resolve()
    config = Path(__file__).resolve().parent
    if (not (workspace / ".repo" / "manifests").is_dir()
            or config != (workspace / ".repo" / "dv-manifest").resolve()):
        raise ValueError("Run from the workspace root; clone config into .repo/dv-manifest.")
    data = (config / "dv.xml").read_bytes()
    paths = validate_dv(data)
    local_dir = workspace / ".repo" / "local_manifests"
    local_dir.mkdir(exist_ok=True)
    target = local_dir / "misty-dv.xml"
    if target.is_symlink():
        raise ValueError("misty-dv.xml is a symlink; inspect it before continuing.")
    previous = target.read_bytes() if target.exists() else None
    if previous is not None:
        validate_dv(previous)
    temporary = local_dir / "misty-dv.xml.tmp"
    temporary.write_bytes(data)
    os.replace(str(temporary), str(target))
    try:
        result = subprocess.run(
            ["repo", "list", "--all", "--path-only", "--groups=all"],
            cwd=str(workspace), stdout=subprocess.PIPE,
            universal_newlines=True, check=True
        )
        if not set(paths).issubset(set(result.stdout.splitlines())):
            raise ValueError("Not all DV projects were loaded.")
    except Exception:
        if previous is None:
            target.unlink()
        else:
            temporary.write_bytes(previous)
            os.replace(str(temporary), str(target))
        raise
    command = ["repo", "sync", "--no-manifest-update", "-j4"] + paths
    print("DV projects: " + str(len(paths)), flush=True)
    print("Running: " + " ".join(command), flush=True)
    return subprocess.call(command, cwd=str(workspace))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, ET.ParseError, subprocess.CalledProcessError) as exc:
        print("ERROR: " + str(exc), file=sys.stderr)
        sys.exit(1)
