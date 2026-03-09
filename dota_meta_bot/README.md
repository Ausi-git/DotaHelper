# Dota Meta Bot (STRATZ)

Telegram bot for Dota 2 meta analysis using **STRATZ API** data.

## Features
- `/start` and `/main`: main menu with buttons
- Hero selection via inline keyboard with pagination
- Top 5 **full 6-item builds** for selected hero
- `/meta`: top 5 heroes for Carry, Mid, Offlane, Soft Support, Hard Support
- Fresh STRATZ fetch on each startup
- Async API calls, rate limiting, logging, and error handling

## Project structure
```
dota_meta_bot/
    main.py
    config.py
    bot.py
    stratz_api.py
    hero_service.py
    build_analyzer.py
    meta_analyzer.py
    keyboard.py
    utils.py
```

## Run locally
1. Install Python 3.11+
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Create a Telegram bot with **@BotFather** and get bot token
4. Create STRATZ developer token in your STRATZ account
5. Set tokens:
   ```bash
   export TELEGRAM_BOT_TOKEN="<YOUR_TELEGRAM_TOKEN>"
   export STRATZ_API_TOKEN="<YOUR_STRATZ_TOKEN>"
   ```
   (or edit `config.py`)
6. Start the bot:
   ```bash
   python main.py
   ```

## Notes
- STRATZ GraphQL schema may evolve; if fields change, update `stratz_api.py` queries.
- Builds with low sample size are automatically filtered.
