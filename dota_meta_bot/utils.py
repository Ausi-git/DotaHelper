from __future__ import annotations

import logging
from collections import Counter
from typing import Iterable


def setup_logging(level: str) -> None:
    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )


def chunked(items: list, chunk_size: int) -> Iterable[list]:
    for index in range(0, len(items), chunk_size):
        yield items[index : index + chunk_size]


def normalized_build_signature(item_ids: list[int]) -> tuple[int, ...]:
    return tuple(sorted(item_ids))


def is_full_build(item_ids: list[int]) -> bool:
    cleaned = [item for item in item_ids if item and item > 0]
    return len(cleaned) == 6


def top_counts(values: list, top_n: int) -> list[tuple[object, int]]:
    return Counter(values).most_common(top_n)
