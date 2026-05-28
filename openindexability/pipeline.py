"""Audit orchestration: sitemap discovery -> fetch -> parse -> audit -> report.

This module wires the crawl layer, audit engine, and reporters into a single
async ``run_audit`` coroutine. The CLI is a thin wrapper around it.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime

from openindexability import __version__
from openindexability.audits.base import AuditContext
from openindexability.audits.engine import run_audits
from openindexability.config.settings import Settings
from openindexability.crawl.fetcher import Fetcher
from openindexability.crawl.html_parser import parse_html
from openindexability.crawl.robots import RobotsRules, fetch_robots
from openindexability.crawl.sitemap import fetch_and_parse_sitemap
from openindexability.models.page import Page
from openindexability.models.report import Report
from openindexability.utils.urls import base_origin, normalize_url

# Candidate sitemap locations when the target is a bare domain.
_SITEMAP_CANDIDATES = ("/sitemap.xml", "/sitemap_index.xml", "/sitemap-index.xml")


@dataclass
class ProgressEvent:
    """Lightweight progress signal for the CLI to render."""

    phase: str
    detail: str = ""


ProgressCallback = "callable[[ProgressEvent], None] | None"


def _now_iso() -> str:
    return datetime.now(UTC).isoformat()


def _looks_like_sitemap(url: str) -> bool:
    low = url.lower()
    return low.endswith((".xml", ".xml.gz")) or "sitemap" in low


async def _discover_sitemap(
    fetcher: Fetcher, target: str, robots: RobotsRules
) -> tuple[str | None, list[str]]:
    """Return (root_sitemap_url, all_candidate_sitemaps_declared)."""
    if _looks_like_sitemap(target):
        return target, [normalize_url(target)]

    # Prefer sitemaps declared in robots.txt.
    if robots.sitemaps:
        return normalize_url(robots.sitemaps[0]), [normalize_url(s) for s in robots.sitemaps]

    origin = base_origin(target).rstrip("/")
    for candidate in _SITEMAP_CANDIDATES:
        url = origin + candidate
        resp = await fetcher.fetch(url)
        if resp.error is None and resp.status_code == 200 and resp.content:
            return normalize_url(url), [normalize_url(url)]
    return None, []


async def _check_file_present(fetcher: Fetcher, target: str, path: str) -> str:
    """Return 'present', 'invalid', or 'missing' for a root-relative file."""
    url = base_origin(target).rstrip("/") + path
    resp = await fetcher.fetch(url)
    if resp.error or resp.status_code != 200 or not resp.content:
        return "missing"
    text = resp.content.decode("utf-8", errors="replace").strip()
    return "present" if text else "invalid"


def _build_page(source_url: str, resp) -> Page:
    page = Page(source_url=source_url)
    if resp.error:
        page.fetch_error = resp.error
        return page
    page.final_url = resp.final_url
    page.status_code = resp.status_code
    page.content_type = resp.content_type
    page.redirect_chain = resp.redirect_chain
    page.response_time_ms = resp.response_time_ms
    page.x_robots_tag = resp.headers.get("x-robots-tag")

    if resp.status_code == 200 and page.is_html and resp.content:
        body = resp.content.decode("utf-8", errors="replace")
        parsed = parse_html(body, page.final_url or source_url)
        page.title = parsed.title
        page.meta_description = parsed.meta_description
        page.canonical = parsed.canonical
        page.robots_meta = parsed.robots_meta
        page.h1_count = parsed.h1_count
        page.h1_text = parsed.h1_text
        page.schema_types = parsed.schema_types
        page.open_graph_tags = parsed.open_graph_tags
        page.twitter_card_tags = parsed.twitter_card_tags
        page.internal_links = parsed.internal_links
        page.external_links = parsed.external_links
        page.word_count = parsed.word_count
    return page


async def run_audit(
    settings: Settings,
    progress: ProgressCallback = None,
) -> Report:
    """Run a full audit and return the assembled :class:`Report`."""

    def emit(phase: str, detail: str = "") -> None:
        if progress:
            progress(ProgressEvent(phase=phase, detail=detail))

    target = settings.target
    if not target:
        raise ValueError("settings.target is required")

    started_at = _now_iso()

    async with Fetcher(settings) as fetcher:
        # 1. robots.txt
        emit("robots", "Fetching robots.txt")
        robots = (
            await fetch_robots(fetcher, target)
            if settings.respect_robots
            else RobotsRules(present=False)
        )

        # 2. Discover + parse sitemap
        emit("sitemap", "Discovering sitemap")
        root_sitemap, declared = await _discover_sitemap(fetcher, target, robots)
        if root_sitemap is None:
            raise RuntimeError(
                "No sitemap could be found. Pass a direct sitemap URL, e.g. "
                "https://example.com/sitemap.xml"
            )

        emit("sitemap", f"Parsing {root_sitemap}")
        sitemap_result = await fetch_and_parse_sitemap(fetcher, root_sitemap)
        urls = sitemap_result.urls[: settings.max_urls]

        # Surface sitemap-level problems instead of silently reporting 0 URLs.
        if not urls:
            detail = "; ".join(sitemap_result.errors) or "the sitemap contained no <loc> URLs"
            raise RuntimeError(f"No URLs could be read from {root_sitemap}: {detail}")
        for err in sitemap_result.errors:
            emit("sitemap", f"warning: {err}")
        emit("sitemap", f"Found {len(urls)} URLs")

        # 3. AI-readiness files (llms.txt)
        llms_status = await _check_file_present(fetcher, target, "/llms.txt")

        # 4. Fetch + parse pages
        emit("crawl", f"Crawling {len(urls)} pages")
        responses = await fetcher.fetch_many(urls)
        pages = [_build_page(url, resp) for url, resp in zip(urls, responses, strict=True)]

    # 5. Robots verdict per page (done after client close; pure CPU)
    if robots.present and settings.respect_robots:
        for page in pages:
            page.is_blocked_by_robots = not robots.is_allowed(
                page.source_url, settings.user_agent
            )

    # 6. Run audits
    emit("audit", "Running audit checks")
    ctx = AuditContext(
        settings=settings,
        pages=pages,
        sitemap_urls={normalize_url(u) for u in urls},
        robots_present=robots.present,
        robots_declared_sitemaps=robots.sitemaps,
        audited_sitemap_urls=sitemap_result.urls,
    )
    # Pass through extra signals used by ai_readiness checks.
    ctx.llms_txt_status = llms_status  # type: ignore[attr-defined]

    issues = run_audits(ctx)

    finished_at = _now_iso()
    emit("report", "Building report")
    return Report.build(
        site=target,
        started_at=started_at,
        finished_at=finished_at,
        pages=pages,
        issues=issues,
        tool_version=__version__,
    )
