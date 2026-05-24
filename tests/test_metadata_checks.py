from openindexability.audits import metadata_checks as mc
from openindexability.audits.base import AuditContext
from tests.conftest import make_page


def _ctx(settings, pages):
    return AuditContext(settings=settings, pages=pages)


def test_missing_title(settings):
    page = make_page(title=None, meta_description="x" * 80)
    issues = mc.check_title(_ctx(settings, [page]))
    assert issues and issues[0].id == "META_TITLE_MISSING"


def test_title_too_short_and_long(settings):
    short = make_page(source_url="https://example.com/s", final_url="https://example.com/s", title="Hi")
    long = make_page(
        source_url="https://example.com/l",
        final_url="https://example.com/l",
        title="T" * 90,
    )
    short_issues = mc.check_title(_ctx(settings, [short]))
    long_issues = mc.check_title(_ctx(settings, [long]))
    assert short_issues[0].id == "META_TITLE_TOO_SHORT"
    assert long_issues[0].id == "META_TITLE_TOO_LONG"


def test_missing_meta_description(settings):
    page = make_page(title="A good descriptive title here", meta_description=None)
    issues = mc.check_meta_description(_ctx(settings, [page]))
    assert issues and issues[0].id == "META_DESCRIPTION_MISSING"


def test_duplicate_titles(settings):
    a = make_page(source_url="https://example.com/a", final_url="https://example.com/a", title="Same Title Across Pages")
    b = make_page(source_url="https://example.com/b", final_url="https://example.com/b", title="Same Title Across Pages")
    issues = mc.check_duplicate_titles(_ctx(settings, [a, b]))
    assert len(issues) == 2
    assert all(i.id == "META_TITLE_DUPLICATE" for i in issues)


def test_noindex_pages_excluded_from_metadata(settings):
    # A noindex page is not indexable, so missing title should not be flagged.
    page = make_page(title=None, robots_meta="noindex")
    assert mc.check_title(_ctx(settings, [page])) == []
