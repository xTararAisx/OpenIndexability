"""AI-search readiness checks (llms.txt, entity signals, thin content)."""

from __future__ import annotations

from openindexability.audits.base import AuditContext, make_issue
from openindexability.models.issue import Issue, Severity

CATEGORY = "ai_readiness"


def check_llms_txt(ctx: AuditContext) -> list[Issue]:
    """Report a missing/invalid llms.txt.

    The engine sets ``ctx.settings`` only; the presence flag is passed via a
    sentinel attribute on the context set during orchestration.
    """
    status = getattr(ctx, "llms_txt_status", "missing")
    if status == "present":
        return []
    if status == "invalid":
        return [
            make_issue(
                id="AI_LLMSTXT_INVALID",
                severity=Severity.LOW,
                category=CATEGORY,
                url=None,
                title="llms.txt is present but appears empty/invalid",
                description="An llms.txt was found but contained no usable content.",
                why_it_matters=(
                    "An empty llms.txt gives AI crawlers no guidance even though one is present."
                ),
                recommended_fix="Populate llms.txt with a short site overview and key links.",
                evidence={},
            )
        ]
    return [
        make_issue(
            id="AI_LLMSTXT_MISSING",
            severity=Severity.INFO,
            category=CATEGORY,
            url=None,
            title="No llms.txt found",
            description="The site does not serve /llms.txt.",
            why_it_matters=(
                "llms.txt is an emerging convention for telling AI crawlers which content "
                "matters most and how to summarize your site."
            ),
            recommended_fix=(
                "Add an /llms.txt file with a concise overview of the site and links to your "
                "most important pages."
            ),
            evidence={},
        )
    ]


def check_thin_important_pages(ctx: AuditContext) -> list[Issue]:
    threshold = ctx.settings.thresholds.thin_content_word_count
    issues: list[Issue] = []
    for page in ctx.pages:
        if not page.is_indexable:
            continue
        if 0 < page.word_count < threshold:
            issues.append(
                make_issue(
                    id="AI_THIN_IMPORTANT_PAGE",
                    severity=Severity.LOW,
                    category=CATEGORY,
                    url=page.source_url,
                    title="Important page has thin content",
                    description=(
                        f"The page has only {page.word_count} words (threshold {threshold})."
                    ),
                    why_it_matters=(
                        "Thin pages give search engines and AI models little to understand or "
                        "cite, reducing the chance of ranking or being referenced."
                    ),
                    recommended_fix=(
                        "Expand the page with substantive, original content that answers user "
                        "intent."
                    ),
                    evidence={"word_count": page.word_count},
                )
            )
    return issues


def check_weak_entity_signals(ctx: AuditContext) -> list[Issue]:
    """Flag a homepage with no schema and no Open Graph as a weak entity signal."""
    issues: list[Issue] = []
    for page in ctx.pages:
        if not page.is_indexable:
            continue
        path_is_home = page.source_url.rstrip("/").count("/") <= 2
        if not path_is_home:
            continue
        real_types = [t for t in page.schema_types if t != "__INVALID__"]
        if not real_types and not page.open_graph_tags:
            issues.append(
                make_issue(
                    id="AI_WEAK_ENTITY_SIGNALS",
                    severity=Severity.LOW,
                    category=CATEGORY,
                    url=page.source_url,
                    title="Homepage has weak entity signals",
                    description=(
                        "The homepage has neither structured data nor Open Graph metadata."
                    ),
                    why_it_matters=(
                        "Without schema or Open Graph, AI crawlers have few structured signals to "
                        "identify and represent your brand entity."
                    ),
                    recommended_fix=(
                        "Add Organization schema and Open Graph tags (og:title, og:description, "
                        "og:image) to the homepage."
                    ),
                    evidence={},
                )
            )
            break  # one homepage warning is enough
    return issues


CHECKS = [check_llms_txt, check_thin_important_pages, check_weak_entity_signals]
