"""Models describing parsed sitemap data."""

from __future__ import annotations

from pydantic import BaseModel, Field


class SitemapEntry(BaseModel):
    """A single ``<url>`` entry from a sitemap."""

    loc: str
    lastmod: str | None = None
    changefreq: str | None = None
    priority: str | None = None
    # Which sitemap file this entry came from (useful for nested indexes).
    source_sitemap: str | None = None


class SitemapParseResult(BaseModel):
    """Result of parsing one or more sitemaps starting from a root URL."""

    root: str
    entries: list[SitemapEntry] = Field(default_factory=list)
    # Sitemap files that were discovered/visited (index members included).
    sitemaps_seen: list[str] = Field(default_factory=list)
    # Non-fatal problems encountered while parsing (e.g. invalid XML in a child).
    errors: list[str] = Field(default_factory=list)

    @property
    def urls(self) -> list[str]:
        """Deduplicated list of entry locations, preserving first-seen order."""
        seen: set[str] = set()
        out: list[str] = []
        for entry in self.entries:
            if entry.loc not in seen:
                seen.add(entry.loc)
                out.append(entry.loc)
        return out
