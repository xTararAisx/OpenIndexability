import pytest
from lxml import etree

from openindexability.crawl.sitemap import SitemapKind, parse_sitemap_bytes
from tests.conftest import read_fixture_bytes


def test_parse_basic_urlset():
    content = read_fixture_bytes("sitemaps", "basic.xml")
    kind, entries, children = parse_sitemap_bytes(content, "https://example.com/sitemap.xml")
    assert kind == SitemapKind.URLSET
    assert children == []
    locs = [e.loc for e in entries]
    # Trailing slash on /contact/ is normalized.
    assert "https://example.com/contact" in locs
    # lastmod/changefreq/priority parsed on the first entry.
    home = entries[0]
    assert home.lastmod == "2026-01-01"
    assert home.changefreq == "weekly"
    assert home.priority == "1.0"


def test_parse_sitemap_index():
    content = read_fixture_bytes("sitemaps", "index.xml")
    kind, entries, children = parse_sitemap_bytes(content, "https://example.com/sitemap.xml")
    assert kind == SitemapKind.INDEX
    assert entries == []
    assert "https://example.com/sitemap-pages.xml" in children
    assert "https://example.com/sitemap-posts.xml" in children


def test_invalid_xml_raises():
    content = read_fixture_bytes("sitemaps", "invalid.xml")
    with pytest.raises(etree.XMLSyntaxError):
        parse_sitemap_bytes(content, "https://example.com/sitemap.xml")


def test_gzipped_sitemap_is_decompressed():
    import gzip

    raw = read_fixture_bytes("sitemaps", "basic.xml")
    gz = gzip.compress(raw)
    kind, entries, _ = parse_sitemap_bytes(gz, "https://example.com/sitemap.xml.gz")
    assert kind == SitemapKind.URLSET
    assert len(entries) == 4
