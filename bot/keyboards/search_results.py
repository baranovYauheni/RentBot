"""
Keyboards for search results display
Provides buttons for listing actions and pagination
"""

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def get_listing_card_keyboard(listing_id: int, participants_count: int) -> InlineKeyboardMarkup:
    """
    Create keyboard for a single listing card

    Args:
        listing_id: Listing ID
        participants_count: Number of participants (realtors) for this listing

    Returns:
        InlineKeyboardMarkup: Buttons for listing actions
    """
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text=f"👥 Контакты риелторов ({participants_count})",
                callback_data=f"listing:contacts:{listing_id}"
            ),
        ],
        [
            InlineKeyboardButton(
                text="⭐ В избранное",
                callback_data=f"fav:add:{listing_id}"
            ),
            InlineKeyboardButton(
                text="🔎 Открыть",
                callback_data=f"listing:open:{listing_id}"
            ),
        ],
    ])

    return keyboard


def get_pagination_keyboard(
    current_page: int,
    total_pages: int,
    intent: str
) -> InlineKeyboardMarkup:
    """
    Create pagination keyboard for search results

    Args:
        current_page: Current page number (0-indexed)
        total_pages: Total number of pages
        intent: Current search intent

    Returns:
        InlineKeyboardMarkup: Pagination buttons
    """
    buttons = []

    # Navigation row
    nav_row = []
    if current_page > 0:
        nav_row.append(InlineKeyboardButton(
            text="⬅️ Назад",
            callback_data=f"search:page:{intent}:{current_page - 1}"
        ))

    nav_row.append(InlineKeyboardButton(
        text=f"📄 {current_page + 1}/{total_pages}",
        callback_data="search:page_info"
    ))

    if current_page < total_pages - 1:
        nav_row.append(InlineKeyboardButton(
            text="Вперёд ➡️",
            callback_data=f"search:page:{intent}:{current_page + 1}"
        ))

    buttons.append(nav_row)

    # Back to menu button
    buttons.append([
        InlineKeyboardButton(
            text="« Назад в меню",
            callback_data="back:main_menu"
        )
    ])

    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
    return keyboard
