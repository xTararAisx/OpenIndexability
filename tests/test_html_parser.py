from openindexability.crawl.html_parser import parse_html
from tests.conftest import read_fixture


def test_parse_good_page():
    html = read_fixture("html", "good.html")
    parsed = parse_html(html, "https://example.com/about")
    assert parsed.title == "About Our Friendly Bakery in Bristol"
    assert parsed.meta_description.startswith("We are a small family bakery")
    assert parsed.canonical == "https://example.com/about"
    assert parsed.robots_meta is None
    assert parsed.h1_count == 1
    assert "Organization" in parsed.schema_types
    assert "og:title" in parsed.open_graph_tags
    assert "twitter:card" in parsed.twitter_card_tags
    # Relative internal link resolved; external link separated.
    assert "https://example.com/contact" in parsed.internal_links
    assert "https://external.example.org/partner" in parsed.external_links
    assert parsed.word_count > 20


def test_parse_noindex_page():
    html = read_fixture("html", "noindex.html")
    parsed = parse_html(html, "https://example.com/hidden")
    assert "noindex" in parsed.robots_meta
    assert parsed.canonical == "https://example.com/other-page"
    assert parsed.h1_count == 2


def test_invalid_jsonld_marked():
    html = '<html><head><script type="application/ld+json">{bad json}</script></head><body></body></html>'
    parsed = parse_html(html, "https://example.com/")
    assert "__INVALID__" in parsed.schema_types
