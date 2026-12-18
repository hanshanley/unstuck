"""Package the complete replayable pilot, not just its provenance metadata."""

from __future__ import annotations

import json
import zipfile
from pathlib import Path

from .charts import verify_charts
from .sources import ROOT, sha256


def bundle_paths(root: Path) -> list[Path]:
    paths = {
        root / name
        for name in [
            ".gitattributes",
            ".gitignore",
            "README.md",
            "research/README.md",
            "pyproject.toml",
            "requirements.lock",
            "data/README.md",
        ]
    }
    for directory in ["unstuck", "tests"]:
        paths.update((root / directory).rglob("*.py"))
    paths.update((root / ".github/workflows").glob("*.yml"))
    paths.update(
        path
        for path in (root / "research").rglob("*")
        if path.is_file() and path.suffix in {".md", ".toml", ".csv", ".json"}
    )
    for directory in ["data/raw", "data/processed", "reports", "publication"]:
        manifest_path = root / directory / "manifest.json"
        paths.add(manifest_path)
        manifest = json.loads(manifest_path.read_text())
        if directory == "data/raw":
            paths.update(root / directory / item["file"] for item in manifest["sources"])
        elif directory == "publication":
            paths.update(root / directory / item["path"] for item in manifest["files"])
        else:
            paths.update(root / item["path"] for item in manifest["files"])
    return sorted(paths)


def bundle(root: Path = ROOT) -> dict:
    verify_charts(root)
    directory = root / "downloads"
    directory.mkdir(exist_ok=True)
    target = directory / "unstuck-pilot.zip"
    files = []
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in bundle_paths(root):
            name = path.relative_to(root).as_posix()
            entry = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            entry.compress_type = zipfile.ZIP_DEFLATED
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, path.read_bytes(), compresslevel=9)
            files.append({"path": name, "sha256": sha256(path), "bytes": path.stat().st_size})
    manifest = {
        "file": target.name,
        "sha256": sha256(target),
        "bytes": target.stat().st_size,
        "code_sha256": sha256(ROOT / "unstuck" / "release.py"),
        "files": files,
    }
    (directory / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    verify_bundle(root)
    return manifest


def verify_bundle(root: Path = ROOT) -> dict:
    verify_charts(root)
    directory = root / "downloads"
    manifest = json.loads((directory / "manifest.json").read_text())
    target = directory / manifest["file"]
    if sha256(target) != manifest["sha256"]:
        raise ValueError("Download bundle checksum mismatch")
    if sha256(ROOT / "unstuck" / "release.py") != manifest["code_sha256"]:
        raise ValueError("Packaging code changed; rebuild the download bundle")
    expected = {path.relative_to(root).as_posix() for path in bundle_paths(root)}
    if {item["path"] for item in manifest["files"]} != expected:
        raise ValueError("Download bundle manifest omits current research artifacts")
    with zipfile.ZipFile(target) as archive:
        if len(archive.namelist()) != len(expected) or set(archive.namelist()) != expected:
            raise ValueError("Download bundle omits artifacts or includes unexpected files")
        for item in manifest["files"]:
            path = root / item["path"]
            if sha256(path) != item["sha256"] or archive.read(item["path"]) != path.read_bytes():
                raise ValueError(f"{item['path']}: download bundle is stale or incomplete")
    return manifest
