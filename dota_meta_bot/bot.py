from __future__ import annotations

import logging

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.constants import ParseMode
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, ContextTypes

from hero_service import HeroService
from keyboard import hero_selection_keyboard, main_menu_keyboard

logger = logging.getLogger(__name__)
CDN_BASE = "https://cdn.cloudflare.steamstatic.com"


class DotaMetaBot:
    def __init__(self, token: str, hero_service: HeroService) -> None:
        self.hero_service = hero_service
        self.application = Application.builder().token(token).build()
        self._register_handlers()

    def _register_handlers(self) -> None:
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("main", self.main_command))
        self.application.add_handler(CommandHandler("meta", self.meta_command))
        self.application.add_handler(CallbackQueryHandler(self.handle_callback))

    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        await self._show_main_menu(update)

    async def main_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        await self._show_main_menu(update)

    async def _show_main_menu(self, update: Update) -> None:
        text = "*Dota 2 Meta Analyzer*\n\nChoose an action:"
        if update.message:
            await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN, reply_markup=main_menu_keyboard())
        elif update.callback_query:
            await update.callback_query.edit_message_text(
                text,
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=main_menu_keyboard(),
            )

    async def meta_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        output = self._build_meta_text()
        if update.message:
            await update.message.reply_text(output, parse_mode=ParseMode.MARKDOWN)
        elif update.callback_query:
            await update.callback_query.edit_message_text(output, parse_mode=ParseMode.MARKDOWN)

    def _build_meta_text(self) -> str:
        role_meta = self.hero_service.get_meta_by_role()
        sections = ["*Current Meta Heroes by Role*"]

        for role, heroes in role_meta.items():
            sections.append(f"\n*{role.upper()}*")
            if not heroes:
                sections.append("No data.")
                continue
            for index, hero in enumerate(heroes, start=1):
                sections.append(f"{index}. {hero.hero_name} — {hero.win_rate:.1f}% ({hero.picks} picks)")

        return "\n".join(sections)

    async def handle_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        query = update.callback_query
        if not query:
            return
        await query.answer()

        data = query.data or ""
        if data == "noop":
            return
        if data == "menu:main":
            await self._show_main_menu(update)
        elif data == "menu:select_hero":
            await self._show_hero_selection(query, 0)
        elif data == "menu:meta":
            await self.meta_command(update, context)
        elif data.startswith("heroes_page:"):
            await self._show_hero_selection(query, int(data.split(":")[1]))
        elif data.startswith("hero:"):
            await self._show_hero_builds(query, int(data.split(":")[1]))

    async def _show_hero_selection(self, query, page: int) -> None:
        data = self.hero_service.assert_ready()
        keyboard = hero_selection_keyboard(data.heroes, page)

        start = page * 12
        end = min(start + 12, len(data.heroes))
        icon_lines = []
        for hero in data.heroes[start:end]:
            if hero.get("icon"):
                icon_lines.append(f"• [{hero['localized_name']}]({CDN_BASE}{hero['icon']})")

        text = "*Select a hero*\n\nHero icon links for this page:\n" + "\n".join(icon_lines)
        await query.edit_message_text(text, parse_mode=ParseMode.MARKDOWN, reply_markup=keyboard)

    async def _show_hero_builds(self, query, hero_id: int) -> None:
        hero = self.hero_service.find_hero(hero_id)
        if not hero:
            await query.edit_message_text("Hero not found.")
            return

        try:
            builds = await self.hero_service.get_hero_builds(hero_id)
        except Exception:
            logger.exception("Failed loading hero builds")
            await query.edit_message_text("Error loading build data. Try again in a moment.")
            return

        back = InlineKeyboardMarkup([[InlineKeyboardButton("⬅ Back to heroes", callback_data="menu:select_hero")]])

        if not builds:
            await query.edit_message_text(
                f"Not enough match sample for full 6-slot builds for {hero['localized_name']}.",
                reply_markup=back,
            )
            return

        data = self.hero_service.assert_ready()
        lines = [f"*Top Builds for {hero['localized_name']}*"]
        for index, build in enumerate(builds, start=1):
            lines.append(f"\n*Build #{index}*")
            for item_id in build.items:
                item_name = data.items_by_id.get(item_id, {}).get("name", f"Item {item_id}")
                lines.append(item_name)
            lines.append(f"Winrate: {build.win_rate:.1f}%")
            lines.append(f"Pick rate: {build.pick_rate:.1f}%")
            lines.append(f"Matches: {build.matches}")

        await query.edit_message_text("\n".join(lines), parse_mode=ParseMode.MARKDOWN, reply_markup=back)

    def run(self) -> None:
        self.application.run_polling()
