"""
Filter keyboards for property search
Provides quick filter buttons for different property types
"""

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def get_residential_filters_keyboard() -> InlineKeyboardMarkup:
    """
    Create filter keyboard for residential properties

    Returns:
        InlineKeyboardMarkup: Filter buttons for apartments/houses
    """
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="🏘️ Все районы",
                callback_data="filter:district:all"
            ),
            InlineKeyboardButton(
                text="💰 По цене",
                callback_data="filter:price"
            ),
        ],
        [
            InlineKeyboardButton(
                text="🛏️ Кол-во комнат",
                callback_data="filter:rooms"
            ),
            InlineKeyboardButton(
                text="📐 Площадь",
                callback_data="filter:area"
            ),
        ],
        [
            InlineKeyboardButton(
                text="📋 Показать все",
                callback_data="search:show_all"
            ),
        ],
        [
            InlineKeyboardButton(
                text="« Назад в меню",
                callback_data="back:main_menu"
            ),
        ],
    ])

    return keyboard


def get_commercial_filters_keyboard() -> InlineKeyboardMarkup:
    """
    Create filter keyboard for commercial properties

    Returns:
        InlineKeyboardMarkup: Filter buttons for offices/shops
    """
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="🏘️ Все районы",
                callback_data="filter:district:all"
            ),
            InlineKeyboardButton(
                text="💰 По цене",
                callback_data="filter:price"
            ),
        ],
        [
            InlineKeyboardButton(
                text="📐 Площадь",
                callback_data="filter:area"
            ),
            InlineKeyboardButton(
                text="🏢 Тип помещения",
                callback_data="filter:comm_type"
            ),
        ],
        [
            InlineKeyboardButton(
                text="📋 Показать все",
                callback_data="search:show_all"
            ),
        ],
        [
            InlineKeyboardButton(
                text="« Назад в меню",
                callback_data="back:main_menu"
            ),
        ],
    ])

    return keyboard
