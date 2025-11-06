"""
Main menu keyboards for Batumi Realty Bot
Provides inline keyboards for navigation and user interactions
"""

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def get_main_menu_keyboard() -> InlineKeyboardMarkup:
    """
    Create main menu inline keyboard with property search options

    Layout:
    [🏠 Арендовать жильё] [🏷️ Купить жильё]
    [🏢 Арендовать коммерцию] [💼 Купить коммерцию]
    [⭐ Избранное]
    [📤 Опубликовать объявление]
    [🌐 Язык] [❓ Помощь]

    Returns:
        InlineKeyboardMarkup: Main menu keyboard
    """
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        # Row 1: Residential rent and sale (2x2 grid starts)
        [
            InlineKeyboardButton(
                text="🏠 Арендовать жильё",
                callback_data="intent:rent_res"
            ),
            InlineKeyboardButton(
                text="🏷️ Купить жильё",
                callback_data="intent:sell_res"
            ),
        ],
        # Row 2: Commercial rent and sale (2x2 grid ends)
        [
            InlineKeyboardButton(
                text="🏢 Арендовать коммерцию",
                callback_data="intent:rent_com"
            ),
            InlineKeyboardButton(
                text="💼 Купить коммерцию",
                callback_data="intent:sell_com"
            ),
        ],
        # Row 3: Favorites
        [
            InlineKeyboardButton(
                text="⭐ Избранное",
                callback_data="open:favorites"
            ),
        ],
        # Row 4: Post new listing
        [
            InlineKeyboardButton(
                text="📤 Опубликовать объявление",
                callback_data="post:new_listing"
            ),
        ],
        # Row 5: Language and Help
        [
            InlineKeyboardButton(
                text="🌐 Язык",
                callback_data="lang:menu"
            ),
            InlineKeyboardButton(
                text="❓ Помощь",
                callback_data="help"
            ),
        ],
    ])

    return keyboard
