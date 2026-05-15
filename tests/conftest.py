"""Shared pytest fixtures and helpers."""

from __future__ import annotations

from pathlib import Path

import pytest

from openindexability.config.settings import Settings
from openindexability.models.page import Page

FIXTURES = Path(__file__).parent / "fixtures"


def read_fixture(*parts: str) -> str:
    return (FIXTURES.joinpath(*parts)).read_text(encoding="utf-8")


def read_fixture_bytes(*parts: str) -> bytes:
    return (FIXTURES.joinpath(*parts)).read_bytes()


@pytest.fixture
def settings() -> Settings:
    return Settings(target="https://example.com")


def make_page(**kwargs) -> Page:
    """Build a Page with sensible 200/HTML defaults, overridable per test."""
    defaults = dict(
        source_url="https://example.com/page",
        final_url="https://example.com/page",
        status_code=200,
        content_type="text/html; charset=utf-8",
    )
    defaults.update(kwargs)
    return Page(**defaults)
