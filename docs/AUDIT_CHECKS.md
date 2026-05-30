# Audit Checks

Every check produces issues with a **stable issue ID** so reports can be compared
across versions. Severity levels: `critical`, `high`, `medium`, `low`, `info`.

## Sitemap (`sitemap`)

| ID | Severity | Detects |
|----|----------|---------|
| `SITEMAP_NON_200` | critical/high | Sitemap URL returns a non-200 status |
| `SITEMAP_REDIRECT_URL` | high | Sitemap URL redirects to another URL |
| `SITEMAP_NOINDEX_URL` | critical | Sitemap URL carries a noindex directive |
| `SITEMAP_CANONICAL_MISMATCH` | high | Sitemap URL canonicalizes elsewhere |
| `SITEMAP_BLOCKED_BY_ROBOTS` | critical | Sitemap URL disallowed by robots.txt |
| `SITEMAP_DUPLICATE_URL` | low | URL appears more than once in the sitemap |

## Robots (`robots`)

| ID | Severity | Detects |
|----|----------|---------|
| `ROBOTS_MISSING` | info | No robots.txt at the origin |
| `ROBOTS_SITEMAP_NOT_DECLARED` | low | Audited sitemap not declared in robots.txt |

## Indexability (`indexability`)

| ID | Severity | Detects |
|----|----------|---------|
| `INDEXABILITY_NOINDEX` | high | Meta robots noindex |
| `INDEXABILITY_X_ROBOTS_NOINDEX` | high | X-Robots-Tag noindex header |
| `INDEXABILITY_BLOCKED_BY_ROBOTS` | high | Page blocked by robots.txt |
| `INDEXABILITY_NON_HTML` | low | Sitemap URL is not an HTML document |

## Canonical (`canonical`)

| ID | Severity | Detects |
|----|----------|---------|
| `CANONICAL_MISSING` | medium | No rel=canonical found |
| `CANONICAL_DIFFERENT_DOMAIN` | high | Canonical points to another domain |
| `CANONICAL_NON_200_TARGET` | high | Canonical target returns non-200 |
| `CANONICAL_REDIRECT_TARGET` | medium | Canonical target redirects |

## Metadata (`metadata`)

| ID | Severity | Detects |
|----|----------|---------|
| `META_TITLE_MISSING` | high | Missing/empty `<title>` |
| `META_TITLE_TOO_SHORT` | low | Title below `title_min_length` |
| `META_TITLE_TOO_LONG` | low | Title above `title_max_length` |
| `META_TITLE_DUPLICATE` | medium | Title shared by multiple indexable pages |
| `META_DESCRIPTION_MISSING` | medium | Missing meta description |
| `META_DESCRIPTION_TOO_SHORT` | low | Description below threshold |
| `META_DESCRIPTION_TOO_LONG` | low | Description above threshold |
| `META_DESCRIPTION_DUPLICATE` | medium | Description shared by multiple pages |

> Metadata checks only run on **indexable** pages — a noindexed page is not
> flagged for a missing title, since it is intentionally out of the index.

## Schema (`schema`)

| ID | Severity | Detects |
|----|----------|---------|
| `SCHEMA_MISSING` | low | No valid JSON-LD on an indexable page |
| `SCHEMA_INVALID_JSONLD` | medium | JSON-LD block failed to parse |
| `SCHEMA_ORGANIZATION_MISSING` | low | Homepage lacks Organization/LocalBusiness/Person |

## AI readiness (`ai_readiness`)

| ID | Severity | Detects |
|----|----------|---------|
| `AI_LLMSTXT_MISSING` | info | No `/llms.txt` |
| `AI_LLMSTXT_INVALID` | low | `/llms.txt` present but empty |
| `AI_WEAK_ENTITY_SIGNALS` | low | Homepage has no schema and no Open Graph |
| `AI_THIN_IMPORTANT_PAGE` | low | Indexable page below `thin_content_word_count` |

## Priority scoring

Issues are grouped by ID and ranked by `severity_weight × affected_url_count`:

```
critical = 100   high = 50   medium = 20   low = 5   info = 1
```
