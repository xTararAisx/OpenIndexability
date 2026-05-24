"""Title and meta-description audit checks."""

from __future__ import annotations

from collections import defaultdict

from openindexability.audits.base import AuditContext, make_issue
from openindexability.models.issue import Issue, Severity
from openindexability.models.page import Page

CATEGORY = "metadata"


def _eligible(ctx: AuditContext) -> list[Page]:
    """Only audit metadata for indexable HTML pages."""
    return [p for p in ctx.pages if p.is_indexable]


def check_title(ctx: AuditContext) -> list[Issue]:
    th = ctx.settings.thresholds
    issues: list[Issue] = []
    for page in _eligible(ctx):
        title = (page.title or "").strip()
        if not title:
            issues.append(
                make_issue(
                    id="META_TITLE_MISSING",
                    severity=Severity.HIGH,
                    category=CATEGORY,
                    url=page.source_url,
                    title="Missing title tag",
                    description="The page has no <title> or it is empty.",
                    why_it_matters=(
                        "The title is the primary clickable headline in search results and a "
                        "strong relevance signal."
                    ),
                    recommended_fix=(
                        "Add a unique, descriptive <title> of roughly 50-60 characters."
                    ),
                    evidence={},
                )
            )
            continue
        length = len(title)
        if length < th.title_min_length:
            issues.append(
                make_issue(
                    id="META_TITLE_TOO_SHORT",
                    severity=Severity.LOW,
                    category=CATEGORY,
                    url=page.source_url,
                    title="Title is too short",
                    description=f"The title is {length} characters (min {th.title_min_length}).",
                    why_it_matters=(
                        "Very short titles waste an opportunity to add relevant context."
                    ),
                    recommended_fix="Expand the title to better describe the page.",
                    evidence={"length": length, "title": title},
                )
            )
        elif length > th.title_max_length:
            issues.append(
                make_issue(
                    id="META_TITLE_TOO_LONG",
                    severity=Severity.LOW,
                    category=CATEGORY,
                    url=page.source_url,
                    title="Title is too long",
                    description=f"The title is {length} characters (max {th.title_max_length}).",
                    why_it_matters="Long titles get truncated in search results.",
                    recommended_fix=(
                        "Shorten the title so the key message fits within ~60 characters."
                    ),
                    evidence={"length": length, "title": title},
                )
            )
    return issues


def check_meta_description(ctx: AuditContext) -> list[Issue]:
    th = ctx.settings.thresholds
    issues: list[Issue] = []
    for page in _eligible(ctx):
        desc = (page.meta_description or "").strip()
        if not desc:
            issues.append(
                make_issue(
                    id="META_DESCRIPTION_MISSING",
                    severity=Severity.MEDIUM,
                    category=CATEGORY,
                    url=page.source_url,
                    title="Missing meta description",
                    description="The page has no meta description.",
                    why_it_matters=(
                        "The meta description often becomes the search snippet and influences "
                        "click-through rate."
                    ),
                    recommended_fix=(
                        "Add a compelling meta description of roughly 120-155 characters."
                    ),
                    evidence={},
                )
            )
            continue
        length = len(desc)
        if length < th.meta_description_min_length:
            issues.append(
                make_issue(
                    id="META_DESCRIPTION_TOO_SHORT",
                    severity=Severity.LOW,
                    category=CATEGORY,
                    url=page.source_url,
                    title="Meta description is too short",
                    description=(
                        f"The meta description is {length} characters "
                        f"(min {th.meta_description_min_length})."
                    ),
                    why_it_matters="Short descriptions underuse the available snippet space.",
                    recommended_fix="Expand the description to summarize the page more fully.",
                    evidence={"length": length},
                )
            )
        elif length > th.meta_description_max_length:
            issues.append(
                make_issue(
                    id="META_DESCRIPTION_TOO_LONG",
                    severity=Severity.LOW,
                    category=CATEGORY,
                    url=page.source_url,
                    title="Meta description is too long",
                    description=(
                        f"The meta description is {length} characters "
                        f"(max {th.meta_description_max_length})."
                    ),
                    why_it_matters="Long descriptions get truncated in search results.",
                    recommended_fix="Trim the description so the key message is not cut off.",
                    evidence={"length": length},
                )
            )
    return issues


def check_duplicate_titles(ctx: AuditContext) -> list[Issue]:
    return _duplicate_check(
        ctx,
        accessor=lambda p: (p.title or "").strip().lower(),
        issue_id="META_TITLE_DUPLICATE",
        label="title",
        field="title",
    )


def check_duplicate_descriptions(ctx: AuditContext) -> list[Issue]:
    return _duplicate_check(
        ctx,
        accessor=lambda p: (p.meta_description or "").strip().lower(),
        issue_id="META_DESCRIPTION_DUPLICATE",
        label="meta description",
        field="meta_description",
    )


def _duplicate_check(ctx, accessor, issue_id, label, field) -> list[Issue]:
    groups: dict[str, list[Page]] = defaultdict(list)
    for page in _eligible(ctx):
        value = accessor(page)
        if value:
            groups[value].append(page)

    issues: list[Issue] = []
    for pages in groups.values():
        if len(pages) < 2:
            continue
        other_urls = [p.source_url for p in pages]
        for page in pages:
            issues.append(
                make_issue(
                    id=issue_id,
                    severity=Severity.MEDIUM,
                    category=CATEGORY,
                    url=page.source_url,
                    title=f"Duplicate {label}",
                    description=(
                        f"This {label} is shared by {len(pages)} indexable pages."
                    ),
                    why_it_matters=(
                        f"Duplicate {label}s make pages look interchangeable to search engines "
                        "and weaken per-page relevance."
                    ),
                    recommended_fix=f"Write a unique {label} for each page.",
                    evidence={
                        "value": getattr(page, field),
                        "shared_with": [u for u in other_urls if u != page.source_url][:10],
                        "count": len(pages),
                    },
                )
            )
    return issues


CHECKS = [
    check_title,
    check_meta_description,
    check_duplicate_titles,
    check_duplicate_descriptions,
]
