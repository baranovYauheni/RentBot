"""
Keyboards for district selection during posting
"""

from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


# Popular districts in Batumi
DISTRICTS = [
    "Старый город",
    "Новый бульвар",
    "Аэропорт",
    "Химшиашвили",
    "Руставели",
    "Горгасали",
    "Ангиса",
    "Хелвачаури",
]


def get_districts_keyboard() -> ReplyKeyboardMarkup:
    """
    Create keyboard with district options

    Returns:
        ReplyKeyboardMarkup with districts and 'other' option
    """
    buttons = []

    # Add districts in rows of 2
    for i in range(0, len(DISTRICTS), 2):
        row = [KeyboardButton(text=DISTRICTS[i])]
        if i + 1 < len(DISTRICTS):
            row.append(KeyboardButton(text=DISTRICTS[i + 1]))
        buttons.append(row)

    # Add "Свой вариант" button
    buttons.append([KeyboardButton(text="Свой вариант")])

    # Add "Отмена" button
    buttons.append([KeyboardButton(text="❌ Отменить")])

    keyboard = ReplyKeyboardMarkup(
        keyboard=buttons,
        resize_keyboard=True,
        one_time_keyboard=True
    )

    return keyboard
