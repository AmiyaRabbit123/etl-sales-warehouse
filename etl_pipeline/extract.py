"""Extract stage: read raw sales CSV files exactly as they arrive.

No cleaning happens here on purpose — in a real Informatica/Snowflake
pipeline the staging area holds the data as-is, and every fix is applied
in a later, auditable transform step.
"""
from __future__ import annotations

import csv
from pathlib import Path


def extract_csv(path: str | Path) -> list[dict[str, str]]:
    """Read a raw CSV into a list of string dicts (values untouched)."""
    path = Path(path)
    with path.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames is None:
            raise ValueError(f"{path} has no header row")
        return [dict(row) for row in reader]
