#!/usr/bin/env python3
"""
Import cameras from a CSV file into Film Tracker.

The CSV must have a column named 'name' (case-insensitive header).
If there is no header row, the first (and only required) column is used.

CSV examples
------------
Single-column, no header:
    Nikon FM2
    Canon AE-1 Program
    Leica M6 TTL

With header:
    name
    Nikon FM2
    Canon AE-1 Program
    Leica M6 TTL

Multi-column (extra columns are ignored):
    name,notes
    Nikon FM2,35mm SLR
    Hasselblad 500CM,Medium format

Usage
-----
    python import_cameras.py cameras.csv
    python import_cameras.py cameras.csv --dry-run
    python import_cameras.py cameras.csv --skip-existing

Prerequisites
-------------
  • ft configure  (or set config.json manually)
  • ft login
"""

import argparse
import csv
import sys
from pathlib import Path

# Allow importing sibling modules (config, auth, client)
sys.path.insert(0, str(Path(__file__).parent))

import client  # noqa: E402 – must come after sys.path fix

# ─── CSV loading ──────────────────────────────────────────────────────────────


def load_names(csv_path: str) -> list:
    """
    Read camera names from *csv_path*.

    Returns a list of stripped, non-empty name strings.
    """
    with open(csv_path, newline="", encoding="utf-8-sig") as fh:
        sample = fh.read(2048)
        fh.seek(0)

        # Try to detect a header row automatically
        try:
            has_header = csv.Sniffer().has_header(sample)
        except csv.Error:
            has_header = False

        reader = csv.reader(fh)
        rows = list(reader)

    if not rows:
        return []

    # Decide which column holds the camera name.
    # csv.Sniffer.has_header() is unreliable for single-column CSVs, so we
    # also check explicitly whether the first cell looks like a header keyword.
    first_cell = rows[0][0].strip().lower() if rows[0] else ""
    explicit_header = first_cell in ("name", "camera", "camera_name")
    has_header = has_header or explicit_header

    name_col = 0
    if has_header and rows:
        header = [h.strip().lower() for h in rows[0]]
        if "name" in header:
            name_col = header.index("name")
        rows = rows[1:]  # drop header row

    names = [
        row[name_col].strip()
        for row in rows
        if row and len(row) > name_col and row[name_col].strip()
    ]
    return names


# ─── Main ─────────────────────────────────────────────────────────────────────


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Import cameras from a CSV file into Film Tracker.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("csv_file", help="Path to CSV file")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be imported without making any API calls",
    )
    parser.add_argument(
        "--skip-existing",
        action="store_true",
        help="Skip cameras whose name already exists in the tracker (case-insensitive)",
    )
    args = parser.parse_args()

    # Load names from CSV
    try:
        names = load_names(args.csv_file)
    except FileNotFoundError:
        print(f"File not found: {args.csv_file}", file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"Failed to read CSV: {exc}", file=sys.stderr)
        return 1

    if not names:
        print("No camera names found in CSV.")
        return 0

    print(f"Found {len(names)} camera(s) in {args.csv_file}")

    if args.dry_run:
        print("[DRY RUN] Would import:")
        for name in names:
            print(f"  +  {name}")
        return 0

    # Optionally fetch existing cameras for duplicate detection
    existing: set = set()
    if args.skip_existing:
        try:
            cameras = client.get("/api/refs/cameras")
            existing = {c["name"].lower() for c in (cameras or [])}
            print(f"Found {len(existing)} existing camera(s) — duplicates will be skipped.")
        except RuntimeError as exc:
            print(f"Error fetching existing cameras: {exc}", file=sys.stderr)
            return 1

    added = skipped = errors = 0

    for name in names:
        if name.lower() in existing:
            print(f"  SKIP   {name}")
            skipped += 1
            continue
        try:
            result = client.post("/api/refs/cameras", {"name": name})
            print(f"  OK     {name}  ({result['cameraId']})")
            added += 1
        except RuntimeError as exc:
            print(f"  ERROR  {name}  — {exc}")
            errors += 1

    print()
    print(f"Done: {added} added, {skipped} skipped, {errors} error(s).")
    return 0 if errors == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
