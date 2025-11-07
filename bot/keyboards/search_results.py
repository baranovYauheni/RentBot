"""
Keyboards for search results display
Provides buttons for listing actions and pagination
"""

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def get_listing_card_keyboard(listing_id: int, show_manage_button: bool = False) -> InlineKeyboardMarkup:
    """
    Create keyboard for a single listing card

    Args:
        listing_id: Listing ID
        show_manage_button: If True, adds "Manage" button for participants/admins

    Returns:
        InlineKeyboardMarkup: Buttons for listing actions
    """
    buttons = [
        [
            InlineKeyboardButton(
                text="⭐ В избранное",
                callback_data=f"fav:add:{listing_id}"
            ),
        ]
    ]

    # Add manage button for participants
    if show_manage_button:
        buttons.append([
            InlineKeyboardButton(
                text="⚙️ Управление",
                callback_data=f"listing:manage:{listing_id}"
            )
        ])

    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)

    return keyboard


def get_listing_details_keyboard(listing_id: int, phone: str | None = None) -> InlineKeyboardMarkup:
    """
    Create keyboard for listing details view with all action buttons

    Args:
        listing_id: Listing ID
        phone: Phone number for call button (if available)

    Returns:
        InlineKeyboardMarkup: Full action buttons
    """
    buttons = []

    # First row: Call and Message buttons (if phone available)
    if phone:
        first_row = [
            InlineKeyboardButton(
                text="📞 Позвонить",
                url=f"tel:{phone}"
            ),
            InlineKeyboardButton(
                text="💬 Написать",
                url=f"https://wa.me/{phone.replace('+', '').replace(' ', '')}"
            ),
        ]
        buttons.append(first_row)

    # Second row: Favorite and Report
    second_row = [
        InlineKeyboardButton(
            text="⭐ В избранное",
            callback_data=f"fav:add:{listing_id}"
        ),
        InlineKeyboardButton(
            text="🚩 Пожаловаться",
            callback_data=f"report:{listing_id}"
        ),
    ]
    buttons.append(second_row)

    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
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
