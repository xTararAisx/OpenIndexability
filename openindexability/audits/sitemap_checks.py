"""Sitemap-level audit checks."""

from __future__ import annotations

from collections import Counter

from openindexability.audits.base import AuditContext, make_issue
from openindexability.models.issue import Issue, Severity
from openindexability.utils.urls import normalize_url, same_url

CATEGORY = "sitemap"


def check_non_200(ctx: AuditContext) -> list[Issue]:
    issues: list[Issue] = []
    for page in ctx.pages:
        if page.fetch_error:
            continue
        if page.status_code is not None and page.status_code != 200 and not page.redirected:
            issues.append(
                make_issue(
                    id="SITEMAP_NON_200",
                    severity=Severity.CRITICAL if page.status_code >= 400 else Severity.HIGH,
                    category=CATEGORY,
                    url=page.source_url,
                    title="Sitemap URL returns a non-200 status",
                    description=(
                        f"This sitemap URL returned HTTP {page.status_code}. Search engines "
                        "expect sitemap URLs to resolve to indexable 200 pages."
                    ),
                    why_it_matters=(
                        "Non-200 URLs in a sitemap waste crawl budget and signal a low-quality "
                        "sitemap, which can reduce trust in all submitted URLs."
                    ),
                    recommended_fix=(
                        "Remove this URL from the sitemap or fix the page so it returns 200."
                    ),
                    evidence={"status_code": page.status_code},
                )
            )
    return issues


def check_redirects(ctx: AuditContext) -> list[Issue]:
    issues: list[Issue] = []
    for page in ctx.pages:
        if page.fetch_error:
            continue
        if page.redirected and page.status_code == 200:
            issues.append(
                make_issue(
                    id="SITEMAP_REDIRECT_URL",
                    severity=Severity.HIGH,
                    category=CATEGORY,
                    url=page.source_url,
                    title="Sitemap URL redirects to another URL",
                    description=(
                        f"This URL redirects to {page.final_url}. Sitemaps should list the "
                        "final canonical URL, not redirecting URLs."
                    ),
                    why_it_matters=(
                        "Redirecting sitemap URLs waste crawl budget and dilute signals between "
                        "the source and destination URLs."
                    ),
                    recommended_fix=(
                        f"Replace this URL with its final destination: {page.final_url}"
                    ),
                    evidence={
                        "final_url": page.final_url,
                        "redirect_chain": page.redirect_chain,
                    },
                )
            )
    return issues


def check_noindex(ctx: AuditContext) -> list[Issue]:
    issues: list[Issue] = []
    for page in ctx.pages:
        if page.has_noindex:
            issues.append(
                make_issue(
                    id="SITEMAP_NOINDEX_URL",
                    severity=Severity.CRITICAL,
                    category=CATEGORY,
                    url=page.source_url,
                    title="Sitemap URL is set to noindex",
                    description=(
                        "This URL is in the sitemap but carries a noindex directive "
                        "(meta robots or X-Robots-Tag), which is contradictory."
                    ),
                    why_it_matters=(
                        "Submitting a noindexed URL tells search engines to crawl a page you have "
                        "explicitly asked them not to index, sending mixed signals."
                    ),
                    recommended_fix=(
                        "Either remove the noindex directive (if the page should be indexed) or "
                        "remove the URL from the sitemap (if it should not)."
                    ),
                    evidence={
                        "robots_meta": page.robots_meta,
                        "x_robots_tag": page.x_robots_tag,
                    },
                )
            )
    return issues


def check_canonical_mismatch(ctx: AuditContext) -> list[Issue]:
    issues: list[Issue] = []
    for page in ctx.pages:
        if not page.canonical or page.status_code != 200:
            continue
        target = page.final_url or page.source_url
        if not same_url(page.canonical, target):
            issues.append(
                make_issue(
                    id="SITEMAP_CANONICAL_MISMATCH",
                    severity=Severity.HIGH,
                    category=CATEGORY,
                    url=page.source_url,
                    title="Sitemap URL canonicalizes to a different URL",
                    description=(
                        f"This URL declares a canonical of {page.canonical}, which differs from "
                        "the URL listed in the sitemap."
                    ),
                    why_it_matters=(
                        "When a sitemap URL points its canonical elsewhere, search engines may "
                        "drop the submitted URL in favor of the canonical, making the sitemap "
                        "entry misleading."
                    ),
                    recommended_fix=(
                        f"List the canonical URL in the sitemap instead: {page.canonical}"
                    ),
                    evidence={"canonical": page.canonical, "final_url": target},
                )
            )
    return issues


def check_blocked_by_robots(ctx: AuditContext) -> list[Issue]:
    issues: list[Issue] = []
    for page in ctx.pages:
        if page.is_blocked_by_robots:
            issues.append(
                make_issue(
                    id="SITEMAP_BLOCKED_BY_ROBOTS",
                    severity=Severity.CRITICAL,
                    category=CATEGORY,
                    url=page.source_url,
                    title="Sitemap URL is blocked by robots.txt",
                    description=(
                        "This URL is listed in the sitemap but disallowed by robots.txt, so "
                        "crawlers cannot fetch it."
                    ),
                    why_it_matters=(
                        "A blocked sitemap URL can never be crawled or indexed normally, so its "
                        "presence in the sitemap is contradictory."
                    ),
                    recommended_fix=(
                        "Either allow the URL in robots.txt or remove it from the sitemap."
                    ),
                    evidence={},
                )
            )
    return issues


def check_duplicate_urls(ctx: AuditContext) -> list[Issue]:
    """Detect URLs that appear more than once in the sitemap (after normalization)."""
    counts: Counter[str] = Counter(normalize_url(u) for u in ctx.audited_sitemap_urls)
    issues: list[Issue] = []
    for url, count in counts.items():
        if count > 1:
            issues.append(
                make_issue(
                    id="SITEMAP_DUPLICATE_URL",
                    severity=Severity.LOW,
                    category=CATEGORY,
                    url=url,
                    title="Sitemap contains a duplicate URL",
                    description=f"This URL appears {count} times in the sitemap.",
                    why_it_matters=(
                        "Duplicate entries bloat the sitemap and can indicate generation bugs."
                    ),
                    recommended_fix="Deduplicate URLs in your sitemap generator.",
                    evidence={"occurrences": count},
                )
            )
    return issues


CHECKS = [
    check_non_200,
    check_redirects,
    check_noindex,
    check_canonical_mismatch,
    check_blocked_by_robots,
    check_duplicate_urls,
]
