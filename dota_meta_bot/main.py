from __future__ import annotations

import asyncio

from bot import DotaMetaBot
from config import LOG_LEVEL, TELEGRAM_BOT_TOKEN
from hero_service import HeroService
from opendota_api import OpenDotaAPI
from utils import setup_logging


def main() -> None:
    setup_logging(LOG_LEVEL)

    if TELEGRAM_BOT_TOKEN == "PUT_YOUR_BOT_TOKEN_HERE":
        raise RuntimeError("Set TELEGRAM_BOT_TOKEN in config.py or TELEGRAM_BOT_TOKEN env var.")

    api = OpenDotaAPI()
    hero_service = HeroService(api)
    asyncio.run(hero_service.warmup())

    bot = DotaMetaBot(token=TELEGRAM_BOT_TOKEN, hero_service=hero_service)
    bot.run()


if __name__ == "__main__":
    main()
