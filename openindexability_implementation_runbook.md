# OpenIndexability — Implementation Blueprint & Runbook

## 1. Project Summary

**OpenIndexability** is an open-source SEO audit tool focused on sitemap quality, indexability, crawlability, canonical consistency, and AI-search readiness.

It is not intended to be a full Screaming Frog replacement. The goal is to build a focused tool that answers one important question:

> Can search engines and AI crawlers discover, understand, and trust the important pages on this website?

The first version should be a command-line tool that audits a sitemap or website, produces structured issue reports, and generates a clean HTML report that small businesses, freelancers, developers, charities, and agencies can use.

---

## 2. Core Principles

1. **Deterministic first, AI second**
   - The crawler and audit checks must work without AI.
   - AI should explain issues, group problems, and suggest fixes.
   - Never rely on AI to decide whether a page is indexable.

2. **Small scope, high reliability**
   - Do not try to build a full SEO suite at the beginning.
   - Focus on sitemap and indexability problems first.

3. **Useful for non-experts**
   - Reports should explain what is wrong, why it matters, and how to fix it.

4. **Useful for experts**
   - Provide CSV, JSON, and raw crawl data for deeper analysis.

5. **Open-source friendly**
   - Clear contribution guide.
   - Good first issues.
   - Simple architecture.
   - Tests for every audit check.

---

## 3. MVP Goal

The MVP should allow a user to run:

```bash
openindexability audit https://example.com/sitemap.xml
```

And generate:

```text
/openindexability-output/
  report.html
  issues.csv
  pages.csv
  crawl.json
  ai-summary.md       # optional if AI is enabled
```

The MVP should detect:

- Sitemap URLs returning non-200 status codes
- Sitemap URLs blocked by `robots.txt`
- Sitemap URLs with `noindex`
- Sitemap URLs canonicalized to another URL
- Redirecting URLs inside the sitemap
- Duplicate page titles
- Duplicate meta descriptions
- Missing title tags
- Missing meta descriptions
- Missing canonical tags
- Missing or invalid XML sitemap
- Orphan-like URLs found in sitemap but not linked from homepage crawl, if shallow crawling is enabled
- Missing `llms.txt`
- Basic schema presence or absence
- Basic Open Graph/Twitter Card presence or absence

---

## 4. Suggested Tech Stack

### Core

- **Python 3.11+**
- **Typer** for CLI
- **httpx** for async HTTP requests
- **selectolax** or **BeautifulSoup4** for HTML parsing
- **lxml** for XML sitemap parsing
- **pydantic** for typed data models
- **rich** for terminal output
- **jinja2** for HTML report rendering
- **pytest** for tests
- **ruff** for linting
- **mypy** optional for static typing

### Optional AI Layer

Use provider adapters so the project can support several options later:

- OpenAI
- Anthropic
- Gemini
- Ollama/local models

AI should be optional and disabled by default.

---

## 5. Repository Structure

```text
openindexability/
  README.md
  LICENSE
  pyproject.toml
  .gitignore
  .env.example

  openindexability/
    __init__.py
    cli.py

    config/
      __init__.py
      settings.py

    crawl/
      __init__.py
      fetcher.py
      robots.py
      sitemap.py
      html_parser.py
      queue.py

    audits/
      __init__.py
      base.py
      sitemap_checks.py
      robots_checks.py
      indexability_checks.py
      canonical_checks.py
      metadata_checks.py
      schema_checks.py
      ai_readiness_checks.py
      link_checks.py

    models/
      __init__.py
      page.py
      issue.py
      report.py
      sitemap.py

    reports/
      __init__.py
      csv_report.py
      json_report.py
      html_report.py
      templates/
        report.html.j2
        styles.css

    ai/
      __init__.py
      base.py
      openai_provider.py
      anthropic_provider.py
      ollama_provider.py
      prompts.py

    utils/
      __init__.py
      urls.py
      hashing.py
      logging.py
      rate_limit.py

  tests/
    fixtures/
      html/
      sitemaps/
      robots/
    test_sitemap_parser.py
    test_robots_parser.py
    test_indexability_checks.py
    test_canonical_checks.py
    test_metadata_checks.py
    test_reports.py

  docs/
    IMPLEMENTATION_RUNBOOK.md
    CONTRIBUTING.md
    ROADMAP.md
    ARCHITECTURE.md
    ISSUE_TEMPLATES.md

  examples/
    simple-site/
    broken-sitemap/
    wordpress-site/
```

---

## 6. Main CLI Commands

### Audit a sitemap

```bash
openindexability audit https://example.com/sitemap.xml
```

### Audit a domain and auto-discover sitemap

```bash
openindexability audit https://example.com
```

The tool should try:

```text
https://example.com/robots.txt
https://example.com/sitemap.xml
https://example.com/sitemap_index.xml
```

### Limit number of URLs

```bash
openindexability audit https://example.com --limit 500
```

### Output to custom directory

```bash
openindexability audit https://example.com --output ./reports/example
```

### Enable AI summary

```bash
openindexability audit https://example.com --ai
```

### Compare two crawl files

```bash
openindexability compare old-crawl.json new-crawl.json
```

### Generate fixed sitemap suggestion

```bash
openindexability fix-sitemap crawl.json --output fixed-sitemap.xml
```

---

## 7. MVP Development Milestones

## Milestone 0 — Project Setup

### Goal

Create the foundation of the project.

### Tasks

- Create GitHub repository.
- Add MIT or Apache-2.0 license.
- Add `pyproject.toml`.
- Add Typer CLI skeleton.
- Add Ruff and Pytest.
- Add basic README.
- Add `.env.example`.
- Add GitHub Actions for tests.

### Acceptance Criteria

- `openindexability --help` works.
- `pytest` runs successfully.
- CI runs on pull requests.
- README explains the project in one minute.

---

## Milestone 1 — Sitemap Parser

### Goal

Parse XML sitemaps and sitemap indexes.

### Supported Inputs

- Single XML sitemap
- Sitemap index
- Gzipped sitemap
- Domain URL where sitemap is discovered from `robots.txt`

### Tasks

- Fetch sitemap URL.
- Detect sitemap type.
- Parse `<loc>`, `<lastmod>`, `<changefreq>`, `<priority>`.
- Support nested sitemap indexes.
- Normalize URLs.
- Deduplicate URLs.
- Add tests with fixtures.

### Acceptance Criteria

- Tool can extract URLs from a standard sitemap.
- Tool can extract URLs from a sitemap index.
- Tool handles invalid XML gracefully.
- Tool reports sitemap-level errors clearly.

---

## Milestone 2 — HTTP Fetcher

### Goal

Fetch all sitemap URLs safely and consistently.

### Tasks

- Build async fetcher using `httpx`.
- Add configurable timeout.
- Add retry logic.
- Add user-agent.
- Follow redirects but store redirect chain.
- Store final URL, status code, content type, response time, and HTML body.
- Respect concurrency limits.

### Suggested Defaults

```text
timeout: 15 seconds
retries: 2
concurrency: 10
user-agent: OpenIndexabilityBot/0.1
```

### Acceptance Criteria

- Fetches a list of URLs.
- Handles redirects.
- Handles timeouts.
- Handles 404/500 responses.
- Does not crash on connection errors.

---

## Milestone 3 — Robots.txt Checker

### Goal

Detect whether sitemap URLs are blocked by `robots.txt`.

### Tasks

- Fetch `robots.txt`.
- Parse allow/disallow rules.
- Check each URL against rules.
- Detect sitemap declarations inside `robots.txt`.
- Store whether each URL is allowed or blocked.

### Acceptance Criteria

- Reports URLs blocked by robots.
- Reports missing `robots.txt` as informational, not fatal.
- Reports sitemap declarations found in robots.

---

## Milestone 4 — HTML Parser

### Goal

Extract SEO-relevant information from each fetched HTML page.

### Fields to Extract

```text
title
meta_description
canonical
robots_meta
x_robots_tag
h1_count
h1_text
schema_json_ld_count
schema_types
open_graph_tags
twitter_card_tags
internal_links
external_links
word_count
```

### Acceptance Criteria

- Extracts title.
- Extracts meta description.
- Extracts canonical URL.
- Extracts robots meta.
- Extracts JSON-LD schema types.
- Extracts internal links.

---

## Milestone 5 — Audit Engine

### Goal

Convert page data into actionable issues.

### Issue Model

Each issue should include:

```text
id
severity
category
url
title
description
why_it_matters
recommended_fix
evidence
```

### Severity Levels

```text
critical
high
medium
low
info
```

### Initial Checks

#### Sitemap Checks

- Sitemap URL returns non-200
- Sitemap URL redirects
- Sitemap URL canonicalizes elsewhere
- Sitemap URL blocked by robots
- Sitemap URL has noindex
- Sitemap contains duplicate URLs
- Sitemap contains non-canonical URLs

#### Metadata Checks

- Missing title
- Duplicate title
- Title too short
- Title too long
- Missing meta description
- Duplicate meta description
- Meta description too short
- Meta description too long

#### Canonical Checks

- Missing canonical
- Canonical points to different domain
- Canonical points to redirected URL
- Canonical points to 404 URL
- Canonical chain conflict

#### AI Readiness Checks

- Missing `llms.txt`
- Missing structured data
- Missing organization/person schema where relevant
- Weak homepage entity signals
- Important pages have thin content

### Acceptance Criteria

- Every check has a unit test.
- Every issue includes recommended fix text.
- Reports are sorted by severity.

---

## 8. Recommended Issue IDs

Use stable issue IDs so reports can be compared across versions.

```text
SITEMAP_NON_200
SITEMAP_REDIRECT_URL
SITEMAP_BLOCKED_BY_ROBOTS
SITEMAP_NOINDEX_URL
SITEMAP_CANONICAL_MISMATCH
SITEMAP_DUPLICATE_URL

ROBOTS_MISSING
ROBOTS_BLOCKED_PAGE
ROBOTS_SITEMAP_NOT_DECLARED

INDEXABILITY_NOINDEX
INDEXABILITY_X_ROBOTS_NOINDEX
INDEXABILITY_BLOCKED_BY_ROBOTS
INDEXABILITY_NON_HTML
INDEXABILITY_SOFT_404_SUSPECTED

CANONICAL_MISSING
CANONICAL_DIFFERENT_URL
CANONICAL_DIFFERENT_DOMAIN
CANONICAL_REDIRECT_TARGET
CANONICAL_NON_200_TARGET

META_TITLE_MISSING
META_TITLE_DUPLICATE
META_TITLE_TOO_SHORT
META_TITLE_TOO_LONG
META_DESCRIPTION_MISSING
META_DESCRIPTION_DUPLICATE
META_DESCRIPTION_TOO_SHORT
META_DESCRIPTION_TOO_LONG

SCHEMA_MISSING
SCHEMA_INVALID_JSONLD
SCHEMA_ORGANIZATION_MISSING
SCHEMA_LOCALBUSINESS_MISSING

AI_LLMSTXT_MISSING
AI_LLMSTXT_INVALID
AI_WEAK_ENTITY_SIGNALS
AI_THIN_IMPORTANT_PAGE
```

---

## 9. Data Models

### Page Model

```python
class Page:
    source_url: str
    final_url: str | None
    status_code: int | None
    content_type: str | None
    redirect_chain: list[str]
    response_time_ms: int | None
    is_blocked_by_robots: bool
    title: str | None
    meta_description: str | None
    canonical: str | None
    robots_meta: str | None
    x_robots_tag: str | None
    h1_count: int
    h1_text: list[str]
    schema_types: list[str]
    internal_links: list[str]
    external_links: list[str]
    word_count: int
    fetch_error: str | None
```

### Issue Model

```python
class Issue:
    id: str
    severity: str
    category: str
    url: str | None
    title: str
    description: str
    why_it_matters: str
    recommended_fix: str
    evidence: dict
```

### Report Model

```python
class Report:
    site: str
    started_at: str
    finished_at: str
    total_urls: int
    total_issues: int
    issues_by_severity: dict[str, int]
    pages: list[Page]
    issues: list[Issue]
```

---

## 10. Output Reports

## HTML Report

The HTML report should include:

1. Executive summary
2. Score by category
3. Top critical issues
4. Sitemap health
5. Indexability health
6. Canonical health
7. Metadata health
8. Schema and AI readiness
9. Full issue table
10. Export links

### Example Summary

```text
OpenIndexability found 127 issues across 420 URLs.

Critical:
- 13 sitemap URLs are noindexed
- 9 sitemap URLs are blocked by robots.txt
- 4 sitemap URLs return 404

High:
- 31 sitemap URLs canonicalize to different URLs
- 18 sitemap URLs redirect

Recommended first actions:
1. Remove blocked and noindexed URLs from the sitemap.
2. Replace redirected sitemap URLs with final canonical URLs.
3. Fix or remove 404 URLs.
```

## CSV Reports

### `issues.csv`

```text
severity,category,issue_id,url,title,description,recommended_fix
```

### `pages.csv`

```text
source_url,final_url,status_code,indexable,canonical,title,meta_description,h1_count,schema_types
```

## JSON Report

`crawl.json` should contain all raw data and issues. This is required for comparing crawls later.

---

## 11. AI Layer Design

AI should be optional.

The AI layer should receive structured issue data, not raw full-page content by default.

### Good AI Uses

- Summarize technical findings for non-technical users.
- Group similar issues.
- Suggest WordPress-specific fixes.
- Generate a client-friendly explanation.
- Prioritize actions by likely impact.
- Produce a developer handoff checklist.

### Bad AI Uses

- Deciding whether a page is indexable.
- Guessing canonical correctness without crawl evidence.
- Inventing schema that does not match the business.
- Making ranking promises.

### Example AI Prompt

```text
You are an SEO technical auditor. Summarize the following structured crawl issues.
Do not invent issues. Use only the evidence provided.

Return:
1. Executive summary
2. Top 5 priorities
3. Developer checklist
4. Non-technical explanation
5. Risks if ignored

Issues:
{issues_json}
```

### AI Provider Interface

```python
class AIProvider:
    def summarize_report(self, report: Report) -> str:
        raise NotImplementedError
```

---

## 12. Priority Scoring

Use severity first, then affected URL count.

### Suggested Scoring

```text
critical = 100
high = 50
medium = 20
low = 5
info = 1
```

### Priority Score Formula

```text
priority_score = severity_weight * affected_url_count
```

### Example

```text
13 noindexed sitemap URLs:
100 * 13 = 1300

50 duplicate meta descriptions:
20 * 50 = 1000
```

This helps the report show the most important problems first.

---

## 13. GitHub Workflow

## Branches

```text
main
develop
feature/*
fix/*
docs/*
```

## Pull Request Rules

Every pull request should include:

- Summary of change
- Why it is needed
- Screenshots if report UI changed
- Tests added or updated
- Checklist confirming no secrets were committed

## Required Checks

- Ruff lint
- Pytest
- Basic CLI smoke test

## Example GitHub Action

```yaml
name: Tests

on:
  pull_request:
  push:
    branches:
      - main
      - develop

jobs:
  test:
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"

      - name: Install
        run: |
          pip install -e ".[dev]"

      - name: Lint
        run: ruff check .

      - name: Test
        run: pytest

      - name: CLI smoke test
        run: openindexability --help
```

---

## 14. Development Runbook

## Local Setup

```bash
git clone https://github.com/YOUR-USERNAME/openindexability.git
cd openindexability

python -m venv .venv
source .venv/bin/activate   # macOS/Linux
# .venv\Scripts\activate    # Windows

pip install -e ".[dev]"
```

## Run Tests

```bash
pytest
```

## Run Linting

```bash
ruff check .
```

## Run CLI Locally

```bash
openindexability --help
```

## Run Audit Locally

```bash
openindexability audit https://example.com/sitemap.xml --limit 50
```

## Generate Test Report

```bash
openindexability audit ./tests/fixtures/sitemaps/basic.xml --output ./tmp/report
```

## Debug Fetching

```bash
openindexability audit https://example.com --debug
```

## Before Opening a PR

```bash
ruff check .
pytest
openindexability --help
```

---

## 15. Release Runbook

## Versioning

Use semantic versioning:

```text
0.1.0 = first MVP release
0.2.0 = new feature release
0.2.1 = bug fix release
1.0.0 = stable public release
```

## Release Steps

1. Confirm all tests pass.
2. Update `CHANGELOG.md`.
3. Update version in `pyproject.toml`.
4. Create Git tag.

```bash
git tag v0.1.0
git push origin v0.1.0
```

5. Create GitHub release.
6. Publish package to PyPI when ready.

## First Public Release Criteria

The first public release should include:

- CLI audit command
- Sitemap parser
- HTTP fetcher
- Robots checker
- Metadata checks
- Canonical checks
- CSV report
- JSON report
- Basic HTML report
- Minimum 30 tests
- README with screenshots
- Contribution guide

---

## 16. Security and Responsible Crawling Runbook

## Crawler Safety Rules

- Respect `robots.txt` by default.
- Use a clear user-agent.
- Limit concurrency.
- Add timeouts.
- Add retry limits.
- Do not crawl infinite URL patterns.
- Do not submit forms.
- Do not execute JavaScript in MVP.
- Do not collect personal data intentionally.
- Do not store cookies unless explicitly needed later.

## Default User-Agent

```text
OpenIndexabilityBot/0.1 (+https://github.com/YOUR-USERNAME/openindexability)
```

## Recommended Limits

```text
max_urls_default: 1000
concurrency_default: 10
timeout_default: 15 seconds
max_redirects: 10
```

## Sensitive Data Handling

Reports may include URLs and page titles. Do not send full crawl data to AI providers unless the user explicitly enables AI.

AI summaries should use only:

```text
issue_id
severity
category
url
description
evidence
recommended_fix
```

---

## 17. Contributor Runbook

## Good First Issues

Create issues such as:

```text
Add test fixture for sitemap index
Add metadata check for missing title
Add CSV export for pages
Improve README installation instructions
Add duplicate title detection
Add duplicate meta description detection
Add robots.txt parser tests
Add HTML report styling
```

## Contribution Labels

```text
good first issue
help wanted
bug
documentation
audit-check
reporting
crawler
ai-optional
```

## Contribution Rules

- Keep pull requests small.
- Add tests for new checks.
- Do not add AI dependency to core crawler.
- Do not add paid-only features.
- Do not introduce telemetry.
- Do not make ranking guarantees.

---

## 18. Documentation Plan

## README Should Include

1. What the project does
2. Who it helps
3. Quick start
4. Example output
5. Screenshots
6. Supported checks
7. Roadmap
8. Contributing
9. License

## Docs Folder

```text
docs/
  ARCHITECTURE.md
  IMPLEMENTATION_RUNBOOK.md
  AUDIT_CHECKS.md
  AI_LAYER.md
  CONTRIBUTING.md
  ROADMAP.md
  SECURITY.md
```

## Screenshot Ideas

- Terminal audit progress
- HTML report summary
- Issue table
- Sitemap health section
- AI summary section

---

## 19. Suggested README Opening

```markdown
# OpenIndexability

OpenIndexability is an open-source SEO audit tool for checking whether the important pages on a website are discoverable, crawlable, indexable, canonical, and ready for modern search and AI crawlers.

It focuses on sitemap quality, robots.txt conflicts, noindex problems, canonical mismatches, redirects, metadata issues, structured data, and AI-search readiness.

## Why this exists

Many small businesses, charities, freelancers, and developers cannot afford expensive SEO crawlers. OpenIndexability gives them a focused, practical audit they can run from the command line or in CI before publishing a website.
```

---

## 20. Product Roadmap

## Version 0.1 — MVP

- CLI audit command
- Sitemap parser
- Fetcher
- Basic HTML parser
- Robots checker
- Indexability checks
- Canonical checks
- Metadata checks
- CSV report
- JSON report
- Basic HTML report

## Version 0.2 — Better Reports

- Improved HTML dashboard
- Issue grouping
- Severity scoring
- Export filtered CSVs
- Fix-sitemap command
- Compare crawl command

## Version 0.3 — AI Summaries

- Optional AI provider interface
- OpenAI provider
- Ollama provider
- AI summary report
- Developer checklist generation
- Client-friendly summary generation

## Version 0.4 — WordPress Support

- Detect WordPress
- Detect Yoast/RankMath sitemap patterns
- WordPress-specific recommendations
- Plugin compatibility documentation

## Version 0.5 — GitHub Action

- Run audit in CI
- Fail build on critical issues
- Upload report artifact
- Add action marketplace docs

## Version 1.0 — Stable Public Release

- Stable CLI
- Stable JSON schema
- Full documentation
- Good test coverage
- Public examples
- Contribution workflow

---

## 21. GitHub Action Future Design

Example future usage:

```yaml
name: SEO Indexability Audit

on:
  pull_request:

jobs:
  audit:
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v4

      - name: Run OpenIndexability
        uses: YOUR-USERNAME/openindexability-action@v1
        with:
          target: "https://staging.example.com"
          fail-on-critical: true
          max-urls: 500
```

---

## 22. Config File Design

Allow users to create:

```yaml
target: "https://example.com"
max_urls: 1000
concurrency: 10
timeout: 15
respect_robots: true
ai_enabled: false

checks:
  sitemap: true
  robots: true
  indexability: true
  canonical: true
  metadata: true
  schema: true
  ai_readiness: true

thresholds:
  title_min_length: 20
  title_max_length: 65
  meta_description_min_length: 50
  meta_description_max_length: 160
```

Command:

```bash
openindexability audit --config openindexability.yml
```

---

## 23. HTML Report Sections

## Section 1 — Executive Summary

Show:

```text
Total URLs crawled
Total issues
Critical issues
High issues
Indexable pages
Blocked pages
Noindexed pages
Redirecting sitemap URLs
Non-200 sitemap URLs
```

## Section 2 — Top Priorities

Show the top 5 issue groups by priority score.

## Section 3 — Sitemap Health

Show:

```text
Submitted URLs
Valid URLs
Redirecting URLs
Broken URLs
Blocked URLs
Noindexed URLs
Canonical mismatch URLs
```

## Section 4 — Indexability

Show:

```text
Indexable
Noindex
Blocked by robots
Non-HTML
Error
Redirect
```

## Section 5 — Canonicals

Show:

```text
Missing canonicals
Self-referencing canonicals
Canonicalized elsewhere
Canonical target errors
Cross-domain canonicals
```

## Section 6 — Metadata

Show duplicate/missing/too-short/too-long titles and descriptions.

## Section 7 — Schema and AI Readiness

Show:

```text
Pages with schema
Pages without schema
Schema types found
llms.txt status
Weak entity signal warnings
```

## Section 8 — Full Issues Table

Columns:

```text
Severity
Category
Issue ID
URL
Problem
Recommended Fix
Evidence
```

---

## 24. Testing Strategy

## Unit Tests

Test individual components:

- URL normalization
- Sitemap parsing
- Robots matching
- HTML extraction
- Individual audit checks
- CSV generation
- JSON generation

## Integration Tests

Use local fixture websites.

Example:

```text
tests/fixtures/sites/basic-good/
tests/fixtures/sites/broken-sitemap/
tests/fixtures/sites/canonical-conflicts/
tests/fixtures/sites/noindex-pages/
```

## Snapshot Tests

Use snapshot tests for HTML report output to avoid accidental template breakage.

## Real Website Tests

Avoid running real website tests in CI. Use them manually only.

---

## 25. Example Audit Logic

## Sitemap URL Redirect Check

```text
IF page.source_url != page.final_url
AND page.status_code is 200
THEN create issue SITEMAP_REDIRECT_URL
```

## Noindex in Sitemap Check

```text
IF page.source_url is in sitemap
AND robots_meta contains noindex OR x_robots_tag contains noindex
THEN create issue SITEMAP_NOINDEX_URL
```

## Canonical Mismatch Check

```text
IF page.canonical exists
AND normalized(page.canonical) != normalized(page.final_url)
THEN create issue SITEMAP_CANONICAL_MISMATCH
```

## Duplicate Title Check

```text
Group pages by normalized title.
If more than one indexable page has the same title:
  create META_TITLE_DUPLICATE issue for each affected page.
```

---

## 26. First Week Implementation Plan

## Day 1

- Create repo.
- Add project structure.
- Add CLI skeleton.
- Add README draft.
- Add Pytest and Ruff.
- Add first GitHub Action.

## Day 2

- Build sitemap fetcher.
- Build sitemap parser.
- Add tests for simple sitemap.
- Add tests for sitemap index.

## Day 3

- Build HTTP fetcher.
- Store status code, final URL, redirects, content type.
- Add concurrency.
- Add timeout/retry logic.

## Day 4

- Build HTML parser.
- Extract title, meta description, canonical, robots meta, h1, schema.
- Add parser tests.

## Day 5

- Build first audit checks:
  - non-200
  - redirecting sitemap URL
  - noindex
  - canonical mismatch
  - missing title
  - missing meta description

## Day 6

- Build CSV and JSON reports.
- Create first HTML report template.

## Day 7

- Run against 3 real websites manually.
- Fix obvious bugs.
- Create GitHub issues for next work.
- Write contribution guide.

---

## 27. First 10 GitHub Issues to Create

1. Create Typer CLI skeleton
2. Add sitemap parser for standard XML sitemaps
3. Add sitemap index parser
4. Add async HTTP fetcher
5. Add robots.txt checker
6. Add HTML metadata parser
7. Add canonical mismatch audit
8. Add noindex-in-sitemap audit
9. Add CSV report export
10. Add basic HTML report template

---

## 28. First Public Demo Script

Use this flow for the first demo video or README GIF:

```bash
openindexability audit https://example.com/sitemap.xml --limit 100
```

Show terminal output:

```text
Fetching sitemap...
Found 100 URLs.
Checking robots.txt...
Crawling pages...
Running audits...
Generating reports...

Done.

Critical issues: 2
High issues: 11
Medium issues: 34

Report saved to:
./openindexability-output/report.html
```

Then open the HTML report and show:

- Executive summary
- Top issues
- Full issue table
- Exported CSV

---

## 29. Open-Source Positioning

Use wording like:

```text
OpenIndexability helps developers, agencies, and small businesses catch technical SEO problems before they damage search visibility.
```

Avoid wording like:

```text
This guarantees better rankings.
This replaces all SEO tools.
This is better than Screaming Frog.
```

Better comparison:

```text
OpenIndexability is not a full SEO suite. It is a focused, open-source audit tool for sitemap, crawlability, indexability, canonical, and AI-search readiness checks.
```

---

## 30. Future Feature Ideas

- Web UI
- WordPress plugin
- Docker image
- GitHub Action
- Screaming Frog CSV importer
- Google Search Console importer
- Looker Studio export
- Sitemap auto-fixer
- Redirect map validator
- Migration QA mode
- Local SEO schema checker
- Internal link graph visualizer
- JavaScript rendering mode using Playwright
- Crawl budget waste detector
- Multi-language hreflang checker
- Accessibility + SEO overlap checks

---

## 31. Definition of Done

A feature is done when:

- It has tests.
- It has documentation.
- It does not require AI unless explicitly part of the AI layer.
- It fails gracefully.
- It uses stable issue IDs.
- It appears in at least one report format.
- It does not break existing CLI commands.

---

## 32. Immediate Next Step

Start with this command:

```bash
mkdir openindexability
cd openindexability
git init
```

Then create:

```text
README.md
pyproject.toml
openindexability/cli.py
tests/test_cli.py
```

Your first working goal is simple:

```bash
openindexability --help
```

Your second working goal:

```bash
openindexability audit https://example.com/sitemap.xml --limit 10
```

At that point, you have the foundation for a real open-source project.

---

## 33. Suggested License

Use either:

- **MIT** — simplest and very permissive.
- **Apache-2.0** — also permissive, includes explicit patent protection.

Recommendation: **MIT** for fastest adoption unless you have a specific reason to use Apache-2.0.

---

## 34. Suggested Tagline

```text
Open-source technical SEO audits for sitemaps, indexability, canonicals, and AI-search readiness.
```

---

## 35. Suggested Short Description

```text
OpenIndexability is an open-source CLI tool that audits whether website pages are crawlable, indexable, canonical, and ready for modern search engines and AI crawlers.
```

---

## 36. Practical MVP Boundary

Do not build these in the first version:

- Full JavaScript rendering
- Full backlink analysis
- Rank tracking
- Keyword research
- Content generation
- Full web dashboard
- Paid SaaS layer
- Browser extension
- WordPress plugin

Build the small version first. Make it reliable. Then expand.

---

## 37. Final Build Order

Recommended implementation order:

```text
1. CLI skeleton
2. Sitemap parser
3. HTTP fetcher
4. Robots checker
5. HTML parser
6. Data models
7. Audit checks
8. CSV report
9. JSON report
10. HTML report
11. Compare mode
12. AI summary
13. GitHub Action
14. WordPress support
```

This order prevents the project from becoming too abstract too early.
