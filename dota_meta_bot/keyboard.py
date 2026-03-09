from __future__ import annotations

import math

from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from config import HEROES_PER_PAGE


def main_menu_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("Select Hero", callback_data="menu:select_hero")],
            [InlineKeyboardButton("Current Meta Heroes", callback_data="menu:meta")],
        ]
    )


def hero_selection_keyboard(heroes: list[dict], page: int = 0) -> InlineKeyboardMarkup:
    total_pages = max(1, math.ceil(len(heroes) / HEROES_PER_PAGE))
    page = max(0, min(page, total_pages - 1))
    start = page * HEROES_PER_PAGE
    end = start + HEROES_PER_PAGE
    visible_heroes = heroes[start:end]

    rows = []
    for hero in visible_heroes:
        hero_name = hero.get("localized_name", "Unknown")
        rows.append(
            [
                InlineKeyboardButton(
                    text=f"🛡 {hero_name}",
                    callback_data=f"hero:{hero['id']}",
                )
            ]
        )

    navigation = []
    if page > 0:
        navigation.append(InlineKeyboardButton("⬅️ Prev", callback_data=f"heroes_page:{page - 1}"))
    navigation.append(InlineKeyboardButton(f"{page + 1}/{total_pages}", callback_data="noop"))
    if page < total_pages - 1:
        navigation.append(InlineKeyboardButton("Next ➡️", callback_data=f"heroes_page:{page + 1}"))

    rows.append(navigation)
    rows.append([InlineKeyboardButton("⬅ Main Menu", callback_data="menu:main")])
    return InlineKeyboardMarkup(rows)
