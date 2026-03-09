from __future__ import annotations

import logging

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.constants import ParseMode
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, ContextTypes

from hero_service import HeroService
from keyboard import hero_selection_keyboard, main_menu_keyboard

logger = logging.getLogger(__name__)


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
            await update.callback_query.edit_message_text(text, parse_mode=ParseMode.MARKDOWN, reply_markup=main_menu_keyboard())

    async def meta_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        output = self._build_meta_text()
        if update.message:
            await update.message.reply_text(output, parse_mode=ParseMode.MARKDOWN)
        elif update.callback_query:
            await update.callback_query.edit_message_text(output, parse_mode=ParseMode.MARKDOWN)

    def _build_meta_text(self) -> str:
        role_meta = self.hero_service.get_meta_by_role()
        lines = ["*Current Meta Heroes by Role*"]
        for role, heroes in role_meta.items():
            lines.append(f"\n*{role.upper()}*")
            for idx, hero in enumerate(heroes, start=1):
                lines.append(f"{idx}. {hero.hero_name} — {hero.win_rate:.1f}% ({hero.picks} picks)")
            if not heroes:
                lines.append("No data.")
        return "\n".join(lines)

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
            return
        if data == "menu:select_hero":
            await self._show_hero_selection(query, 0)
            return
        if data == "menu:meta":
            await self.meta_command(update, context)
            return
        if data.startswith("heroes_page:"):
            await self._show_hero_selection(query, int(data.split(":", 1)[1]))
            return
        if data.startswith("hero:"):
            await self._show_hero_builds(query, int(data.split(":", 1)[1]))

    async def _show_hero_selection(self, query, page: int) -> None:
        data = self.hero_service.assert_ready()
        keyboard = hero_selection_keyboard(data.heroes, page)

        start = page * 12
        end = min(start + 12, len(data.heroes))
        page_heroes = data.heroes[start:end]

        text_lines = ["*Select a hero*", "", "Hero icon links for this page:"]
        for hero in page_heroes:
            icon = hero.get("icon")
            if icon:
                text_lines.append(f"• [{hero['localized_name']}]({icon})")
            else:
                text_lines.append(f"• {hero['localized_name']}")

        await query.edit_message_text("\n".join(text_lines), parse_mode=ParseMode.MARKDOWN, reply_markup=keyboard)

    async def _show_hero_builds(self, query, hero_id: int) -> None:
        hero = self.hero_service.find_hero(hero_id)
        if not hero:
            await query.edit_message_text("Hero not found.")
            return

        back = InlineKeyboardMarkup([[InlineKeyboardButton("⬅ Back to heroes", callback_data="menu:select_hero")]])

        try:
            builds = await self.hero_service.get_hero_builds(hero_id)
        except Exception:
            logger.exception("Failed loading hero builds for %s", hero_id)
            await query.edit_message_text("Error loading build data. Try again in a moment.", reply_markup=back)
            return

        if not builds:
            await query.edit_message_text(
                f"Not enough full 6-slot build samples for {hero['localized_name']}.",
                reply_markup=back,
            )
            return

        data = self.hero_service.assert_ready()
        lines = [f"*Top Builds for {hero['localized_name']}*"]
        for index, build in enumerate(builds, start=1):
            lines.append(f"\n*Build #{index}*")
            lines.extend(data.items_by_id.get(item_id, {}).get("name", f"Item {item_id}") for item_id in build.items)
            lines.append(f"Winrate: {build.win_rate:.1f}%")
            lines.append(f"Pick rate: {build.pick_rate:.1f}%")
            lines.append(f"Matches: {build.matches}")

        await query.edit_message_text("\n".join(lines), parse_mode=ParseMode.MARKDOWN, reply_markup=back)

    def run(self) -> None:
        self.application.run_polling()
