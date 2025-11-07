"""
Start command handler for Batumi Realty Bot
Handles /start command and main menu callbacks
"""

from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery

from bot.keyboards.main_menu import get_main_menu_keyboard
from bot.keyboards.search_results import get_listing_card_keyboard
from repositories.listings_repo import ListingsRepository, UsersRepository, FavoritesRepository
from core.config import config
from core.logging import get_logger

logger = get_logger(__name__)

# Create router for start-related handlers
router = Router(name="start")

# Initialize repositories
listings_repo = ListingsRepository()
users_repo = UsersRepository()
favorites_repo = FavoritesRepository()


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


# Callback handlers for main menu buttons (other than intents)
# Note: Intent handlers (rent_res, sell_res, rent_com, sell_com) are in intents.py

@router.callback_query(F.data == "open:favorites")
async def callback_favorites(callback: CallbackQuery) -> None:
    """Handle 'Favorites' button - show user's favorite listings"""
    await callback.answer("⭐ Избранное")

    # Get user from database
    user = users_repo.get_user_by_tg_id(callback.from_user.id)
    if not user:
        await callback.message.answer("❌ Ошибка: пользователь не найден")
        return

    # Get user's favorite listings
    favorites = favorites_repo.get_user_favorites(user.id)

    if not favorites:
        await callback.message.answer(
            "⭐ <b>Избранное</b>\n\n"
            "У вас пока нет сохраненных объявлений.\n\n"
            "Добавляйте объявления в избранное, нажимая на кнопку ⭐ в карточках."
        )
        return

    # Send header
    header = (
        f"⭐ <b>Избранное</b>\n\n"
        f"Сохраненных объявлений: {len(favorites)}\n"
    )
    await callback.message.answer(header)

    # Send each favorite listing
    for listing in favorites:
        # Get participants for this listing
        participants = listings_repo.get_participants_by_listing(listing.id)

        # Check if user is participant (for manage button)
        is_participant = listings_repo.is_user_participant(listing.id, user.id)

        # Format card using same format as search results
        card_text = _format_listing_card(listing, participants)
        keyboard = get_listing_card_keyboard(listing.id, show_manage_button=is_participant)

        await callback.message.answer(
            text=card_text,
            reply_markup=keyboard
        )


def _format_listing_card(listing, participants) -> str:
    """
    Format listing as a card (same format as search results)

    Args:
        listing: Listing object
        participants: List of (Participant, User) tuples

    Returns:
        Formatted card text
    """
    # Determine listing type tags
    type_tags = {
        "rent_res": "#сдам #сдаётся",
        "sell_res": "#продам #продаётся",
        "rent_com": "#сдам #коммерция",
        "sell_com": "#продам #коммерция"
    }
    tags = type_tags.get(listing.type, "")

    # Add status badge
    status_badge = ""
    if listing.status == 'rented':
        status_badge = " 🟩СДАНО"
    elif listing.status == 'sold':
        status_badge = " 🟥ПРОДАНО"
    elif listing.status == 'archived':
        status_badge = " 🗄️АРХИВ"

    # Format header: №ID #tags rooms
    header = f"№{listing.id} {tags}{status_badge}"
    if listing.rooms:
        header += f" {listing.rooms}+1"

    card = f"<b>{header}</b>\n"

    # Address/District
    if listing.district:
        card += f"📍 {listing.district}\n"

    # Area and other characteristics
    if listing.area_m2:
        card += f"📐 Площадь {int(listing.area_m2)}кв\n"

    if listing.rooms:
        if listing.rooms == 1:
            card += f"🛏 Одна спальня\n"
        elif listing.rooms == 2:
            card += f"🛏 Две спальни\n"
        else:
            card += f"🛏 {listing.rooms} спальни\n"

    # Description (if available, truncated)
    if listing.description:
        desc = listing.description[:150]
        if len(listing.description) > 150:
            desc += "..."
        card += f"📝 {desc}\n"

    # Price
    if listing.price and listing.currency:
        currency_symbol = "$" if listing.currency == "USD" else "₾"
        price_text = "Цена"
        if listing.type in ["rent_res", "rent_com"]:
            price_text += " в месяц"
        card += f"💵 {price_text} - {currency_symbol}{int(listing.price)}\n"

    # Contacts - always show if participants exist
    if participants:
        card += f"\n"
        for participant, user in participants:
            contact_parts = []

            # Add username if available
            if user.username:
                contact_parts.append(f"@{user.username}")

            # Add phone if available
            if user.phone:
                contact_parts.append(user.phone)

            # Show contact line if at least one piece of info is available
            if contact_parts:
                card += f"🏢 {' '.join(contact_parts)}\n"

    return card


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
