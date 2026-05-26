"""Render the HTML report using Jinja2."""

from __future__ import annotations

from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from openindexability import __version__
from openindexability.models.issue import Severity
from openindexability.models.report import Report

_TEMPLATE_DIR = Path(__file__).parent / "templates"


def _build_summary(report: Report) -> dict:
    pages = report.pages
    indexable = sum(1 for p in pages if p.is_indexable)
    blocked = sum(1 for p in pages if p.is_blocked_by_robots)
    noindex = sum(1 for p in pages if p.has_noindex)
    redirecting = sum(1 for p in pages if p.redirected)
    non_200 = sum(
        1 for p in pages if p.status_code is not None and p.status_code != 200 and not p.redirected
    )
    errored = sum(1 for p in pages if p.fetch_error)
    return {
        "total_urls": report.total_urls,
        "total_issues": report.total_issues,
        "indexable": indexable,
        "blocked": blocked,
        "noindex": noindex,
        "redirecting": redirecting,
        "non_200": non_200,
        "errored": errored,
    }


def render_html(report: Report) -> str:
    env = Environment(
        loader=FileSystemLoader(str(_TEMPLATE_DIR)),
        autoescape=select_autoescape(["html", "xml", "j2"]),
    )
    template = env.get_template("report.html.j2")
    severities = [s for s in Severity]
    return template.render(
        report=report,
        summary=_build_summary(report),
        top_groups=report.top_issue_groups(limit=5),
        severities=severities,
        severity_counts={s.value: report.severity_count(s) for s in severities},
        version=__version__,
    )


def write_html_report(report: Report, output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / "report.html"
    path.write_text(render_html(report), encoding="utf-8")
    return path
