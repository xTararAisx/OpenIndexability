"""Write the full crawl.json report (raw data + issues)."""

from __future__ import annotations

from pathlib import Path

from openindexability.models.report import Report


def write_json_report(report: Report, output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / "crawl.json"
    path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
    return path
