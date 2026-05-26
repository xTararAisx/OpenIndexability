"""Write issues.csv and pages.csv."""

from __future__ import annotations

import csv
from pathlib import Path

from openindexability.models.report import Report

ISSUE_FIELDS = [
    "severity",
    "category",
    "issue_id",
    "url",
    "title",
    "description",
    "recommended_fix",
]

PAGE_FIELDS = [
    "source_url",
    "final_url",
    "status_code",
    "indexable",
    "canonical",
    "title",
    "meta_description",
    "h1_count",
    "schema_types",
]


def write_csv_reports(report: Report, output_dir: Path) -> tuple[Path, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    issues_path = output_dir / "issues.csv"
    pages_path = output_dir / "pages.csv"

    with issues_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=ISSUE_FIELDS)
        writer.writeheader()
        for issue in report.issues:
            writer.writerow(
                {
                    "severity": issue.severity.value,
                    "category": issue.category,
                    "issue_id": issue.id,
                    "url": issue.url or "",
                    "title": issue.title,
                    "description": issue.description,
                    "recommended_fix": issue.recommended_fix,
                }
            )

    with pages_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=PAGE_FIELDS)
        writer.writeheader()
        for page in report.pages:
            writer.writerow(
                {
                    "source_url": page.source_url,
                    "final_url": page.final_url or "",
                    "status_code": page.status_code if page.status_code is not None else "",
                    "indexable": "yes" if page.is_indexable else "no",
                    "canonical": page.canonical or "",
                    "title": page.title or "",
                    "meta_description": page.meta_description or "",
                    "h1_count": page.h1_count,
                    "schema_types": "|".join(page.schema_types),
                }
            )

    return issues_path, pages_path
