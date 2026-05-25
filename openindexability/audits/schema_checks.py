"""Structured data (schema.org / JSON-LD) audit checks."""

from __future__ import annotations

from openindexability.audits.base import AuditContext, make_issue
from openindexability.models.issue import Issue, Severity

CATEGORY = "schema"

INVALID = "__INVALID__"


def check_schema_missing(ctx: AuditContext) -> list[Issue]:
    issues: list[Issue] = []
    for page in ctx.pages:
        if not page.is_indexable:
            continue
        real_types = [t for t in page.schema_types if t != INVALID]
        if not real_types:
            issues.append(
                make_issue(
                    id="SCHEMA_MISSING",
                    severity=Severity.LOW,
                    category=CATEGORY,
                    url=page.source_url,
                    title="Page has no structured data",
                    description="No valid JSON-LD structured data was found on the page.",
                    why_it_matters=(
                        "Structured data helps search engines and AI crawlers understand entities "
                        "and can enable rich results."
                    ),
                    recommended_fix=(
                        "Add relevant JSON-LD schema (e.g. Article, Product, BreadcrumbList) "
                        "describing the page."
                    ),
                    evidence={},
                )
            )
    return issues


def check_invalid_jsonld(ctx: AuditContext) -> list[Issue]:
    issues: list[Issue] = []
    for page in ctx.pages:
        if INVALID in page.schema_types:
            issues.append(
                make_issue(
                    id="SCHEMA_INVALID_JSONLD",
                    severity=Severity.MEDIUM,
                    category=CATEGORY,
                    url=page.source_url,
                    title="Page contains invalid JSON-LD",
                    description="A <script type=\"application/ld+json\"> block failed to parse.",
                    why_it_matters=(
                        "Malformed JSON-LD is ignored by search engines, so any intended rich "
                        "results will not appear."
                    ),
                    recommended_fix="Fix the JSON-LD so it is valid JSON.",
                    evidence={},
                )
            )
    return issues


def check_organization_schema(ctx: AuditContext) -> list[Issue]:
    """Flag a homepage that lacks Organization/LocalBusiness/Person schema."""
    issues: list[Issue] = []
    org_types = {"organization", "localbusiness", "person"}
    for page in ctx.pages:
        if not page.is_indexable or not _looks_like_homepage(page.source_url):
            continue
        present = {t.lower() for t in page.schema_types}
        if not (present & org_types):
            issues.append(
                make_issue(
                    id="SCHEMA_ORGANIZATION_MISSING",
                    severity=Severity.LOW,
                    category=CATEGORY,
                    url=page.source_url,
                    title="Homepage is missing Organization/LocalBusiness schema",
                    description=(
                        "The homepage does not declare Organization, LocalBusiness, or Person "
                        "structured data."
                    ),
                    why_it_matters=(
                        "Entity schema on the homepage strengthens how search engines and AI "
                        "models understand who you are."
                    ),
                    recommended_fix=(
                        "Add Organization (or LocalBusiness/Person) JSON-LD with name, url, and "
                        "logo on the homepage."
                    ),
                    evidence={"schema_types": page.schema_types},
                )
            )
    return issues


def _looks_like_homepage(url: str) -> bool:
    from urllib.parse import urlsplit

    path = urlsplit(url).path or "/"
    return path in ("", "/")


CHECKS = [check_schema_missing, check_invalid_jsonld, check_organization_schema]
