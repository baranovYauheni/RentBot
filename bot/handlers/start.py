"""
Start command handler for Batumi Realty Bot
Handles /start command and main menu callbacks
"""

from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery

from bot.keyboards.main_menu import get_main_menu_keyboard
from core.config import config
from core.logging import get_logger

logger = get_logger(__name__)

# Create router for start-related handlers
router = Router(name="start")


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    """
    Handle /start command - show welcome message and main menu

    Args:
        message: Incoming message with /start command
    """
    user = message.from_user
    logger.info(f"User {user.id} ({user.username or user.first_name}) started the bot")

    welcome_text = (
        f"Добро пожаловать в {config.BOT_NAME}! 🏠\n\n"
        f"Я помогу вам найти недвижимость в городе {config.CITY} или "
        f"опубликовать ваше объявление.\n\n"
        f"Выберите интересующий вас раздел:"
    )

    await message.answer(
        text=welcome_text,
        reply_markup=get_main_menu_keyboard()
    )


# Callback handlers for main menu buttons
@router.callback_query(F.data == "intent:rent_res")
async def callback_rent_residential(callback: CallbackQuery) -> None:
    """Handle 'Rent Residential' button"""
    await callback.answer("🏠 Аренда жилья")
    await callback.message.answer(
        "🏠 Раздел \"Аренда жилья\" в разработке.\n\n"
        "Здесь вы сможете найти квартиры и дома в аренду в Батуми."
    )


@router.callback_query(F.data == "intent:sell_res")
async def callback_sell_residential(callback: CallbackQuery) -> None:
    """Handle 'Buy Residential' button"""
    await callback.answer("🏷️ Покупка жилья")
    await callback.message.answer(
        "🏷️ Раздел \"Покупка жилья\" в разработке.\n\n"
        "Здесь вы сможете найти квартиры и дома для покупки в Батуми."
    )


@router.callback_query(F.data == "intent:rent_com")
async def callback_rent_commercial(callback: CallbackQuery) -> None:
    """Handle 'Rent Commercial' button"""
    await callback.answer("🏢 Аренда коммерции")
    await callback.message.answer(
        "🏢 Раздел \"Аренда коммерческой недвижимости\" в разработке.\n\n"
        "Здесь вы сможете найти офисы, магазины и другую коммерческую недвижимость в аренду."
    )


@router.callback_query(F.data == "intent:sell_com")
async def callback_sell_commercial(callback: CallbackQuery) -> None:
    """Handle 'Buy Commercial' button"""
    await callback.answer("💼 Покупка коммерции")
    await callback.message.answer(
        "💼 Раздел \"Покупка коммерческой недвижимости\" в разработке.\n\n"
        "Здесь вы сможете найти офисы, магазины и другую коммерческую недвижимость для покупки."
    )


@router.callback_query(F.data == "open:favorites")
async def callback_favorites(callback: CallbackQuery) -> None:
    """Handle 'Favorites' button"""
    await callback.answer("⭐ Избранное")
    await callback.message.answer(
        "⭐ Раздел \"Избранное\" в разработке.\n\n"
        "Здесь будут сохраняться объявления, которые вы отметили как избранные."
    )


@router.callback_query(F.data == "post:new_listing")
async def callback_new_listing(callback: CallbackQuery) -> None:
    """Handle 'Post New Listing' button"""
    await callback.answer("📤 Новое объявление")
    await callback.message.answer(
        "📤 Раздел \"Публикация объявления\" в разработке.\n\n"
        "Здесь вы сможете разместить своё объявление о продаже или аренде недвижимости."
    )


@router.callback_query(F.data == "lang:menu")
async def callback_language_menu(callback: CallbackQuery) -> None:
    """Handle 'Language' button"""
    await callback.answer("🌐 Выбор языка")
    await callback.message.answer(
        "🌐 Раздел \"Выбор языка\" в разработке.\n\n"
        "Доступные языки: Русский, English\n"
        "Планируется добавление: ქართული (Georgian)"
    )


@router.callback_query(F.data == "help")
async def callback_help(callback: CallbackQuery) -> None:
    """Handle 'Help' button"""
    await callback.answer("❓ Помощь")
    help_text = (
        "❓ Помощь\n\n"
        "Этот бот помогает найти и опубликовать объявления о недвижимости в Батуми.\n\n"
        "Основные функции:\n"
        "• 🏠 Поиск жилья в аренду/продажу\n"
        "• 🏢 Поиск коммерческой недвижимости\n"
        "• 📤 Публикация своих объявлений\n"
        "• ⭐ Сохранение понравившихся объявлений\n\n"
        "Для возврата в главное меню используйте /start"
    )
    await callback.message.answer(help_text)
