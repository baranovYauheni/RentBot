"""
Search handlers for property listings
Handles search results display, pagination, contacts, and favorites
"""

from aiogram import Router, F
from aiogram.types import CallbackQuery

from bot.keyboards.search_results import get_listing_card_keyboard, get_pagination_keyboard
from repositories.listings_repo import ListingsRepository, UsersRepository
from core.logging import get_logger

logger = get_logger(__name__)

# Create router for search handlers
router = Router(name="search")

# Initialize repositories
listings_repo = ListingsRepository()
users_repo = UsersRepository()

# Pagination constants
ITEMS_PER_PAGE = 10


def format_listing_card(listing, participants_count: int) -> str:
    """
    Format listing as a card with title and details

    Args:
        listing: Listing object
        participants_count: Number of participants

    Returns:
        Formatted card text
    """
    # Format title: "2-комн • Old Boulevard • $650"
    title_parts = []

    if listing.rooms:
        title_parts.append(f"{listing.rooms}-комн")

    if listing.district:
        title_parts.append(listing.district)

    if listing.price and listing.currency:
        currency_symbol = "$" if listing.currency == "USD" else "₾"
        title_parts.append(f"{currency_symbol}{listing.price:,.0f}")

    title = " • ".join(title_parts)

    # Build card text
    card = f"<b>{title}</b>\n\n"

    if listing.area_m2:
        card += f"📐 Площадь: {listing.area_m2} м²\n"

    if listing.description:
        # Truncate description to 200 chars
        desc = listing.description[:200]
        if len(listing.description) > 200:
            desc += "..."
        card += f"\n{desc}\n"

    card += f"\n👥 Доступно риелторов: {participants_count}"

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
        # Count participants for this listing
        participants = listings_repo.get_participants_by_listing(listing.id)
        participants_count = len(participants)

        card_text = format_listing_card(listing, participants_count)
        keyboard = get_listing_card_keyboard(listing.id, participants_count)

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
        participants_count = len(participants)

        card_text = format_listing_card(listing, participants_count)
        keyboard = get_listing_card_keyboard(listing.id, participants_count)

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


@router.callback_query(F.data.startswith("listing:contacts:"))
async def handle_listing_contacts(callback: CallbackQuery) -> None:
    """
    Handle 'Contacts' button - show all realtors for this listing
    Callback format: listing:contacts:<listing_id>
    """
    await callback.answer()

    # Parse listing_id
    listing_id = int(callback.data.split(":")[2])

    # Get listing
    listing = listings_repo.get_listing_by_id(listing_id)
    if not listing:
        await callback.answer("❌ Объявление не найдено", show_alert=True)
        return

    # Get participants
    participants = listings_repo.get_participants_by_listing(listing_id)

    if not participants:
        await callback.answer("❌ Нет доступных контактов", show_alert=True)
        return

    # Format contacts message
    contacts_text = f"👥 <b>Контакты риелторов</b>\n\n"
    contacts_text += f"<b>{listing.title}</b>\n\n"

    for idx, (participant, user) in enumerate(participants, 1):
        contacts_text += f"<b>{idx}. Риелтор</b>\n"

        if user.username:
            contacts_text += f"   Telegram: @{user.username}\n"

        if user.phone:
            contacts_text += f"   📞 Телефон: {user.phone}\n"

        if participant.role and participant.role != "agent":
            contacts_text += f"   Роль: {participant.role}\n"

        contacts_text += "\n"

    await callback.message.answer(contacts_text)


@router.callback_query(F.data.startswith("fav:add:"))
async def handle_add_to_favorites(callback: CallbackQuery) -> None:
    """
    Handle 'Add to Favorites' button (stub implementation)
    Callback format: fav:add:<listing_id>
    """
    listing_id = int(callback.data.split(":")[2])

    # TODO: Implement favorites functionality in a future step
    await callback.answer(
        "⭐ Функция добавления в избранное будет реализована в следующих версиях",
        show_alert=True
    )
    logger.info(f"User {callback.from_user.id} tried to add listing #{listing_id} to favorites")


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

    # Get participants count
    participants = listings_repo.get_participants_by_listing(listing.id)
    participants_count = len(participants)

    keyboard = get_listing_card_keyboard(listing.id, participants_count)

    await callback.message.answer(
        text=details,
        reply_markup=keyboard
    )


@router.callback_query(F.data == "search:page_info")
async def handle_page_info(callback: CallbackQuery) -> None:
    """Handle page info button (just answer callback)"""
    await callback.answer()
