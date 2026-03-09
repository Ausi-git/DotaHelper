# Dota Meta Bot

Telegram bot for Dota 2 meta analysis with real OpenDota data.

## Features
- `/start` and `/main`: main menu with buttons
- Hero selection via inline keyboard with pagination
- Top 5 **full 6-item builds** for selected hero
- `/meta`: top 5 heroes for Carry, Mid, Offlane, Soft Support, Hard Support
- Fresh OpenDota fetch on each startup
- Async API calls, rate limiting, logging, and error handling

## Project structure
```
dota_meta_bot/
    main.py
    config.py
    bot.py
    opendota_api.py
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
3. Create a Telegram bot with **@BotFather** and get the token
4. Set your token (choose one):
   - environment variable:
     ```bash
     export TELEGRAM_BOT_TOKEN="<YOUR_TOKEN>"
     ```
   - or update `config.py`
5. Start the bot:
   ```bash
   python main.py
   ```

## Notes
- OpenDota endpoints are public but can be rate-limited.
- Hero icons are displayed as clickable icon links on hero page messages.
- Build quality depends on available recent matches; low sample builds are filtered.
