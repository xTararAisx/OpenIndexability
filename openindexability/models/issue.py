"""The Issue model and severity definitions."""

from __future__ import annotations

from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class Severity(StrEnum):
    """Issue severity levels, ordered most to least serious."""

    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"

    @property
    def weight(self) -> int:
        """Priority weight used for scoring (see runbook section 12)."""
        return {
            Severity.CRITICAL: 100,
            Severity.HIGH: 50,
            Severity.MEDIUM: 20,
            Severity.LOW: 5,
            Severity.INFO: 1,
        }[self]

    @property
    def rank(self) -> int:
        """Sort rank where lower sorts first (critical before info)."""
        order = [
            Severity.CRITICAL,
            Severity.HIGH,
            Severity.MEDIUM,
            Severity.LOW,
            Severity.INFO,
        ]
        return order.index(self)


class Issue(BaseModel):
    """A single actionable finding produced by an audit check."""

    id: str
    severity: Severity
    category: str
    url: str | None = None
    title: str
    description: str
    why_it_matters: str
    recommended_fix: str
    evidence: dict[str, Any] = Field(default_factory=dict)
