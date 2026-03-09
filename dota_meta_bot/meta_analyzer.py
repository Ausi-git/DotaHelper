from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class HeroMetaEntry:
    hero_id: int
    hero_name: str
    win_rate: float
    picks: int


class MetaAnalyzer:
    ROLE_CONFIG = {
        "Carry": ("position1PickCount", "position1WinCount"),
        "Mid": ("position2PickCount", "position2WinCount"),
        "Offlane": ("position3PickCount", "position3WinCount"),
        "Soft Support": ("position4PickCount", "position4WinCount"),
        "Hard Support": ("position5PickCount", "position5WinCount"),
    }

    def top_meta_by_role(
        self,
        hero_stats: list[dict[str, Any]],
        heroes_by_id: dict[int, dict[str, Any]],
        top_n: int = 5,
    ) -> dict[str, list[HeroMetaEntry]]:
        result: dict[str, list[HeroMetaEntry]] = {}
        for role, (pick_key, win_key) in self.ROLE_CONFIG.items():
            entries: list[HeroMetaEntry] = []
            for stat in hero_stats:
                picks = int(stat.get(pick_key, 0) or 0)
                wins = int(stat.get(win_key, 0) or 0)
                if picks <= 0:
                    continue

                hero_id = int(stat.get("heroId", 0) or 0)
                hero_name = heroes_by_id.get(hero_id, {}).get("localized_name", f"Hero {hero_id}")
                entries.append(
                    HeroMetaEntry(
                        hero_id=hero_id,
                        hero_name=hero_name,
                        win_rate=(wins / picks) * 100,
                        picks=picks,
                    )
                )

            entries.sort(key=lambda x: (x.win_rate, x.picks), reverse=True)
            result[role] = entries[:top_n]

        return result
