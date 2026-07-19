"""Export helpers for search results shown in the results table."""

from __future__ import annotations

import csv
import json
from typing import Dict, List


def export_csv(rows: List[Dict], path: str) -> None:
    fieldnames = ["username", "site_name", "status", "url", "error"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k, "") for k in fieldnames})


def export_json(rows: List[Dict], path: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=2, ensure_ascii=False)


def export_to_csv(rows: List[Dict], path: str) -> None:
    export_csv(rows, path)


def export_to_json(rows: List[Dict], path: str) -> None:
    export_json(rows, path)
