"""XML sitemap and sitemap-index parsing.

Pure parsing lives in :func:`parse_sitemap_bytes` so it can be unit-tested with
fixtures and no network. :func:`fetch_and_parse_sitemap` adds the async fetching
and recursion across sitemap indexes.
"""

from __future__ import annotations

import gzip
from typing import TYPE_CHECKING

from lxml import etree

from openindexability.models.sitemap import SitemapEntry, SitemapParseResult
from openindexability.utils.urls import normalize_url

if TYPE_CHECKING:
    from openindexability.crawl.fetcher import Fetcher

# Sitemaps may or may not declare the standard namespace; match on local-name.
_LOC = "loc"
_LASTMOD = "lastmod"
_CHANGEFREQ = "changefreq"
_PRIORITY = "priority"


def _local(tag: object) -> str:
    """Return the namespace-stripped local tag name."""
    if not isinstance(tag, str):
        return ""
    return tag.rsplit("}", 1)[-1].lower()


def _text(element: etree._Element, child_local: str) -> str | None:
    for child in element:
        if _local(child.tag) == child_local:
            return (child.text or "").strip() or None
    return None


def _maybe_gunzip(content: bytes, url: str) -> bytes:
    """Transparently decompress gzipped sitemaps."""
    if url.lower().endswith(".gz") or content[:2] == b"\x1f\x8b":
        try:
            return gzip.decompress(content)
        except OSError:
            return content
    return content


class SitemapKind:
    URLSET = "urlset"
    INDEX = "sitemapindex"
    UNKNOWN = "unknown"


def detect_kind(root: etree._Element) -> str:
    name = _local(root.tag)
    if name == "urlset":
        return SitemapKind.URLSET
    if name == "sitemapindex":
        return SitemapKind.INDEX
    return SitemapKind.UNKNOWN


def parse_sitemap_bytes(
    content: bytes, source_url: str
) -> tuple[str, list[SitemapEntry], list[str]]:
    """Parse raw sitemap bytes.

    Returns ``(kind, entries, child_sitemap_urls)``. For a urlset, ``entries`` is
    populated and ``child_sitemap_urls`` is empty. For a sitemapindex, the reverse.
    Raises ``etree.XMLSyntaxError`` on invalid XML (callers handle this).
    """
    content = _maybe_gunzip(content, source_url)
    parser = etree.XMLParser(recover=False, resolve_entities=False, no_network=True)
    root = etree.fromstring(content, parser=parser)
    kind = detect_kind(root)

    entries: list[SitemapEntry] = []
    children: list[str] = []

    for element in root:
        local = _local(element.tag)
        if kind == SitemapKind.URLSET and local == "url":
            loc = _text(element, _LOC)
            if not loc:
                continue
            entries.append(
                SitemapEntry(
                    loc=normalize_url(loc),
                    lastmod=_text(element, _LASTMOD),
                    changefreq=_text(element, _CHANGEFREQ),
                    priority=_text(element, _PRIORITY),
                    source_sitemap=source_url,
                )
            )
        elif kind == SitemapKind.INDEX and local == "sitemap":
            loc = _text(element, _LOC)
            if loc:
                children.append(normalize_url(loc))

    return kind, entries, children


async def fetch_and_parse_sitemap(
    fetcher: Fetcher,
    root_url: str,
    *,
    max_depth: int = 5,
) -> SitemapParseResult:
    """Fetch ``root_url`` and recursively parse nested sitemap indexes."""
    result = SitemapParseResult(root=root_url)
    visited: set[str] = set()

    async def _visit(url: str, depth: int) -> None:
        norm = normalize_url(url)
        if norm in visited:
            return
        visited.add(norm)
        result.sitemaps_seen.append(norm)

        if depth > max_depth:
            result.errors.append(f"Max sitemap nesting depth exceeded at {norm}")
            return

        resp = await fetcher.fetch(norm)
        if resp.error:
            result.errors.append(f"Failed to fetch sitemap {norm}: {resp.error}")
            return
        if resp.status_code != 200 or resp.content is None:
            result.errors.append(f"Sitemap {norm} returned status {resp.status_code}")
            return

        try:
            kind, entries, children = parse_sitemap_bytes(resp.content, norm)
        except etree.XMLSyntaxError as exc:
            result.errors.append(f"Invalid XML in sitemap {norm}: {exc}")
            return

        if kind == SitemapKind.UNKNOWN:
            result.errors.append(f"Unrecognized sitemap root element in {norm}")
            return

        result.entries.extend(entries)
        for child in children:
            await _visit(child, depth + 1)

    await _visit(root_url, 0)
    return result
