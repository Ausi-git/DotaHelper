from __future__ import annotations

import asyncio
import logging
from typing import Any

import requests

from config import (
    API_DELAY_SECONDS,
    MATCHES_PER_HERO,
    OPENDOTA_BASE_URL,
    REQUEST_TIMEOUT,
)

logger = logging.getLogger(__name__)


class OpenDotaAPI:
    def __init__(self, base_url: str = OPENDOTA_BASE_URL) -> None:
        self.base_url = base_url.rstrip("/")
        self._lock = asyncio.Lock()
        self._last_request_time = 0.0

    async def _rate_limit(self) -> None:
        async with self._lock:
            loop = asyncio.get_running_loop()
            now = loop.time()
            wait_time = API_DELAY_SECONDS - (now - self._last_request_time)
            if wait_time > 0:
                await asyncio.sleep(wait_time)
            self._last_request_time = loop.time()

    async def _get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        await self._rate_limit()
        url = f"{self.base_url}/{path.lstrip('/')}"

        def request_call() -> Any:
            response = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
            response.raise_for_status()
            return response.json()

        try:
            return await asyncio.to_thread(request_call)
        except requests.RequestException:
            logger.exception("OpenDota request failed for %s", url)
            raise

    async def get_heroes(self) -> list[dict[str, Any]]:
        return await self._get("heroes")

    async def get_hero_stats(self) -> list[dict[str, Any]]:
        return await self._get("heroStats")

    async def get_items_constants(self) -> dict[str, Any]:
        return await self._get("constants/items")

    async def get_hero_matches(self, hero_id: int) -> list[dict[str, Any]]:
        params = {
            "limit": MATCHES_PER_HERO,
            "significant": 0,
        }
        return await self._get(f"heroes/{hero_id}/matches", params=params)
