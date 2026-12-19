"""Verify that an extracted complete release regenerates the same archive offline."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from .release import verify_bundle
from .sources import ROOT, sha256


def replay(root: Path = ROOT) -> dict:
    manifest = verify_bundle(root, require_archive=True)
    target = root / "downloads" / manifest["file"]
    expected = target.read_bytes()
    stages = ["build", "analyze", "charts", "bundle", "verify"]
    with tempfile.TemporaryDirectory(prefix="unstuck-release-replay-") as directory:
        extracted = Path(directory)
        with zipfile.ZipFile(target) as archive:
            archive.extractall(extracted)
        for stage in stages:
            result = subprocess.run(
                [sys.executable, "-m", "unstuck", stage],
                cwd=extracted,
                env={**os.environ, "PYTHONPATH": str(extracted)},
                capture_output=True,
                text=True,
            )
            if result.returncode:
                raise RuntimeError(
                    f"Offline replay failed at {stage}:\n"
                    f"{result.stdout[-3000:]}\n{result.stderr[-3000:]}"
                )
        if (extracted / "downloads" / manifest["file"]).read_bytes() != expected:
            raise ValueError("Extracted offline rebuild is not byte-identical in this environment")
    return {
        "file": manifest["file"],
        "members": len(manifest["files"]),
        "sha256": sha256(target),
        "byte_identical": True,
        "stages": stages,
    }


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2))
