#!/usr/bin/env python3
"""Restore exact local research sources from tracked archives; verify every byte."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess
import tarfile
import tempfile


def digest(data):
    return hashlib.sha256(data).hexdigest()


def restore_tar(root, data, expected):
    with tarfile.open(fileobj=io.BytesIO(data)) as archive:
        for member in archive.getmembers():
            key = member.name
            if key not in expected:
                continue
            if not member.isfile():
                raise ValueError(f"Expected regular file: {key}")
            target, sha = expected[key]
            payload = archive.extractfile(member).read()
            if digest(payload) != sha:
                raise ValueError(f"Archive digest mismatch: {key}")
            out = root / target
            if out.exists():
                if digest(out.read_bytes()) != sha:
                    raise ValueError(f"Refusing to overwrite modified source: {target}")
                continue
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(payload)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--restore", action="store_true", help="restore missing files, never overwrite changes")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    read = lambda name: json.loads((root / "provenance" / name).read_text())
    talha = read("talha-import.json")
    parent = read("parent-theory.json")
    references = read("reference-import.json")
    for item in read("source-archives.json"):
        if digest((root / item["path"]).read_bytes()) != item["sha256"]:
            raise ValueError(f"Source archive changed: {item['path']}")
    if args.restore:
        expected = {x["source"]: (x["preserved"], x["sha256"]) for x in talha["files"]}
        with tempfile.TemporaryDirectory(prefix="fracture-source-restore-") as temp:
            subprocess.run(["git", "clone", "--quiet", "--no-checkout", str(root / "provenance/talha-original.bundle"), temp], check=True)
            data = subprocess.check_output(["git", "-C", temp, "archive", "--format=tar", talha["revision"]])
            restore_tar(root, data, expected)
        expected = {"parent-theory/" + x["path"]: ("references/parent-theory/" + x["path"], x["sha256"]) for x in parent["files"]}
        restore_tar(root, (root / "provenance/parent-theory-source.tar.gz").read_bytes(), expected)
    checks = [(x["preserved"], x["sha256"]) for x in talha["files"]]
    checks += [("references/parent-theory/" + x["path"], x["sha256"]) for x in parent["files"]]
    checks += [(x["path"], x["sha256"]) for x in references]
    failures = [name for name, sha in checks if not (root / name).is_file() or digest((root / name).read_bytes()) != sha]
    if failures:
        raise ValueError("Missing or modified source files: " + ", ".join(failures))
    print(f"Verified {len(checks)} source/reference files; zero mismatches.")


if __name__ == "__main__":
    main()
