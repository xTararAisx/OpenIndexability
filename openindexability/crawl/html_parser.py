"""Extract SEO-relevant fields from an HTML document using selectolax."""

from __future__ import annotations

import json
from dataclasses import dataclass, field

from selectolax.parser import HTMLParser

from openindexability.utils.urls import is_http_url, resolve_url, same_host


@dataclass
class ParsedHTML:
    """Structured SEO data extracted from one HTML page."""

    title: str | None = None
    meta_description: str | None = None
    canonical: str | None = None
    robots_meta: str | None = None
    h1_count: int = 0
    h1_text: list[str] = field(default_factory=list)
    schema_types: list[str] = field(default_factory=list)
    open_graph_tags: list[str] = field(default_factory=list)
    twitter_card_tags: list[str] = field(default_factory=list)
    internal_links: list[str] = field(default_factory=list)
    external_links: list[str] = field(default_factory=list)
    word_count: int = 0


def _attr(node, name: str) -> str | None:
    if node is None:
        return None
    value = node.attributes.get(name)
    return value.strip() if value else None


def _collect_schema_types(tree: HTMLParser) -> list[str]:
    types: list[str] = []
    for node in tree.css('script[type="application/ld+json"]'):
        text = node.text(deep=True, strip=True)
        if not text:
            continue
        try:
            data = json.loads(text)
        except (json.JSONDecodeError, ValueError):
            # Malformed JSON-LD is detected as its own issue elsewhere.
            types.append("__INVALID__")
            continue
        types.extend(_extract_types(data))
    return types


def _extract_types(data: object) -> list[str]:
    found: list[str] = []
    if isinstance(data, dict):
        t = data.get("@type")
        if isinstance(t, str):
            found.append(t)
        elif isinstance(t, list):
            found.extend(str(x) for x in t)
        if "@graph" in data:
            found.extend(_extract_types(data["@graph"]))
    elif isinstance(data, list):
        for item in data:
            found.extend(_extract_types(item))
    return found


def parse_html(body: str, base_url: str) -> ParsedHTML:
    """Parse an HTML document and return SEO fields, resolving links vs base_url."""
    tree = HTMLParser(body)
    out = ParsedHTML()

    # Title
    title_node = tree.css_first("title")
    if title_node:
        out.title = title_node.text(strip=True) or None

    # Meta tags
    for node in tree.css("meta"):
        name = (_attr(node, "name") or "").lower()
        prop = (_attr(node, "property") or "").lower()
        content = _attr(node, "content")
        if name == "description" and content:
            out.meta_description = content
        elif name == "robots" and content:
            out.robots_meta = content
        elif prop.startswith("og:"):
            out.open_graph_tags.append(prop)
        elif name.startswith("twitter:"):
            out.twitter_card_tags.append(name)

    # Canonical
    for node in tree.css('link[rel="canonical"]'):
        href = _attr(node, "href")
        if href:
            out.canonical = resolve_url(base_url, href)
            break

    # H1s
    h1s = [n.text(strip=True) for n in tree.css("h1")]
    h1s = [h for h in h1s if h]
    out.h1_count = len(h1s)
    out.h1_text = h1s

    # Schema
    out.schema_types = _collect_schema_types(tree)

    # Links
    internal: list[str] = []
    external: list[str] = []
    for node in tree.css("a[href]"):
        href = _attr(node, "href")
        if not href or href.startswith(("#", "mailto:", "tel:", "javascript:")):
            continue
        resolved = resolve_url(base_url, href)
        if not is_http_url(resolved):
            continue
        if same_host(resolved, base_url):
            internal.append(resolved)
        else:
            external.append(resolved)
    out.internal_links = internal
    out.external_links = external

    # Word count from visible body text
    body_node = tree.css_first("body")
    text = body_node.text(separator=" ", strip=True) if body_node else tree.text(strip=True)
    out.word_count = len(text.split()) if text else 0

    return out
