"""
Search handlers for property listings
Handles search results display, pagination, contacts, and favorites
"""

from aiogram import Router, F
from aiogram.types import CallbackQuery

from bot.keyboards.search_results import get_listing_card_keyboard, get_pagination_keyboard
from repositories.listings_repo import ListingsRepository, UsersRepository, FavoritesRepository
from core.logging import get_logger

logger = get_logger(__name__)

# Create router for search handlers
router = Router(name="search")

# Initialize repositories
listings_repo = ListingsRepository()
users_repo = UsersRepository()
favorites_repo = FavoritesRepository()

# Pagination constants
ITEMS_PER_PAGE = 10


def format_listing_card(listing, participants) -> str:
    """
    Format listing as a card with title and details including contacts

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

    # Format header: №ID #tags rooms
    header = f"№{listing.id} {tags}"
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


@router.callback_query(F.data == "search:show_all")
async def handle_show_all(callback: CallbackQuery) -> None:
    """
    Handle 'Show All' button - display search results with current intent
    """
    await callback.answer()

    # Get user's last intent
    user = users_repo.get_user_by_tg_id(callback.from_user.id)

    if not user or not user.last_intent:
        await callback.message.answer("❌ Сначала выберите категорию недвижимости")
        return

    # Perform search
    listings = listings_repo.search_listings(
        intent=user.last_intent,
        limit=ITEMS_PER_PAGE,
        offset=0
    )

    total_count = listings_repo.count_search_results(intent=user.last_intent)

    if not listings:
        await callback.message.edit_text(
            "😔 По вашему запросу ничего не найдено.\n\n"
            "Попробуйте изменить фильтры или вернитесь в главное меню."
        )
        return

    # Calculate pagination
    total_pages = (total_count + ITEMS_PER_PAGE - 1) // ITEMS_PER_PAGE
    current_page = 0

    # Send header message
    header = (
        f"🔍 <b>Результаты поиска</b>\n\n"
        f"Найдено объектов: {total_count}\n"
        f"Страница {current_page + 1} из {total_pages}\n"
    )
    await callback.message.edit_text(header)

    # Send each listing as separate message with its own keyboard
    for listing in listings:
        # Get participants for this listing
        participants = listings_repo.get_participants_by_listing(listing.id)

        card_text = format_listing_card(listing, participants)
        keyboard = get_listing_card_keyboard(listing.id)

        await callback.message.answer(
            text=card_text,
            reply_markup=keyboard
        )

    # Send pagination keyboard at the end
    pagination_kb = get_pagination_keyboard(current_page, total_pages, user.last_intent)
    await callback.message.answer(
        text="Навигация:",
        reply_markup=pagination_kb
    )


@router.callback_query(F.data.startswith("search:page:"))
async def handle_pagination(callback: CallbackQuery) -> None:
    """
    Handle pagination buttons
    Callback format: search:page:<intent>:<page_num>
    """
    await callback.answer()

    # Parse callback data
    parts = callback.data.split(":")
    intent = parts[2]
    page_num = int(parts[3])

    # Perform search
    offset = page_num * ITEMS_PER_PAGE
    listings = listings_repo.search_listings(
        intent=intent,
        limit=ITEMS_PER_PAGE,
        offset=offset
    )

    total_count = listings_repo.count_search_results(intent=intent)

    if not listings:
        await callback.answer("Нет результатов на этой странице", show_alert=True)
        return

    # Calculate pagination
    total_pages = (total_count + ITEMS_PER_PAGE - 1) // ITEMS_PER_PAGE

    # Update header message
    header = (
        f"🔍 <b>Результаты поиска</b>\n\n"
        f"Найдено объектов: {total_count}\n"
        f"Страница {page_num + 1} из {total_pages}\n"
    )
    await callback.message.edit_text(header)

    # Send each listing
    for listing in listings:
        participants = listings_repo.get_participants_by_listing(listing.id)

        card_text = format_listing_card(listing, participants)
        keyboard = get_listing_card_keyboard(listing.id)

        await callback.message.answer(
            text=card_text,
            reply_markup=keyboard
        )

    # Send pagination keyboard
    pagination_kb = get_pagination_keyboard(page_num, total_pages, intent)
    await callback.message.answer(
        text="Навигация:",
        reply_markup=pagination_kb
    )


@router.callback_query(F.data.startswith("fav:add:"))
async def handle_add_to_favorites(callback: CallbackQuery) -> None:
    """
    Handle 'Add to Favorites' button - toggle favorite status
    Callback format: fav:add:<listing_id>
    """
    listing_id = int(callback.data.split(":")[2])

    # Get user from database
    user = users_repo.get_user_by_tg_id(callback.from_user.id)
    if not user:
        await callback.answer("❌ Ошибка: пользователь не найден", show_alert=True)
        return

    # Check if already in favorites
    is_favorited = favorites_repo.is_in_favorites(user.id, listing_id)

    if is_favorited:
        # Remove from favorites
        favorites_repo.remove_from_favorites(user.id, listing_id)
        await callback.answer("❌ Удалено из избранного")
        logger.info(f"User {callback.from_user.id} removed listing #{listing_id} from favorites")
    else:
        # Add to favorites
        favorites_repo.add_to_favorites(user.id, listing_id)
        await callback.answer("⭐ Добавлено в избранное")
        logger.info(f"User {callback.from_user.id} added listing #{listing_id} to favorites")


@router.callback_query(F.data.startswith("listing:open:"))
async def handle_open_listing(callback: CallbackQuery) -> None:
    """
    Handle 'Open Listing' button - show full listing details
    Callback format: listing:open:<listing_id>
    """
    await callback.answer()

    # Parse listing_id
    listing_id = int(callback.data.split(":")[2])

    # Get listing
    listing = listings_repo.get_listing_by_id(listing_id)
    if not listing:
        await callback.answer("❌ Объявление не найдено", show_alert=True)
        return

    # Format full listing details
    details = f"<b>{listing.title}</b>\n\n"

    if listing.district:
        details += f"📍 Район: {listing.district}\n"

    if listing.rooms:
        details += f"🛏️ Комнат: {listing.rooms}\n"

    if listing.area_m2:
        details += f"📐 Площадь: {listing.area_m2} м²\n"

    if listing.price and listing.currency:
        currency_symbol = "$" if listing.currency == "USD" else "₾"
        details += f"💰 Цена: {currency_symbol}{listing.price:,.0f}\n"

    if listing.description:
        details += f"\n<b>Описание:</b>\n{listing.description}\n"

    # Get participants and add contacts
    participants = listings_repo.get_participants_by_listing(listing.id)
    if participants:
        details += f"\n"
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
                details += f"🏢 {' '.join(contact_parts)}\n"

    keyboard = get_listing_card_keyboard(listing.id)

    await callback.message.answer(
        text=details,
        reply_markup=keyboard
    )


@router.callback_query(F.data == "search:page_info")
async def handle_page_info(callback: CallbackQuery) -> None:
    """Handle page info button (just answer callback)"""
    await callback.answer()


@router.callback_query(F.data.startswith("report:"))
async def handle_report_listing(callback: CallbackQuery) -> None:
    """
    Handle 'Report' button - report inappropriate listing
    Callback format: report:<listing_id>
    """
    listing_id = int(callback.data.split(":")[1])

    # TODO: Implement full reporting functionality (store reports, admin notifications)
    await callback.answer(
        "🚩 Жалоба зарегистрирована.\n\nМодераторы проверят объявление в ближайшее время.",
        show_alert=True
    )
    logger.warning(f"User {callback.from_user.id} reported listing #{listing_id}")
