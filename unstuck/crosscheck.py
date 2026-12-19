"""Check that a rebuild on another platform reproduces the committed release.

Exact equality is required for source data, processed data and every Markdown
report. Machine-readable analysis outputs must agree numerically within a tight
floating-point tolerance, because libm/BLAS differences across operating systems
change trailing digits. Rendered images may differ (font rasterisation is
platform-specific), as may manifests that hash those files. Any other difference
fails. Run after `build`, `analyze`, `charts` and `bundle` in a clean checkout.
"""

from __future__ import annotations

import csv
import io
import json
import math
import subprocess
import sys
from pathlib import Path

from .sources import ROOT

REL_TOL = 1e-9
ABS_TOL = 1e-9
RENDERED = (".png", ".svg")
HASH_MANIFESTS = {
    "downloads/manifest.json",
    "publication/manifest.json",
    "reports/manifest.json",
}
NUMERIC = (".csv", ".json")


def committed(path: str, root: Path) -> str:
    return subprocess.check_output(["git", "show", f"HEAD:{path}"], cwd=root, text=True)


def close(a: str, b: str) -> tuple[bool, float]:
    if a == b:
        return True, 0.0
    try:
        x, y = float(a), float(b)
    except ValueError:
        return False, math.inf
    if math.isnan(x) or math.isnan(y):
        return math.isnan(x) and math.isnan(y), 0.0
    gap = abs(x - y) / max(abs(x), abs(y), 1e-300)
    return math.isclose(x, y, rel_tol=REL_TOL, abs_tol=ABS_TOL), gap


def compare_values(a, b, where: str, worst: list[float]) -> list[str]:
    if isinstance(a, dict) and isinstance(b, dict):
        if a.keys() != b.keys():
            return [f"{where}: keys differ"]
        return [e for k in a for e in compare_values(a[k], b[k], f"{where}.{k}", worst)]
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return [f"{where}: lengths differ"]
        return [
            e
            for i, pair in enumerate(zip(a, b, strict=True))
            for e in compare_values(*pair, f"{where}[{i}]", worst)
        ]
    if isinstance(a, float | int) and isinstance(b, float | int) and not isinstance(a, bool):
        ok, gap = close(repr(a), repr(b))
        worst.append(gap)
        return [] if ok else [f"{where}: {a} != {b}"]
    return [] if a == b else [f"{where}: {a!r} != {b!r}"]


def compare_csv(old: str, new: str, path: str, worst: list[float]) -> list[str]:
    a, b = list(csv.reader(io.StringIO(old))), list(csv.reader(io.StringIO(new)))
    if len(a) != len(b) or (a and a[0] != b[0]):
        return [f"{path}: header or row count differs"]
    errors = []
    for i, (x, y) in enumerate(zip(a, b, strict=True)):
        if len(x) != len(y):
            errors.append(f"{path}:{i + 1}: column count differs")
            continue
        for cell_a, cell_b in zip(x, y, strict=True):
            ok, gap = close(cell_a, cell_b)
            worst.append(gap)
            if not ok:
                errors.append(f"{path}:{i + 1}: {cell_a} != {cell_b}")
    return errors


def crosscheck(root: Path = ROOT) -> dict:
    changed = subprocess.check_output(
        ["git", "diff", "--name-only", "HEAD"], cwd=root, text=True
    ).split()
    untracked = subprocess.check_output(
        ["git", "ls-files", "--others", "--exclude-standard"], cwd=root, text=True
    ).split()
    errors = [f"{path}: unexpected new file" for path in untracked]
    worst: list[float] = []
    counts = {"rendered": 0, "hash_manifest": 0, "numeric_within_tolerance": 0}
    for path in changed:
        if path in HASH_MANIFESTS:
            counts["hash_manifest"] += 1
        elif path.startswith("publication/") and path.endswith(RENDERED):
            counts["rendered"] += 1
        elif path.startswith(("reports/", "publication/data/", "publication/captions")) and (
            path.endswith(NUMERIC)
        ):
            old, new = committed(path, root), (root / path).read_text()
            found = (
                compare_csv(old, new, path, worst)
                if path.endswith(".csv")
                else compare_values(json.loads(old), json.loads(new), path, worst)
            )
            errors.extend(found)
            counts["numeric_within_tolerance"] += not found
        else:
            errors.append(f"{path}: must reproduce exactly on every platform")
    return {
        "changed_files": len(changed),
        **counts,
        "largest_relative_difference": max(worst, default=0.0),
        "errors": errors,
    }


if __name__ == "__main__":
    result = crosscheck()
    print(json.dumps({k: v for k, v in result.items() if k != "errors"}, indent=2))
    for error in result["errors"][:50]:
        print("FAIL", error)
    sys.exit(1 if result["errors"] else 0)
