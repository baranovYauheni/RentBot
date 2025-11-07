"""
Keyboards for posting flow
"""

from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton


def get_listing_types_keyboard() -> ReplyKeyboardMarkup:
    """
    Create keyboard with listing type options

    Returns:
        ReplyKeyboardMarkup with 4 types
    """
    buttons = [
        [
            KeyboardButton(text="🏠 Сдам жилье"),
            KeyboardButton(text="🏠 Продам жилье"),
        ],
        [
            KeyboardButton(text="🏢 Сдам коммерцию"),
            KeyboardButton(text="🏢 Продам коммерцию"),
        ],
        [
            KeyboardButton(text="❌ Отменить"),
        ],
    ]

    keyboard = ReplyKeyboardMarkup(
        keyboard=buttons,
        resize_keyboard=True,
        one_time_keyboard=True
    )

    return keyboard


def get_currency_keyboard() -> ReplyKeyboardMarkup:
    """
    Create keyboard for currency selection

    Returns:
        ReplyKeyboardMarkup with USD and GEL
    """
    buttons = [
        [
            KeyboardButton(text="USD $"),
            KeyboardButton(text="GEL ₾"),
        ],
        [
            KeyboardButton(text="❌ Отменить"),
        ],
    ]

    keyboard = ReplyKeyboardMarkup(
        keyboard=buttons,
        resize_keyboard=True,
        one_time_keyboard=True
    )

    return keyboard


def get_skip_coordinates_keyboard() -> ReplyKeyboardMarkup:
    """
    Create keyboard with skip option for coordinates

    Returns:
        ReplyKeyboardMarkup with skip button
    """
    buttons = [
        [KeyboardButton(text="Пропустить")],
        [KeyboardButton(text="❌ Отменить")],
    ]

    keyboard = ReplyKeyboardMarkup(
        keyboard=buttons,
        resize_keyboard=True,
        one_time_keyboard=True
    )

    return keyboard


def get_confirm_keyboard() -> InlineKeyboardMarkup:
    """
    Create inline keyboard for final confirmation

    Returns:
        InlineKeyboardMarkup with confirm/cancel buttons
    """
    buttons = [
        [
            InlineKeyboardButton(text="✅ Опубликовать", callback_data="post:confirm"),
            InlineKeyboardButton(text="❌ Отменить", callback_data="post:cancel"),
        ],
    ]

    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
    return keyboard


def get_cancel_keyboard() -> ReplyKeyboardMarkup:
    """
    Create simple keyboard with just cancel button

    Returns:
        ReplyKeyboardMarkup with cancel button
    """
    buttons = [
        [KeyboardButton(text="❌ Отменить")],
    ]

    keyboard = ReplyKeyboardMarkup(
        keyboard=buttons,
        resize_keyboard=True,
        one_time_keyboard=True
    )

    return keyboard
