"""Typed data models for OpenIndexability."""

from openindexability.models.issue import Issue, Severity
from openindexability.models.page import Page
from openindexability.models.report import Report
from openindexability.models.sitemap import SitemapEntry, SitemapParseResult

__all__ = [
    "Issue",
    "Severity",
    "Page",
    "Report",
    "SitemapEntry",
    "SitemapParseResult",
]
