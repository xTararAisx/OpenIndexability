from openindexability.audits import indexability_checks as ic
from openindexability.audits import sitemap_checks as sc
from openindexability.audits.base import AuditContext
from tests.conftest import make_page


def _ctx(settings, pages, **kw):
    return AuditContext(settings=settings, pages=pages, **kw)


def test_meta_noindex_flagged(settings):
    page = make_page(robots_meta="noindex, follow")
    issues = ic.check_meta_noindex(_ctx(settings, [page]))
    assert [i.id for i in issues] == ["INDEXABILITY_NOINDEX"]


def test_x_robots_noindex_flagged(settings):
    page = make_page(x_robots_tag="noindex")
    issues = ic.check_x_robots_noindex(_ctx(settings, [page]))
    assert issues and issues[0].id == "INDEXABILITY_X_ROBOTS_NOINDEX"


def test_non_html_flagged(settings):
    page = make_page(content_type="application/pdf")
    issues = ic.check_non_html(_ctx(settings, [page]))
    assert issues and issues[0].id == "INDEXABILITY_NON_HTML"


def test_sitemap_non_200(settings):
    page = make_page(status_code=404, final_url="https://example.com/page")
    issues = sc.check_non_200(_ctx(settings, [page]))
    assert issues and issues[0].id == "SITEMAP_NON_200"
    assert issues[0].severity.value == "critical"


def test_sitemap_redirect(settings):
    page = make_page(
        source_url="https://example.com/old",
        final_url="https://example.com/new",
        status_code=200,
    )
    issues = sc.check_redirects(_ctx(settings, [page]))
    assert issues and issues[0].id == "SITEMAP_REDIRECT_URL"


def test_sitemap_noindex(settings):
    page = make_page(robots_meta="noindex")
    issues = sc.check_noindex(_ctx(settings, [page]))
    assert issues and issues[0].id == "SITEMAP_NOINDEX_URL"


def test_sitemap_blocked_by_robots(settings):
    page = make_page(is_blocked_by_robots=True)
    issues = sc.check_blocked_by_robots(_ctx(settings, [page]))
    assert issues and issues[0].id == "SITEMAP_BLOCKED_BY_ROBOTS"


def test_sitemap_duplicate_urls(settings):
    ctx = _ctx(
        settings,
        [],
        audited_sitemap_urls=[
            "https://example.com/a",
            "https://example.com/a/",  # normalizes to the same
            "https://example.com/b",
        ],
    )
    issues = sc.check_duplicate_urls(ctx)
    assert len(issues) == 1
    assert issues[0].evidence["occurrences"] == 2
