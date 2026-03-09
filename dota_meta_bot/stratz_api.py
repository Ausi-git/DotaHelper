from __future__ import annotations

import asyncio
import logging
from typing import Any

import requests

from config import API_DELAY_SECONDS, MATCHES_PER_HERO, REQUEST_TIMEOUT, STRATZ_API_TOKEN, STRATZ_BASE_URL

logger = logging.getLogger(__name__)


class StratzAPI:
    def __init__(self, url: str = STRATZ_BASE_URL, token: str = STRATZ_API_TOKEN) -> None:
        self.url = url
        self.token = token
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

    async def _graphql(self, query: str, variables: dict[str, Any] | None = None) -> dict[str, Any]:
        await self._rate_limit()

        if self.token == "PUT_YOUR_STRATZ_TOKEN_HERE":
            raise RuntimeError("Set STRATZ_API_TOKEN in config.py or environment.")

        headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
            "User-Agent": "dota-meta-bot/1.0",
        }
        payload = {"query": query, "variables": variables or {}}

        def do_request() -> dict[str, Any]:
            response = requests.post(self.url, json=payload, headers=headers, timeout=REQUEST_TIMEOUT)
            response.raise_for_status()
            data = response.json()
            if data.get("errors"):
                raise RuntimeError(f"STRATZ GraphQL errors: {data['errors']}")
            return data.get("data", {})

        try:
            return await asyncio.to_thread(do_request)
        except Exception:
            logger.exception("STRATZ request failed")
            raise

    async def get_constants(self) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
        query = """
        query Constants {
          constants {
            heroes { id shortName displayName }
            items { id shortName displayName image }
          }
        }
        """
        data = await self._graphql(query)
        constants = data.get("constants", {})
        return constants.get("heroes", []), constants.get("items", [])

    async def get_hero_build_matches(self, hero_id: int) -> list[dict[str, Any]]:
        query = """
        query HeroMatches($heroId: Short!, $take: Int!) {
          heroStats {
            heroVsHeroMatchup(heroId: $heroId, take: $take) {
              matchId
              didWin
              playerSlot
              item0Id
              item1Id
              item2Id
              item3Id
              item4Id
              item5Id
            }
          }
        }
        """
        data = await self._graphql(query, {"heroId": hero_id, "take": MATCHES_PER_HERO})
        return data.get("heroStats", {}).get("heroVsHeroMatchup", [])

    async def get_meta_rankings(self) -> list[dict[str, Any]]:
        query = """
        query MetaRankings {
          heroStats {
            stats {
              heroId
              position1PickCount
              position1WinCount
              position2PickCount
              position2WinCount
              position3PickCount
              position3WinCount
              position4PickCount
              position4WinCount
              position5PickCount
              position5WinCount
            }
          }
        }
        """
        data = await self._graphql(query)
        return data.get("heroStats", {}).get("stats", [])
