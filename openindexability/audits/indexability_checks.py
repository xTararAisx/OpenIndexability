"""Indexability audit checks (deterministic, no AI)."""

from __future__ import annotations

from openindexability.audits.base import AuditContext, make_issue
from openindexability.models.issue import Issue, Severity

CATEGORY = "indexability"


def check_meta_noindex(ctx: AuditContext) -> list[Issue]:
    issues: list[Issue] = []
    for page in ctx.pages:
        if page.robots_meta and "noindex" in page.robots_meta.lower():
            issues.append(
                make_issue(
                    id="INDEXABILITY_NOINDEX",
                    severity=Severity.HIGH,
                    category=CATEGORY,
                    url=page.source_url,
                    title="Page has a meta robots noindex",
                    description=f"The page sets meta robots to '{page.robots_meta}'.",
                    why_it_matters="A noindexed page will be excluded from search results.",
                    recommended_fix=(
                        "Remove the noindex directive if this page should appear in search."
                    ),
                    evidence={"robots_meta": page.robots_meta},
                )
            )
    return issues


def check_x_robots_noindex(ctx: AuditContext) -> list[Issue]:
    issues: list[Issue] = []
    for page in ctx.pages:
        if page.x_robots_tag and "noindex" in page.x_robots_tag.lower():
            issues.append(
                make_issue(
                    id="INDEXABILITY_X_ROBOTS_NOINDEX",
                    severity=Severity.HIGH,
                    category=CATEGORY,
                    url=page.source_url,
                    title="Page has an X-Robots-Tag noindex header",
                    description=f"The response sets X-Robots-Tag to '{page.x_robots_tag}'.",
                    why_it_matters="An X-Robots-Tag noindex excludes the page from search results.",
                    recommended_fix=(
                        "Remove the noindex value from the X-Robots-Tag response header if this "
                        "page should be indexed."
                    ),
                    evidence={"x_robots_tag": page.x_robots_tag},
                )
            )
    return issues


def check_blocked_by_robots(ctx: AuditContext) -> list[Issue]:
    issues: list[Issue] = []
    for page in ctx.pages:
        if page.is_blocked_by_robots:
            issues.append(
                make_issue(
                    id="INDEXABILITY_BLOCKED_BY_ROBOTS",
                    severity=Severity.HIGH,
                    category=CATEGORY,
                    url=page.source_url,
                    title="Page is blocked by robots.txt",
                    description="robots.txt disallows crawling of this URL.",
                    why_it_matters=(
                        "Blocked pages cannot be crawled, so their content cannot be indexed."
                    ),
                    recommended_fix="Allow the URL in robots.txt if it should be indexable.",
                    evidence={},
                )
            )
    return issues


def check_non_html(ctx: AuditContext) -> list[Issue]:
    issues: list[Issue] = []
    for page in ctx.pages:
        if page.fetch_error or page.status_code != 200:
            continue
        if not page.is_html:
            issues.append(
                make_issue(
                    id="INDEXABILITY_NON_HTML",
                    severity=Severity.LOW,
                    category=CATEGORY,
                    url=page.source_url,
                    title="Sitemap URL is not an HTML document",
                    description=(
                        f"The URL returned content-type '{page.content_type}', not HTML."
                    ),
                    why_it_matters=(
                        "Non-HTML resources (PDFs, images, feeds) usually do not belong in an "
                        "HTML-page sitemap and cannot carry standard SEO metadata."
                    ),
                    recommended_fix=(
                        "Remove non-HTML URLs from the page sitemap, or use a dedicated sitemap "
                        "for those resource types."
                    ),
                    evidence={"content_type": page.content_type},
                )
            )
    return issues


CHECKS = [
    check_meta_noindex,
    check_x_robots_noindex,
    check_blocked_by_robots,
    check_non_html,
]
