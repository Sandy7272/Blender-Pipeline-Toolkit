"""Batch operation report and CSV exporter."""

from __future__ import annotations

import csv
import datetime as _dt
from dataclasses import dataclass, field
from typing import List, Tuple


@dataclass
class BatchReport:
    """Records the outcome of each file processed in a batch."""

    mode: str  # "IMPORT" or "EXPORT"
    rows: List[Tuple[str, str, int, float]] = field(default_factory=list)
    duration_seconds: float = 0.0
    timestamp: str = field(
        default_factory=lambda: _dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )

    def add(self, name: str, status: str, object_count: int, seconds: float) -> None:
        self.rows.append((name, status, object_count, seconds))

    @property
    def succeeded(self) -> int:
        return sum(1 for _n, status, _c, _t in self.rows if status == "OK")

    @property
    def failed(self) -> int:
        return sum(1 for _n, status, _c, _t in self.rows if status != "OK")

    @property
    def total_objects(self) -> int:
        return sum(count for _n, _s, count, _t in self.rows)

    def write_csv(self, filepath: str) -> None:
        with open(filepath, "w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow([f"Batch {self.mode} Report", self.timestamp])
            writer.writerow(["Duration (s)", f"{self.duration_seconds:.2f}"])
            writer.writerow(["Succeeded", self.succeeded, "Failed", self.failed])
            writer.writerow([])
            writer.writerow(["File", "Status", "Objects", "Seconds"])
            for name, status, count, seconds in self.rows:
                writer.writerow([name, status, count, f"{seconds:.3f}"])
