from openindexability.audits import canonical_checks as cc
from openindexability.audits.base import AuditContext
from tests.conftest import make_page


def _ctx(settings, pages):
    return AuditContext(settings=settings, pages=pages)


def test_missing_canonical(settings):
    page = make_page(canonical=None)
    issues = cc.check_missing_canonical(_ctx(settings, [page]))
    assert issues and issues[0].id == "CANONICAL_MISSING"


def test_self_canonical_ok(settings):
    page = make_page(canonical="https://example.com/page")
    assert cc.check_missing_canonical(_ctx(settings, [page])) == []
    assert cc.check_canonical_different_domain(_ctx(settings, [page])) == []


def test_canonical_different_domain(settings):
    page = make_page(canonical="https://other.com/page")
    issues = cc.check_canonical_different_domain(_ctx(settings, [page]))
    assert issues and issues[0].id == "CANONICAL_DIFFERENT_DOMAIN"


def test_canonical_target_non_200(settings):
    src = make_page(
        source_url="https://example.com/a",
        final_url="https://example.com/a",
        canonical="https://example.com/b",
    )
    target = make_page(
        source_url="https://example.com/b",
        final_url="https://example.com/b",
        status_code=404,
    )
    issues = cc.check_canonical_target_health(_ctx(settings, [src, target]))
    ids = [i.id for i in issues]
    assert "CANONICAL_NON_200_TARGET" in ids


def test_canonical_target_redirects(settings):
    src = make_page(
        source_url="https://example.com/a",
        final_url="https://example.com/a",
        canonical="https://example.com/b",
    )
    target = make_page(
        source_url="https://example.com/b",
        final_url="https://example.com/b-final",
        status_code=200,
    )
    issues = cc.check_canonical_target_health(_ctx(settings, [src, target]))
    assert any(i.id == "CANONICAL_REDIRECT_TARGET" for i in issues)
