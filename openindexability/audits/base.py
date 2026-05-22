"""Shared context and helpers for audit checks.

Each check is a function ``check(ctx: AuditContext) -> list[Issue]``. Checks are
pure: they read from the context and return issues without mutating shared state.
This keeps every check independently unit-testable.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from openindexability.config.settings import Settings
from openindexability.models.issue import Issue
from openindexability.models.page import Page


@dataclass
class AuditContext:
    """Everything a check needs to evaluate a crawl."""

    settings: Settings
    pages: list[Page]
    # Set of normalized URLs that appeared in the sitemap.
    sitemap_urls: set[str] = field(default_factory=set)
    # Whether robots.txt was present at the origin.
    robots_present: bool = True
    # Sitemap URLs declared inside robots.txt (normalized).
    robots_declared_sitemaps: list[str] = field(default_factory=list)
    # The sitemap URL(s) the user actually audited (for "not declared" check).
    audited_sitemap_urls: list[str] = field(default_factory=list)

    def indexable_pages(self) -> list[Page]:
        return [p for p in self.pages if p.is_indexable]


def make_issue(**kwargs) -> Issue:
    """Thin wrapper so checks read a little more declaratively."""
    return Issue(**kwargs)
