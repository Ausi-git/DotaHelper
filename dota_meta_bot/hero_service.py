from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass
from typing import Any

from build_analyzer import BuildAnalyzer, BuildStat
from meta_analyzer import HeroMetaEntry, MetaAnalyzer
from stratz_api import StratzAPI

logger = logging.getLogger(__name__)


@dataclass
class HeroData:
    heroes: list[dict[str, Any]]
    heroes_by_id: dict[int, dict[str, Any]]
    items_by_id: dict[int, dict[str, Any]]
    role_meta_stats: list[dict[str, Any]]


class HeroService:
    def __init__(self, api: StratzAPI) -> None:
        self.api = api
        self.build_analyzer = BuildAnalyzer()
        self.meta_analyzer = MetaAnalyzer()
        self.data: HeroData | None = None
        self._matches_cache: dict[int, list[dict[str, Any]]] = {}

    async def warmup(self) -> None:
        logger.info("Loading fresh STRATZ data...")
        (heroes_raw, items_raw), meta_stats = await asyncio.gather(self.api.get_constants(), self.api.get_meta_rankings())

        heroes = []
        for hero in heroes_raw:
            hid = int(hero.get("id", 0) or 0)
            short_name = hero.get("shortName", "")
            heroes.append(
                {
                    "id": hid,
                    "localized_name": hero.get("displayName") or short_name,
                    "short_name": short_name,
                    "icon": f"https://cdn.stratz.com/images/dota2/heroes/{short_name}_icon.png" if short_name else "",
                }
            )

        heroes = sorted(heroes, key=lambda x: x.get("localized_name", ""))
        heroes_by_id = {int(hero["id"]): hero for hero in heroes}

        items_by_id: dict[int, dict[str, Any]] = {}
        for item in items_raw:
            item_id = int(item.get("id", 0) or 0)
            if item_id <= 0:
                continue
            items_by_id[item_id] = {
                "name": item.get("displayName") or item.get("shortName") or f"Item {item_id}",
                "img": item.get("image") or "",
            }

        self.data = HeroData(
            heroes=heroes,
            heroes_by_id=heroes_by_id,
            items_by_id=items_by_id,
            role_meta_stats=meta_stats,
        )
        self._matches_cache.clear()
        logger.info("STRATZ data loaded: %s heroes, %s items", len(heroes), len(items_by_id))

    def assert_ready(self) -> HeroData:
        if not self.data:
            raise RuntimeError("HeroService is not initialized. Call warmup() first.")
        return self.data

    async def get_hero_builds(self, hero_id: int) -> list[BuildStat]:
        self.assert_ready()
        if hero_id not in self._matches_cache:
            self._matches_cache[hero_id] = await self.api.get_hero_build_matches(hero_id)
        return self.build_analyzer.calculate_top_builds(self._matches_cache[hero_id])

    def get_meta_by_role(self) -> dict[str, list[HeroMetaEntry]]:
        data = self.assert_ready()
        return self.meta_analyzer.top_meta_by_role(data.role_meta_stats, data.heroes_by_id)

    def find_hero(self, hero_id: int) -> dict[str, Any] | None:
        return self.assert_ready().heroes_by_id.get(hero_id)
