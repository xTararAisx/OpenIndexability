"""AI provider interface and the structured payload sent to providers."""

from __future__ import annotations

from openindexability.models.report import Report


def report_to_ai_payload(report: Report) -> list[dict]:
    """Reduce a report to the minimal structured fields safe to send to an AI.

    Per the responsible-crawling runbook, we never send full page bodies — only
    issue metadata and evidence.
    """
    return [
        {
            "issue_id": i.id,
            "severity": i.severity.value,
            "category": i.category,
            "url": i.url,
            "description": i.description,
            "evidence": i.evidence,
            "recommended_fix": i.recommended_fix,
        }
        for i in report.issues
    ]


class AIProvider:
    """Base class for optional AI summarizers (v0.3+)."""

    def summarize_report(self, report: Report) -> str:
        raise NotImplementedError
