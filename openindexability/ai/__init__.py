"""Optional AI layer. Disabled by default.

The core audit never depends on this package. Providers receive only structured
issue data (never full page bodies) — see runbook section 16.
"""

from openindexability.ai.base import AIProvider

__all__ = ["AIProvider"]
