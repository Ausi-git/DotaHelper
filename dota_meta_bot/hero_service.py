from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass
from typing import Any

from build_analyzer import BuildAnalyzer, BuildStat
from meta_analyzer import HeroMetaEntry, MetaAnalyzer
from opendota_api import OpenDotaAPI

logger = logging.getLogger(__name__)


@dataclass
class HeroData:
    heroes: list[dict[str, Any]]
    heroes_by_id: dict[int, dict[str, Any]]
    items_by_id: dict[int, dict[str, Any]]
    hero_stats: list[dict[str, Any]]


class HeroService:
    def __init__(self, api: OpenDotaAPI) -> None:
        self.api = api
        self.build_analyzer = BuildAnalyzer()
        self.meta_analyzer = MetaAnalyzer()
        self.data: HeroData | None = None
        self._matches_cache: dict[int, list[dict[str, Any]]] = {}

    async def warmup(self) -> None:
        logger.info("Loading fresh OpenDota data...")
        heroes, hero_stats, items_constants = await asyncio.gather(
            self.api.get_heroes(),
            self.api.get_hero_stats(),
            self.api.get_items_constants(),
        )

        heroes = sorted(heroes, key=lambda item: item.get("localized_name", ""))
        heroes_by_id = {int(hero["id"]): hero for hero in heroes}

        items_by_id: dict[int, dict[str, Any]] = {}
        for item_key, item_data in items_constants.items():
            item_id = item_data.get("id")
            if item_id is not None:
                items_by_id[int(item_id)] = {
                    "name": item_data.get("dname") or item_key,
                    "img": item_data.get("img", ""),
                }

        self.data = HeroData(
            heroes=heroes,
            heroes_by_id=heroes_by_id,
            items_by_id=items_by_id,
            hero_stats=hero_stats,
        )
        self._matches_cache.clear()
        logger.info("OpenDota data loaded: %s heroes, %s items", len(heroes), len(items_by_id))

    def assert_ready(self) -> HeroData:
        if not self.data:
            raise RuntimeError("HeroService is not initialized. Call warmup() first.")
        return self.data

    async def get_hero_builds(self, hero_id: int) -> list[BuildStat]:
        self.assert_ready()

        if hero_id not in self._matches_cache:
            self._matches_cache[hero_id] = await self.api.get_hero_matches(hero_id)

        matches = self._matches_cache[hero_id]
        return self.build_analyzer.calculate_top_builds(matches=matches, hero_id=hero_id)

    def get_meta_by_role(self) -> dict[str, list[HeroMetaEntry]]:
        data = self.assert_ready()
        return self.meta_analyzer.top_meta_by_role(data.hero_stats, data.heroes_by_id)

    def find_hero(self, hero_id: int) -> dict[str, Any] | None:
        data = self.assert_ready()
        return data.heroes_by_id.get(hero_id)
