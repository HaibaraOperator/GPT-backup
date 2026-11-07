#!/usr/bin/env python3
"""Verify every backed-up file against its SHA-256 manifest (Python 3)."""
import hashlib
import json
import sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
records = json.loads((root / "backup-metadata/files.json").read_text(encoding="utf-8"))
failures = []
for record in records:
    path = root / record["path"]
    if not path.is_file():
        failures.append((record["path"], "missing"))
        continue
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    if path.stat().st_size != record["size"] or h.hexdigest() != record["sha256"]:
        failures.append((record["path"], "size/hash mismatch (run git lfs pull if needed)"))
for path, error in failures:
    print(error + ": " + path)
print(f"Verified {len(records) - len(failures)}/{len(records)} files")
sys.exit(1 if failures else 0)
