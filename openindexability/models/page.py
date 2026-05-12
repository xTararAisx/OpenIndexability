"""The Page model — everything we learn about a single crawled URL."""

from __future__ import annotations

from pydantic import BaseModel, Field


class Page(BaseModel):
    """Crawl + parse result for one URL from the sitemap."""

    source_url: str
    final_url: str | None = None
    status_code: int | None = None
    content_type: str | None = None
    redirect_chain: list[str] = Field(default_factory=list)
    response_time_ms: int | None = None

    is_blocked_by_robots: bool = False

    # Parsed HTML fields
    title: str | None = None
    meta_description: str | None = None
    canonical: str | None = None
    robots_meta: str | None = None
    x_robots_tag: str | None = None
    h1_count: int = 0
    h1_text: list[str] = Field(default_factory=list)
    schema_types: list[str] = Field(default_factory=list)
    open_graph_tags: list[str] = Field(default_factory=list)
    twitter_card_tags: list[str] = Field(default_factory=list)
    internal_links: list[str] = Field(default_factory=list)
    external_links: list[str] = Field(default_factory=list)
    word_count: int = 0

    fetch_error: str | None = None

    @property
    def is_html(self) -> bool:
        if not self.content_type:
            return False
        return "html" in self.content_type.lower()

    @property
    def redirected(self) -> bool:
        return bool(self.final_url and self.final_url != self.source_url)

    @property
    def has_noindex(self) -> bool:
        """True if a meta robots or X-Robots-Tag noindex directive is present."""
        for value in (self.robots_meta, self.x_robots_tag):
            if value and "noindex" in value.lower():
                return True
        return False

    @property
    def is_indexable(self) -> bool:
        """Best-effort deterministic indexability verdict (no AI)."""
        if self.fetch_error:
            return False
        if self.is_blocked_by_robots:
            return False
        if self.status_code != 200:
            return False
        if not self.is_html:
            return False
        if self.has_noindex:
            return False
        return True
