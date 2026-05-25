"""Audit engine: run enabled check categories and collect issues."""

from __future__ import annotations

from openindexability.audits import (
    ai_readiness_checks,
    canonical_checks,
    indexability_checks,
    metadata_checks,
    robots_checks,
    schema_checks,
    sitemap_checks,
)
from openindexability.audits.base import AuditContext
from openindexability.models.issue import Issue

# Map module -> attribute name on ChecksToggle that enables it.
_CATEGORY_MODULES = [
    (sitemap_checks, "sitemap"),
    (robots_checks, "robots"),
    (indexability_checks, "indexability"),
    (canonical_checks, "canonical"),
    (metadata_checks, "metadata"),
    (schema_checks, "schema_"),
    (ai_readiness_checks, "ai_readiness"),
]


def run_audits(ctx: AuditContext) -> list[Issue]:
    """Run every enabled check and return the combined list of issues."""
    toggles = ctx.settings.checks
    issues: list[Issue] = []
    for module, toggle_attr in _CATEGORY_MODULES:
        if not getattr(toggles, toggle_attr, True):
            continue
        for check in module.CHECKS:
            issues.extend(check(ctx))
    return issues
