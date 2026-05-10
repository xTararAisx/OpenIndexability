# OpenIndexability

> Open-source technical SEO audits for sitemaps, indexability, canonicals, and AI-search readiness.

OpenIndexability is an open-source CLI tool that audits whether the important pages on a
website are **discoverable, crawlable, indexable, canonical, and ready for modern search
engines and AI crawlers**.

It focuses on sitemap quality, robots.txt conflicts, noindex problems, canonical mismatches,
redirects, metadata issues, structured data, and AI-search readiness.

## Why this exists

Many small businesses, charities, freelancers, and developers cannot afford expensive SEO
crawlers. OpenIndexability gives them a focused, practical audit they can run from the command
line or in CI before publishing a website.

It is **not** a full Screaming Frog replacement. It answers one important question:

> Can search engines and AI crawlers discover, understand, and trust the important pages on
> this website?

## Core principles

- **Deterministic first, AI second.** The crawler and audit checks work without AI. AI is
  optional and only explains/groups/prioritizes findings — it never decides indexability.
- **Small scope, high reliability.** Sitemap and indexability problems first.
- **Useful for non-experts and experts.** Plain-language fixes plus CSV/JSON raw data.

## Quick start

```bash
# Clone and install (editable, with dev extras)
git clone https://github.com/YOUR-USERNAME/openindexability.git
cd openindexability

python -m venv .venv
# Windows:  .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate

pip install -e ".[dev]"

# Confirm it works
openindexability --help
```

## Usage

```bash
# Audit a sitemap directly
openindexability audit https://example.com/sitemap.xml

# Audit a domain and auto-discover the sitemap (robots.txt, /sitemap.xml, /sitemap_index.xml)
openindexability audit https://example.com

# Limit URLs and choose an output directory
openindexability audit https://example.com --limit 500 --output ./reports/example

# Use a config file
openindexability audit --config openindexability.yml
```

This produces:

```text
openindexability-output/
  report.html     # human-friendly dashboard
  issues.csv      # one row per issue
  pages.csv       # one row per crawled page
  crawl.json      # full raw data (used for compare mode)
```

## Supported checks (v0.1)

| Category      | Examples |
|---------------|----------|
| Sitemap       | non-200 URLs, redirecting URLs, noindex URLs, canonical mismatch, duplicates, blocked by robots |
| Robots        | missing robots.txt (info), blocked pages, sitemap not declared |
| Indexability  | meta noindex, X-Robots-Tag noindex, blocked by robots, non-HTML |
| Canonical     | missing, different URL, cross-domain, redirected target, non-200 target |
| Metadata      | missing/duplicate/too-short/too-long titles and meta descriptions |
| Schema / AI   | missing JSON-LD schema, missing Organization schema, missing `llms.txt`, thin important pages |

See [`docs/AUDIT_CHECKS.md`](docs/AUDIT_CHECKS.md) for the full list and stable issue IDs.

## Roadmap

- **0.1 MVP** — CLI, sitemap parser, fetcher, robots, HTML parser, audit checks, CSV/JSON/HTML reports.
- **0.2** — Better HTML dashboard, issue grouping, `fix-sitemap`, `compare` command.
- **0.3** — Optional AI summaries (OpenAI / Anthropic / Ollama).
- **0.4** — WordPress detection and recommendations.
- **0.5** — GitHub Action.
- **1.0** — Stable public release.

## Contributing

Pull requests welcome — keep them small and add a test for every new check. See
[`docs/CONTRIBUTING.md`](docs/CONTRIBUTING.md).

## License

[MIT](LICENSE)
