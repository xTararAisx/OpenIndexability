"""End-to-end pipeline test against a fully mocked site (no network)."""

from __future__ import annotations

import httpx
import pytest
import respx

from openindexability.config.settings import Settings
from openindexability.pipeline import run_audit

ROBOTS = """User-agent: *
Disallow: /private/
Sitemap: https://site.test/sitemap.xml
"""

SITEMAP = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>https://site.test/</loc></url>
  <url><loc>https://site.test/about</loc></url>
  <url><loc>https://site.test/private/secret</loc></url>
  <url><loc>https://site.test/gone</loc></url>
</urlset>
"""

HOME = """<html><head>
<title>Site Test Home Page Title</title>
<meta name="description" content="This is the home page of the test site and it has a reasonably long description for testing purposes only.">
<link rel="canonical" href="https://site.test/">
</head><body><h1>Home</h1><p>Welcome to the test site home page content here.</p></body></html>"""

ABOUT_NOINDEX = """<html><head>
<title>About</title>
<meta name="robots" content="noindex">
</head><body><h1>About</h1></body></html>"""


@pytest.mark.asyncio
@respx.mock
async def test_full_pipeline():
    respx.get("https://site.test/robots.txt").mock(
        return_value=httpx.Response(200, text=ROBOTS)
    )
    respx.get("https://site.test/sitemap.xml").mock(
        return_value=httpx.Response(
            200, text=SITEMAP, headers={"content-type": "application/xml"}
        )
    )
    respx.get("https://site.test/llms.txt").mock(return_value=httpx.Response(404))
    respx.get("https://site.test/").mock(
        return_value=httpx.Response(200, text=HOME, headers={"content-type": "text/html"})
    )
    respx.get("https://site.test/about").mock(
        return_value=httpx.Response(
            200, text=ABOUT_NOINDEX, headers={"content-type": "text/html"}
        )
    )
    respx.get("https://site.test/private/secret").mock(
        return_value=httpx.Response(200, text="<html></html>", headers={"content-type": "text/html"})
    )
    respx.get("https://site.test/gone").mock(return_value=httpx.Response(404))

    settings = Settings(target="https://site.test", concurrency=4)
    report = await run_audit(settings)

    assert report.total_urls == 4
    ids = {i.id for i in report.issues}
    # /gone is a 404 in the sitemap
    assert "SITEMAP_NON_200" in ids
    # /about is noindexed
    assert "SITEMAP_NOINDEX_URL" in ids
    # /private/secret is blocked by robots
    assert "SITEMAP_BLOCKED_BY_ROBOTS" in ids
    # llms.txt missing
    assert "AI_LLMSTXT_MISSING" in ids

    blocked = [p for p in report.pages if p.source_url.endswith("/private/secret")][0]
    assert blocked.is_blocked_by_robots
