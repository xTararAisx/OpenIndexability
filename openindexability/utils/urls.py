"""URL normalization and comparison helpers.

Normalization here is intentionally conservative: we only collapse differences
that are semantically meaningless for indexability comparisons (scheme/host case,
default ports, trailing slash, fragment, sorted query). We never strip query
strings or change paths, because those can change which page is served.
"""

from __future__ import annotations

from urllib.parse import urljoin, urlsplit, urlunsplit

DEFAULT_PORTS = {"http": "80", "https": "443"}


def normalize_url(url: str) -> str:
    """Return a canonicalized form of ``url`` for equality comparisons."""
    if not url:
        return url
    url = url.strip()
    parts = urlsplit(url)

    scheme = parts.scheme.lower()
    hostname = (parts.hostname or "").lower()

    # Drop the default port for the scheme.
    netloc = hostname
    if parts.port is not None and DEFAULT_PORTS.get(scheme) != str(parts.port):
        netloc = f"{hostname}:{parts.port}"
    if parts.username:
        cred = parts.username
        if parts.password:
            cred += f":{parts.password}"
        netloc = f"{cred}@{netloc}"

    # Normalize path: collapse empty path to "/", strip a single trailing slash
    # (but keep root "/").
    path = parts.path or "/"
    if len(path) > 1 and path.endswith("/"):
        path = path.rstrip("/") or "/"

    # Sort query params for stable comparison; keep values intact.
    query = parts.query
    if query:
        pairs = [p for p in query.split("&") if p]
        pairs.sort()
        query = "&".join(pairs)

    # Drop the fragment entirely — never sent to the server.
    return urlunsplit((scheme, netloc, path, query, ""))


def same_url(a: str | None, b: str | None) -> bool:
    """True if two URLs are equal after normalization."""
    if a is None or b is None:
        return False
    return normalize_url(a) == normalize_url(b)


def registrable_host(url: str | None) -> str | None:
    """Return the lowercased hostname of a URL, or None."""
    if not url:
        return None
    return (urlsplit(url).hostname or "").lower() or None


def same_host(a: str | None, b: str | None) -> bool:
    """True if both URLs share the same hostname."""
    ha, hb = registrable_host(a), registrable_host(b)
    return ha is not None and ha == hb


def resolve_url(base: str, link: str) -> str:
    """Resolve a possibly-relative ``link`` against ``base``."""
    return urljoin(base, link.strip())


def is_http_url(url: str) -> bool:
    return urlsplit(url).scheme in ("http", "https")


def base_origin(url: str) -> str:
    """Return scheme://host[:port] for a URL."""
    parts = urlsplit(url)
    return urlunsplit((parts.scheme, parts.netloc, "", "", ""))
