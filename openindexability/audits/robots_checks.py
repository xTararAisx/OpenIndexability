"""robots.txt audit checks."""

from __future__ import annotations

from openindexability.audits.base import AuditContext, make_issue
from openindexability.models.issue import Issue, Severity
from openindexability.utils.urls import normalize_url

CATEGORY = "robots"


def check_robots_missing(ctx: AuditContext) -> list[Issue]:
    if ctx.robots_present:
        return []
    return [
        make_issue(
            id="ROBOTS_MISSING",
            severity=Severity.INFO,
            category=CATEGORY,
            url=None,
            title="No robots.txt found",
            description="The site does not serve a robots.txt file at its root.",
            why_it_matters=(
                "robots.txt is where crawlers look for crawl directives and sitemap "
                "declarations. Its absence is not fatal but is worth noting."
            ),
            recommended_fix=(
                "Add a robots.txt that declares your sitemap, e.g. 'Sitemap: "
                "https://example.com/sitemap.xml'."
            ),
            evidence={},
        )
    ]


def check_sitemap_not_declared(ctx: AuditContext) -> list[Issue]:
    if not ctx.robots_present or not ctx.audited_sitemap_urls:
        return []
    declared = {normalize_url(u) for u in ctx.robots_declared_sitemaps}
    audited = {normalize_url(u) for u in ctx.audited_sitemap_urls}
    if declared & audited:
        return []
    return [
        make_issue(
            id="ROBOTS_SITEMAP_NOT_DECLARED",
            severity=Severity.LOW,
            category=CATEGORY,
            url=None,
            title="Sitemap is not declared in robots.txt",
            description=(
                "The audited sitemap is not referenced by a 'Sitemap:' line in robots.txt."
            ),
            why_it_matters=(
                "Declaring the sitemap in robots.txt helps search engines discover it even "
                "without manual submission."
            ),
            recommended_fix=(
                f"Add a line to robots.txt: 'Sitemap: {ctx.audited_sitemap_urls[0]}'."
            ),
            evidence={"declared": sorted(declared)},
        )
    ]


# Note: per-page "blocked by robots" is reported as SITEMAP_BLOCKED_BY_ROBOTS
# (sitemap context) and INDEXABILITY_BLOCKED_BY_ROBOTS (indexability context).
CHECKS = [check_robots_missing, check_sitemap_not_declared]
