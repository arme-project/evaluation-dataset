#!/usr/bin/env python3
"""Validate the released plugin-evaluation dataset package.

This script intentionally uses only the Python standard library so reviewers
can check the deposited files without installing the full analysis stack.
"""

from __future__ import annotations

import csv
import hashlib
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "MANIFEST.csv"

EXPECTED_TABLES = {
    "data/demographics_30_participants.csv": (30, None),
    "data/ratings_long_30_participants.csv": (1080, None),
    "data/tapping_trial_summary_30_participants.csv": (1080, None),
    "data/condition_summary_30_participants.csv": (9, None),
}

TRANSIENT_NAMES = {".DS_Store", "MANIFEST.csv"}
TRANSIENT_SUFFIXES = {".pyc", ".pyo"}
TRANSIENT_PARTS = {"__pycache__"}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def count_csv_rows(path: Path) -> tuple[int, list[str]]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.reader(handle)
        header = next(reader)
        return sum(1 for _ in reader), header


def validate_manifest() -> list[str]:
    errors: list[str] = []
    if not MANIFEST.exists():
        return ["Missing MANIFEST.csv"]

    with MANIFEST.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))

    manifest_paths = {row["path"] for row in rows}
    actual_paths = set()
    for path in ROOT.rglob("*"):
        rel = path.relative_to(ROOT)
        if not path.is_file():
            continue
        if (
            path.name in TRANSIENT_NAMES
            or path.suffix in TRANSIENT_SUFFIXES
            or any(part in TRANSIENT_PARTS for part in rel.parts)
        ):
            continue
        actual_paths.add(str(rel))

    for row in rows:
        path = ROOT / row["path"]
        if not path.exists():
            errors.append(f"Manifest lists missing file: {row['path']}")
            continue
        actual_size = path.stat().st_size
        actual_sha = sha256(path)
        if str(actual_size) != row["size_bytes"]:
            errors.append(
                f"Size mismatch for {row['path']}: manifest "
                f"{row['size_bytes']}, actual {actual_size}"
            )
        if actual_sha != row["sha256"]:
            errors.append(
                f"SHA-256 mismatch for {row['path']}: manifest "
                f"{row['sha256']}, actual {actual_sha}"
            )

    for path in sorted(actual_paths - manifest_paths):
        errors.append(f"File is not listed in MANIFEST.csv: {path}")

    return errors


def validate_tables() -> list[str]:
    errors: list[str] = []
    for rel_path, (expected_rows, expected_columns) in EXPECTED_TABLES.items():
        path = ROOT / rel_path
        if not path.exists():
            errors.append(f"Missing data table: {rel_path}")
            continue
        row_count, header = count_csv_rows(path)
        if row_count != expected_rows:
            errors.append(
                f"Unexpected row count for {rel_path}: expected "
                f"{expected_rows}, found {row_count}"
            )
        if expected_columns is not None and header != expected_columns:
            errors.append(f"Unexpected columns for {rel_path}: {header}")

    condition_codes = ROOT / "metadata" / "condition_codes.csv"
    if condition_codes.exists():
        row_count, _ = count_csv_rows(condition_codes)
        if row_count != 9:
            errors.append(
                "metadata/condition_codes.csv should contain exactly 9 conditions"
            )
    else:
        errors.append("Missing metadata/condition_codes.csv")

    return errors


def validate_audit() -> list[str]:
    errors: list[str] = []
    audit_path = ROOT / "data" / "data_audit_30_participants.json"
    if not audit_path.exists():
        return ["Missing data/data_audit_30_participants.json"]

    with audit_path.open(encoding="utf-8") as handle:
        audit = json.load(handle)

    expected_values = {
        "analysis_n_participants": 30,
        "demographics_rows_for_sample": 30,
        "ratings_rows_for_sample": 1080,
        "tapping_trials_for_sample": 1080,
        "tapping_trials_excluded_by_rule": 54,
    }
    for key, expected in expected_values.items():
        if audit.get(key) != expected:
            errors.append(
                f"Unexpected audit value for {key}: expected "
                f"{expected}, found {audit.get(key)}"
            )

    participants = audit.get("analysis_sample", [])
    if participants != [f"s{i:02d}" for i in range(1, 31)]:
        errors.append("Audit analysis_sample is not s01 through s30")

    return errors


def main() -> int:
    errors = validate_manifest() + validate_tables() + validate_audit()
    if errors:
        print("Dataset validation failed:")
        for error in errors:
            print(f"- {error}")
        return 1

    print("Dataset validation passed.")
    print("Checked manifest hashes, table row counts, condition codes, and audit totals.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
