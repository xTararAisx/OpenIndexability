"""Async HTTP fetcher built on httpx.

The fetcher follows redirects but records the full redirect chain, applies a
timeout and bounded retries, and limits concurrency with a semaphore. It returns
plain :class:`FetchResponse` objects so the rest of the pipeline never touches
httpx directly.
"""

from __future__ import annotations

import asyncio
import time
from dataclasses import dataclass, field

import httpx

from openindexability.config.settings import Settings


@dataclass
class FetchResponse:
    """Outcome of fetching a single URL."""

    requested_url: str
    final_url: str | None = None
    status_code: int | None = None
    content_type: str | None = None
    content: bytes | None = None
    response_time_ms: int | None = None
    redirect_chain: list[str] = field(default_factory=list)
    headers: dict[str, str] = field(default_factory=dict)
    error: str | None = None


class Fetcher:
    """Concurrency-limited async HTTP client wrapper."""

    def __init__(self, settings: Settings):
        self.settings = settings
        self._semaphore = asyncio.Semaphore(max(1, settings.concurrency))
        limits = httpx.Limits(
            max_connections=settings.concurrency,
            max_keepalive_connections=settings.concurrency,
        )
        self._client = httpx.AsyncClient(
            follow_redirects=True,
            timeout=settings.timeout,
            limits=limits,
            max_redirects=settings.max_redirects,
            headers={"User-Agent": settings.user_agent},
        )

    async def __aenter__(self) -> Fetcher:
        return self

    async def __aexit__(self, *exc: object) -> None:
        await self.aclose()

    async def aclose(self) -> None:
        await self._client.aclose()

    async def fetch(self, url: str) -> FetchResponse:
        """Fetch one URL with retries; never raises for network errors."""
        attempts = self.settings.retries + 1
        last_error: str | None = None

        async with self._semaphore:
            for attempt in range(attempts):
                start = time.perf_counter()
                try:
                    resp = await self._client.get(url)
                    elapsed_ms = int((time.perf_counter() - start) * 1000)
                    chain = [str(r.url) for r in resp.history]
                    return FetchResponse(
                        requested_url=url,
                        final_url=str(resp.url),
                        status_code=resp.status_code,
                        content_type=resp.headers.get("content-type"),
                        content=resp.content,
                        response_time_ms=elapsed_ms,
                        redirect_chain=chain,
                        headers={k.lower(): v for k, v in resp.headers.items()},
                    )
                except httpx.HTTPError as exc:
                    last_error = f"{type(exc).__name__}: {exc}"
                    if attempt < attempts - 1:
                        await asyncio.sleep(0.5 * (attempt + 1))

        return FetchResponse(requested_url=url, error=last_error or "unknown fetch error")

    async def fetch_many(self, urls: list[str]) -> list[FetchResponse]:
        """Fetch many URLs concurrently (order preserved)."""
        tasks = [asyncio.create_task(self.fetch(u)) for u in urls]
        return await asyncio.gather(*tasks)
