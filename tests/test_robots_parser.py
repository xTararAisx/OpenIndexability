from openindexability.crawl.robots import parse_robots
from tests.conftest import read_fixture


def test_parse_and_match_basic():
    robots = parse_robots(read_fixture("robots", "basic.txt"))
    assert robots.present
    assert "https://example.com/sitemap.xml" in robots.sitemaps

    # Disallowed path
    assert not robots.is_allowed("https://example.com/private/secret", "OpenIndexabilityBot")
    # Allowed override (longer Allow wins)
    assert robots.is_allowed(
        "https://example.com/private/public-file.html", "OpenIndexabilityBot"
    )
    # Unrelated path allowed
    assert robots.is_allowed("https://example.com/about", "OpenIndexabilityBot")


def test_specific_agent_group_blocks_everything():
    robots = parse_robots(read_fixture("robots", "basic.txt"))
    assert not robots.is_allowed("https://example.com/anything", "BadBot/1.0")


def test_missing_robots_allows_all():
    from openindexability.crawl.robots import RobotsRules

    robots = RobotsRules(present=False)
    assert robots.is_allowed("https://example.com/private/x", "anybot")


def test_wildcard_and_anchor_patterns():
    text = "User-agent: *\nDisallow: /*.pdf$\nDisallow: /search?\n"
    robots = parse_robots(text)
    assert not robots.is_allowed("https://e.com/files/report.pdf", "bot")
    assert robots.is_allowed("https://e.com/files/report.pdfx", "bot")
    assert not robots.is_allowed("https://e.com/search?q=1", "bot")
