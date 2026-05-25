from openindexability.audits import ai_readiness_checks as ai
from openindexability.audits import schema_checks as sch
from openindexability.audits.base import AuditContext
from tests.conftest import make_page


def _ctx(settings, pages, **kw):
    ctx = AuditContext(settings=settings, pages=pages)
    for k, v in kw.items():
        setattr(ctx, k, v)
    return ctx


def test_schema_missing(settings):
    page = make_page(title="T" * 30, schema_types=[])
    issues = sch.check_schema_missing(_ctx(settings, [page]))
    assert issues and issues[0].id == "SCHEMA_MISSING"


def test_invalid_jsonld(settings):
    page = make_page(schema_types=["__INVALID__"])
    issues = sch.check_invalid_jsonld(_ctx(settings, [page]))
    assert issues and issues[0].id == "SCHEMA_INVALID_JSONLD"


def test_organization_missing_on_homepage(settings):
    page = make_page(
        source_url="https://example.com/",
        final_url="https://example.com/",
        schema_types=["WebPage"],
    )
    issues = sch.check_organization_schema(_ctx(settings, [page]))
    assert issues and issues[0].id == "SCHEMA_ORGANIZATION_MISSING"


def test_llms_txt_missing(settings):
    issues = ai.check_llms_txt(_ctx(settings, [], llms_txt_status="missing"))
    assert issues and issues[0].id == "AI_LLMSTXT_MISSING"


def test_llms_txt_present_ok(settings):
    assert ai.check_llms_txt(_ctx(settings, [], llms_txt_status="present")) == []


def test_thin_content(settings):
    page = make_page(title="T" * 30, word_count=20)
    issues = ai.check_thin_important_pages(_ctx(settings, [page]))
    assert issues and issues[0].id == "AI_THIN_IMPORTANT_PAGE"
