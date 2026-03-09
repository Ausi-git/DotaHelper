from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd

from config import MIN_BUILD_SAMPLE_SIZE
from utils import is_full_build, normalized_build_signature


@dataclass
class BuildStat:
    items: list[int]
    matches: int
    wins: int
    win_rate: float
    pick_rate: float


class BuildAnalyzer:
    def __init__(self, min_sample_size: int = MIN_BUILD_SAMPLE_SIZE) -> None:
        self.min_sample_size = min_sample_size

    def calculate_top_builds(self, matches: list[dict[str, Any]], hero_id: int, top_n: int = 5) -> list[BuildStat]:
        rows: list[dict[str, Any]] = []
        for match in matches:
            items = [int(match.get(f"item_{slot}", 0) or 0) for slot in range(6)]
            if not is_full_build(items):
                continue
            rows.append(
                {
                    "signature": normalized_build_signature(items),
                    "win": 1 if self._is_player_win(match) else 0,
                }
            )

        if not rows:
            return []

        df = pd.DataFrame(rows)
        grouped = (
            df.groupby("signature", as_index=False)
            .agg(matches=("win", "count"), wins=("win", "sum"))
            .query("matches >= @self.min_sample_size")
        )
        if grouped.empty:
            return []

        total_matches = grouped["matches"].sum()
        grouped["win_rate"] = (grouped["wins"] / grouped["matches"]) * 100
        grouped["pick_rate"] = (grouped["matches"] / total_matches) * 100
        grouped = grouped.sort_values(["win_rate", "pick_rate", "matches"], ascending=False).head(top_n)

        return [
            BuildStat(
                items=list(row.signature),
                matches=int(row.matches),
                wins=int(row.wins),
                win_rate=float(row.win_rate),
                pick_rate=float(row.pick_rate),
            )
            for row in grouped.itertuples(index=False)
        ]

    @staticmethod
    def _is_player_win(match: dict[str, Any]) -> bool:
        radiant_win = bool(match.get("radiant_win"))
        player_slot = int(match.get("player_slot", 0) or 0)
        is_radiant = player_slot < 128
        return radiant_win if is_radiant else not radiant_win
