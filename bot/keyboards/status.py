"""
Keyboard for status management (rented/sold/archive)
"""

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def get_status_management_keyboard(listing_id: int) -> InlineKeyboardMarkup:
    """
    Get keyboard for managing listing status

    Args:
        listing_id: Listing ID

    Returns:
        InlineKeyboardMarkup with status management buttons
    """
    buttons = [
        [
            InlineKeyboardButton(
                text="🟩 Пометить как СДАНО",
                callback_data=f"listing:mark_rented:{listing_id}"
            )
        ],
        [
            InlineKeyboardButton(
                text="🟥 Пометить как ПРОДАНО",
                callback_data=f"listing:mark_sold:{listing_id}"
            )
        ],
        [
            InlineKeyboardButton(
                text="🗄️ Архивировать",
                callback_data=f"listing:archive:{listing_id}"
            )
        ],
        [
            InlineKeyboardButton(
                text="◀️ Назад",
                callback_data=f"listing:back:{listing_id}"
            )
        ]
    ]

    return InlineKeyboardMarkup(inline_keyboard=buttons)
