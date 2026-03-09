from __future__ import annotations

import asyncio

from bot import DotaMetaBot
from config import LOG_LEVEL, STRATZ_API_TOKEN, TELEGRAM_BOT_TOKEN
from hero_service import HeroService
from stratz_api import StratzAPI
from utils import setup_logging


def main() -> None:
    setup_logging(LOG_LEVEL)

    if TELEGRAM_BOT_TOKEN == "PUT_YOUR_BOT_TOKEN_HERE":
        raise RuntimeError("Set TELEGRAM_BOT_TOKEN in config.py or TELEGRAM_BOT_TOKEN env var.")
    if STRATZ_API_TOKEN == "PUT_YOUR_STRATZ_TOKEN_HERE":
        raise RuntimeError("Set STRATZ_API_TOKEN in config.py or STRATZ_API_TOKEN env var.")

    hero_service = HeroService(StratzAPI())
    asyncio.run(hero_service.warmup())

    DotaMetaBot(token=TELEGRAM_BOT_TOKEN, hero_service=hero_service).run()


if __name__ == "__main__":
    main()
