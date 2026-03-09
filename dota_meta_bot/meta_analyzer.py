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
        "Carry": ("safe",),
        "Mid": ("mid",),
        "Offlane": ("off",),
        "Soft Support": ("roam",),
        "Hard Support": ("support",),
    }

    def top_meta_by_role(
        self,
        hero_stats: list[dict[str, Any]],
        heroes_by_id: dict[int, dict[str, Any]],
        top_n: int = 5,
    ) -> dict[str, list[HeroMetaEntry]]:
        result: dict[str, list[HeroMetaEntry]] = {}

        for role, role_keys in self.ROLE_CONFIG.items():
            entries: list[HeroMetaEntry] = []
            for stat in hero_stats:
                role_pick, role_win = self._extract_role_pick_win(stat, role_keys)
                if role_pick <= 0:
                    continue

                win_rate = (role_win / role_pick) * 100
                hero_id = int(stat["id"])
                hero = heroes_by_id.get(hero_id, {})
                entries.append(
                    HeroMetaEntry(
                        hero_id=hero_id,
                        hero_name=hero.get("localized_name", stat.get("localized_name", f"Hero {hero_id}")),
                        win_rate=win_rate,
                        picks=role_pick,
                    )
                )

            entries.sort(key=lambda value: (value.win_rate, value.picks), reverse=True)
            result[role] = entries[:top_n]

        return result

    @staticmethod
    def _extract_role_pick_win(stat: dict[str, Any], role_keys: tuple[str, ...]) -> tuple[int, int]:
        pick_value = 0
        win_value = 0

        for key in role_keys:
            pick_value += int(stat.get(f"{key}_pick", 0) or 0)
            win_value += int(stat.get(f"{key}_win", 0) or 0)

        if pick_value == 0:
            for bracket in ("8", "7", "6"):
                picks = int(stat.get(f"{bracket}_pick", 0) or 0)
                wins = int(stat.get(f"{bracket}_win", 0) or 0)
                if picks > 0:
                    pick_value, win_value = picks, wins
                    break

        return pick_value, win_value
