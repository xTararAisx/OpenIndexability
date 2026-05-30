# Contributing to OpenIndexability

Thanks for your interest in contributing! OpenIndexability aims to be a small,
reliable, well-tested tool. Keep pull requests focused and add tests for every
new check.

## Local setup

```bash
python -m venv .venv
# Windows:  .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install -e ".[dev]"
```

## Before opening a PR

```bash
ruff check .
pytest
openindexability --help
```

All three must pass. CI runs the same on every pull request.

## Adding a new audit check

1. Add the check function to the relevant module in `openindexability/audits/`.
   A check is a pure function `check(ctx: AuditContext) -> list[Issue]`.
2. Use a **stable, uppercase issue ID** and add it to `docs/AUDIT_CHECKS.md`.
3. Every issue must include `why_it_matters` and `recommended_fix` text.
4. Register the function in that module's `CHECKS` list.
5. Add a unit test in `tests/` using `make_page(...)` from `tests/conftest.py`.

## Contribution rules

- Keep pull requests small.
- Add tests for new checks.
- Do **not** add an AI dependency to the core crawler — AI stays optional.
- Do not add paid-only features.
- Do not introduce telemetry.
- Do not make ranking guarantees.

## Branches

```
main        stable
develop     integration
feature/*   new features
fix/*       bug fixes
docs/*      documentation
```

## Labels

`good first issue`, `help wanted`, `bug`, `documentation`, `audit-check`,
`reporting`, `crawler`, `ai-optional`.
