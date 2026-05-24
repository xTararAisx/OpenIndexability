"""Canonical tag audit checks."""

from __future__ import annotations

from openindexability.audits.base import AuditContext, make_issue
from openindexability.models.issue import Issue, Severity
from openindexability.utils.urls import normalize_url, same_host, same_url

CATEGORY = "canonical"


def check_missing_canonical(ctx: AuditContext) -> list[Issue]:
    issues: list[Issue] = []
    for page in ctx.pages:
        if not page.is_html or page.status_code != 200:
            continue
        if not page.canonical:
            issues.append(
                make_issue(
                    id="CANONICAL_MISSING",
                    severity=Severity.MEDIUM,
                    category=CATEGORY,
                    url=page.source_url,
                    title="Page is missing a canonical tag",
                    description="No rel=canonical link was found in the page head.",
                    why_it_matters=(
                        "Without a canonical, search engines must guess which URL is preferred, "
                        "which can lead to duplicate-content dilution."
                    ),
                    recommended_fix=(
                        "Add a self-referencing canonical: "
                        f'<link rel="canonical" href="{page.final_url or page.source_url}">'
                    ),
                    evidence={},
                )
            )
    return issues


def check_canonical_different_domain(ctx: AuditContext) -> list[Issue]:
    issues: list[Issue] = []
    for page in ctx.pages:
        if not page.canonical:
            continue
        target = page.final_url or page.source_url
        if not same_host(page.canonical, target):
            issues.append(
                make_issue(
                    id="CANONICAL_DIFFERENT_DOMAIN",
                    severity=Severity.HIGH,
                    category=CATEGORY,
                    url=page.source_url,
                    title="Canonical points to a different domain",
                    description=f"The canonical URL ({page.canonical}) is on another domain.",
                    why_it_matters=(
                        "A cross-domain canonical tells search engines to credit a different "
                        "site, which is rarely intended and can deindex the page."
                    ),
                    recommended_fix=(
                        "Point the canonical to the correct URL on this domain unless you truly "
                        "intend to consolidate to the other domain."
                    ),
                    evidence={"canonical": page.canonical},
                )
            )
    return issues


def _page_index(ctx: AuditContext) -> dict[str, object]:
    index: dict[str, object] = {}
    for page in ctx.pages:
        index[normalize_url(page.source_url)] = page
        if page.final_url:
            index[normalize_url(page.final_url)] = page
    return index


def check_canonical_target_health(ctx: AuditContext) -> list[Issue]:
    """If the canonical target was also crawled, flag redirecting/non-200 targets."""
    index = _page_index(ctx)
    issues: list[Issue] = []
    for page in ctx.pages:
        if not page.canonical:
            continue
        target = index.get(normalize_url(page.canonical))
        if target is None:
            continue
        # Avoid double-reporting a self canonical.
        if same_url(page.canonical, page.final_url or page.source_url):
            continue
        if getattr(target, "status_code", None) not in (None, 200):
            issues.append(
                make_issue(
                    id="CANONICAL_NON_200_TARGET",
                    severity=Severity.HIGH,
                    category=CATEGORY,
                    url=page.source_url,
                    title="Canonical points to a non-200 URL",
                    description=(
                        f"The canonical target {page.canonical} returned status "
                        f"{getattr(target, 'status_code', None)}."
                    ),
                    why_it_matters=(
                        "Canonicalizing to a broken URL can cause the page to be dropped from "
                        "the index entirely."
                    ),
                    recommended_fix="Point the canonical at a working 200 URL.",
                    evidence={"target_status": getattr(target, "status_code", None)},
                )
            )
        elif getattr(target, "redirected", False):
            issues.append(
                make_issue(
                    id="CANONICAL_REDIRECT_TARGET",
                    severity=Severity.MEDIUM,
                    category=CATEGORY,
                    url=page.source_url,
                    title="Canonical points to a redirecting URL",
                    description=(
                        f"The canonical target {page.canonical} redirects elsewhere."
                    ),
                    why_it_matters=(
                        "Canonicals should point to the final destination URL, not a redirect."
                    ),
                    recommended_fix="Update the canonical to the final destination URL.",
                    evidence={"target_final_url": getattr(target, "final_url", None)},
                )
            )
    return issues


CHECKS = [
    check_missing_canonical,
    check_canonical_different_domain,
    check_canonical_target_health,
]
