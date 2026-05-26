import csv
import json

from openindexability.models.issue import Issue, Severity
from openindexability.models.report import Report
from openindexability.reports import write_csv_reports, write_html_report, write_json_report
from tests.conftest import make_page


def _sample_report():
    pages = [
        make_page(source_url="https://example.com/", final_url="https://example.com/"),
        make_page(source_url="https://example.com/a", final_url="https://example.com/a", status_code=404),
    ]
    issues = [
        Issue(
            id="SITEMAP_NON_200",
            severity=Severity.CRITICAL,
            category="sitemap",
            url="https://example.com/a",
            title="Sitemap URL returns a non-200 status",
            description="404",
            why_it_matters="x",
            recommended_fix="Fix it",
        ),
        Issue(
            id="META_TITLE_DUPLICATE",
            severity=Severity.MEDIUM,
            category="metadata",
            url="https://example.com/",
            title="Duplicate title",
            description="dup",
            why_it_matters="x",
            recommended_fix="Make unique",
        ),
    ]
    return Report.build(
        site="https://example.com",
        started_at="2026-01-01T00:00:00Z",
        finished_at="2026-01-01T00:01:00Z",
        pages=pages,
        issues=issues,
    )


def test_report_build_aggregates():
    report = _sample_report()
    assert report.total_urls == 2
    assert report.total_issues == 2
    assert report.severity_count(Severity.CRITICAL) == 1
    # Critical sorts before medium.
    assert report.issues[0].severity == Severity.CRITICAL


def test_top_issue_groups_priority():
    report = _sample_report()
    groups = report.top_issue_groups()
    assert groups[0].id == "SITEMAP_NON_200"
    assert groups[0].priority_score == 100


def test_json_report(tmp_path):
    report = _sample_report()
    path = write_json_report(report, tmp_path)
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["total_issues"] == 2
    assert data["site"] == "https://example.com"


def test_csv_reports(tmp_path):
    report = _sample_report()
    issues_path, pages_path = write_csv_reports(report, tmp_path)
    issue_rows = list(csv.DictReader(issues_path.open(encoding="utf-8")))
    page_rows = list(csv.DictReader(pages_path.open(encoding="utf-8")))
    assert issue_rows[0]["issue_id"] == "SITEMAP_NON_200"
    assert any(r["status_code"] == "404" for r in page_rows)


def test_html_report(tmp_path):
    report = _sample_report()
    path = write_html_report(report, tmp_path)
    html = path.read_text(encoding="utf-8")
    assert "OpenIndexability Report" in html
    assert "SITEMAP_NON_200" in html
    assert "https://example.com" in html
