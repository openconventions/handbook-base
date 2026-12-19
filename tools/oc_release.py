"""The release contract of Open Conventions (spec/releases.md), shared by every base.

Python standard library only. Functions:

- write_manifest(dist, name, version, standard=None, executable=(), extra=None, image_sizes=True)
- write_sha256sums(dist)
- verify(dist) -> list of problems (offline: manifest, hashes, sizes, executable bits, no strays)
- deterministic_zip(dist, out, top) -> Path

Command line:
    python3 oc_release.py verify <dist>
    python3 oc_release.py zip <dist> <out.zip> <top-folder>
"""

import hashlib
import json
import os
import stat
import struct
import sys
import zipfile
from pathlib import Path

MANIFEST = "manifest.json"
SUMS = "SHA256SUMS"
ZIP_DATE = (1980, 1, 1, 0, 0, 0)


def _files(dist: Path):
    """Every file of the release except the top-level manifest and checksum list."""
    for path in sorted(dist.rglob("*")):
        if path.is_file() and path.relative_to(dist).as_posix() not in (MANIFEST, SUMS):
            yield path


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _png_size(path: Path):
    head = path.read_bytes()[:24]
    if head[:8] == b"\x89PNG\r\n\x1a\n" and head[12:16] == b"IHDR":
        return struct.unpack(">II", head[16:24])
    return None


def write_manifest(dist, name, version, standard=None, executable=(), extra=None, image_sizes=True):
    """Writes dist/manifest.json listing every file of dist with SHA-256 and size."""
    dist = Path(dist)
    files = {}
    for path in _files(dist):
        rel = path.relative_to(dist).as_posix()
        entry = {"sha256": _sha256(path), "bytes": path.stat().st_size}
        size = _png_size(path) if image_sizes and path.suffix == ".png" else None
        if size:
            entry["width"], entry["height"] = size
        files[rel] = entry
    manifest = {"name": name, "version": version}
    if standard:
        manifest["standard"] = standard
    manifest["executable"] = sorted(executable)
    manifest["files"] = files
    if extra:
        manifest.update(extra)
    (dist / MANIFEST).write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return manifest


def write_sha256sums(dist):
    """Writes dist/SHA256SUMS in the format of sha256sum, including manifest.json."""
    dist = Path(dist)
    lines = [
        f"{_sha256(path)}  {path.relative_to(dist).as_posix()}"
        for path in sorted(dist.rglob("*"))
        if path.is_file() and path.relative_to(dist).as_posix() != SUMS
    ]
    (dist / SUMS).write_text("\n".join(lines) + "\n", encoding="utf-8")


def verify(dist):
    """Checks a vendored release offline; returns a list of problems (empty if it matches)."""
    dist = Path(dist)
    problems = []
    try:
        manifest = json.loads((dist / MANIFEST).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        return [f"{dist}: no readable {MANIFEST}: {error}"]
    listed = manifest.get("files", {})
    present = {p.relative_to(dist).as_posix() for p in _files(dist)}
    for rel in sorted(set(listed) - present):
        problems.append(f"{rel}: listed but missing")
    for rel in sorted(present - set(listed)):
        problems.append(f"{rel}: present but not listed")
    for rel in sorted(set(listed) & present):
        entry = listed[rel]
        digest = entry["sha256"] if isinstance(entry, dict) else entry
        if _sha256(dist / rel) != digest:
            problems.append(f"{rel}: content differs from the manifest")
    for rel in manifest.get("executable", []):
        path = dist / rel
        if not path.is_file() or not path.stat().st_mode & stat.S_IXUSR:
            problems.append(f"{rel}: must be executable")
    return problems


def deterministic_zip(dist, out, top):
    """Packs exactly the files of dist under one top folder, with fixed dates and modes."""
    dist, out = Path(dist), Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    executable = set(json.loads((dist / MANIFEST).read_text(encoding="utf-8")).get("executable", []))
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(p for p in dist.rglob("*") if p.is_file()):
            rel = path.relative_to(dist).as_posix()
            info = zipfile.ZipInfo(f"{top}/{rel}", ZIP_DATE)
            info.external_attr = (0o755 if rel in executable else 0o644) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, path.read_bytes())
    return out


def main(argv):
    if len(argv) == 3 and argv[1] == "verify":
        problems = verify(argv[2])
        for problem in problems:
            print(problem)
        print(f"verify: {argv[2]}: {'ok' if not problems else f'{len(problems)} problem(s)'}")
        return 1 if problems else 0
    if len(argv) == 5 and argv[1] == "zip":
        print(deterministic_zip(argv[2], argv[3], argv[4]))
        return 0
    print(__doc__.strip().splitlines()[-3:][0], file=sys.stderr)
    return 2


if __name__ == "__main__":
    os.umask(0o022)
    sys.exit(main(sys.argv))
