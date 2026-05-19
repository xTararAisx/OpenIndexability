"""robots.txt fetching and rule matching.

We implement a focused subset of the robots exclusion protocol sufficient for
indexability auditing: User-agent grouping, Allow/Disallow with ``*`` and ``$``
wildcards, longest-match-wins precedence, and Sitemap declarations. This is built
on the stdlib-free side so it is easy to unit test from a string.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from urllib.parse import unquote, urlsplit

from openindexability.utils.urls import base_origin


@dataclass
class _Rule:
    allow: bool
    pattern: str


@dataclass
class RobotsRules:
    """Parsed robots.txt for a single origin."""

    present: bool = False
    sitemaps: list[str] = field(default_factory=list)
    # Map of user-agent (lowercased) -> ordered rules.
    groups: dict[str, list[_Rule]] = field(default_factory=dict)

    def _rules_for(self, user_agent: str) -> list[_Rule]:
        ua = user_agent.lower()
        # Prefer an exact/substring agent match, else fall back to "*".
        for agent, rules in self.groups.items():
            if agent != "*" and agent in ua:
                return rules
        return self.groups.get("*", [])

    def is_allowed(self, url: str, user_agent: str = "*") -> bool:
        """Return True if ``url``'s path is allowed for ``user_agent``."""
        if not self.present:
            return True
        rules = self._rules_for(user_agent)
        if not rules:
            return True

        parts = urlsplit(url)
        path = parts.path or "/"
        # robots.txt patterns match against the path *and* query string.
        if parts.query:
            path = f"{path}?{parts.query}"
        path = unquote(path)

        best: _Rule | None = None
        best_len = -1
        for rule in rules:
            if _match(rule.pattern, path):
                # Longest matching pattern wins; Allow beats Disallow on ties.
                effective_len = len(rule.pattern)
                if effective_len > best_len or (
                    effective_len == best_len and rule.allow and best is not None and not best.allow
                ):
                    best = rule
                    best_len = effective_len
        if best is None:
            return True
        return best.allow


def _match(pattern: str, path: str) -> bool:
    """Match a robots path pattern (supporting ``*`` and ``$``) against a path."""
    if pattern == "":
        return False  # empty Disallow means "allow everything" -> no match

    anchored_end = pattern.endswith("$")
    if anchored_end:
        pattern = pattern[:-1]

    segments = pattern.split("*")

    pos = 0
    first = True
    for seg in segments:
        if seg == "":
            first = False
            continue
        if first:
            if not path.startswith(seg):
                return False
            pos = len(seg)
            first = False
        else:
            idx = path.find(seg, pos)
            if idx == -1:
                return False
            pos = idx + len(seg)

    if anchored_end:
        # The last literal segment must reach the end of the path.
        if segments and segments[-1] != "":
            return path.endswith(segments[-1])
        return pos == len(path)
    return True


def parse_robots(text: str) -> RobotsRules:
    """Parse robots.txt content into :class:`RobotsRules`."""
    rules = RobotsRules(present=True)
    current_agents: list[str] = []
    # Tracks whether the previous non-empty directive was a user-agent line, so
    # that consecutive User-agent lines share the same following rule block.
    last_was_agent = False

    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        field_name, _, value = line.partition(":")
        field_name = field_name.strip().lower()
        value = value.strip()

        if field_name == "user-agent":
            if not last_was_agent:
                current_agents = []
            current_agents.append(value.lower())
            rules.groups.setdefault(value.lower(), [])
            last_was_agent = True
            continue

        last_was_agent = False
        if field_name == "sitemap":
            if value:
                rules.sitemaps.append(value)
        elif field_name in ("allow", "disallow") and current_agents:
            rule = _Rule(allow=(field_name == "allow"), pattern=value)
            for agent in current_agents:
                rules.groups.setdefault(agent, []).append(rule)

    return rules


async def fetch_robots(fetcher, origin_url: str) -> RobotsRules:
    """Fetch and parse robots.txt for the origin of ``origin_url``."""
    robots_url = base_origin(origin_url).rstrip("/") + "/robots.txt"
    resp = await fetcher.fetch(robots_url)
    if resp.error or resp.status_code != 200 or not resp.content:
        return RobotsRules(present=False)
    try:
        text = resp.content.decode("utf-8", errors="replace")
    except Exception:  # pragma: no cover - decode is very defensive
        return RobotsRules(present=False)
    return parse_robots(text)
