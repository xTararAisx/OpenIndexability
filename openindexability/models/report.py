"""The Report model — the full result of an audit run."""

from __future__ import annotations

from collections import Counter

from pydantic import BaseModel, Field

from openindexability.models.issue import Issue, Severity
from openindexability.models.page import Page


class IssueGroup(BaseModel):
    """Issues sharing the same issue id, aggregated for prioritization."""

    id: str
    severity: Severity
    category: str
    title: str
    count: int
    priority_score: int
    example_urls: list[str] = Field(default_factory=list)


class Report(BaseModel):
    """Aggregate result of an audit, serializable to crawl.json."""

    site: str
    started_at: str
    finished_at: str
    tool_version: str = ""
    total_urls: int = 0
    total_issues: int = 0
    issues_by_severity: dict[str, int] = Field(default_factory=dict)
    pages: list[Page] = Field(default_factory=list)
    issues: list[Issue] = Field(default_factory=list)

    @classmethod
    def build(
        cls,
        site: str,
        started_at: str,
        finished_at: str,
        pages: list[Page],
        issues: list[Issue],
        tool_version: str = "",
    ) -> Report:
        """Construct a report and compute derived aggregates."""
        by_sev: Counter[str] = Counter(i.severity.value for i in issues)
        sorted_issues = sorted(issues, key=lambda i: (i.severity.rank, i.id, i.url or ""))
        return cls(
            site=site,
            started_at=started_at,
            finished_at=finished_at,
            tool_version=tool_version,
            total_urls=len(pages),
            total_issues=len(issues),
            issues_by_severity=dict(by_sev),
            pages=pages,
            issues=sorted_issues,
        )

    def severity_count(self, severity: Severity) -> int:
        return self.issues_by_severity.get(severity.value, 0)

    def top_issue_groups(self, limit: int = 5) -> list[IssueGroup]:
        """Group issues by id and rank by priority score (severity * count)."""
        buckets: dict[str, list[Issue]] = {}
        for issue in self.issues:
            buckets.setdefault(issue.id, []).append(issue)

        groups: list[IssueGroup] = []
        for issue_id, items in buckets.items():
            first = items[0]
            groups.append(
                IssueGroup(
                    id=issue_id,
                    severity=first.severity,
                    category=first.category,
                    title=first.title,
                    count=len(items),
                    priority_score=first.severity.weight * len(items),
                    example_urls=[i.url for i in items if i.url][:5],
                )
            )
        groups.sort(key=lambda g: (-g.priority_score, g.severity.rank))
        return groups[:limit]
