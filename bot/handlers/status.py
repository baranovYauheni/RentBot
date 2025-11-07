"""
Status management handlers for listings (rented/sold/archive)
"""

from aiogram import Router, F
from aiogram.types import CallbackQuery

from bot.keyboards.status import get_status_management_keyboard
from bot.keyboards.search_results import get_listing_card_keyboard
from repositories.listings_repo import ListingsRepository, UsersRepository
from core.config import config
from core.logging import get_logger

logger = get_logger(__name__)

# Create router for status management
router = Router(name="status")

# Initialize repositories
listings_repo = ListingsRepository()
users_repo = UsersRepository()

# Admin telegram IDs (can be moved to config later)
ADMIN_IDS = config.ADMIN_TG_IDS if hasattr(config, 'ADMIN_TG_IDS') else []


def is_admin(tg_id: int) -> bool:
    """Check if user is admin"""
    return tg_id in ADMIN_IDS


@router.callback_query(F.data.startswith("listing:manage:"))
async def show_status_management(callback: CallbackQuery) -> None:
    """Show status management menu (only for participants and admins)"""
    await callback.answer()

    # Extract listing_id from callback data
    listing_id = int(callback.data.split(":")[-1])

    # Get user from database
    user = users_repo.get_user_by_tg_id(callback.from_user.id)
    if not user:
        await callback.message.answer("❌ Ошибка: пользователь не найден")
        return

    # Check if user is participant or admin
    is_participant = listings_repo.is_user_participant(listing_id, user.id)
    is_user_admin = is_admin(callback.from_user.id)

    if not is_participant and not is_user_admin:
        await callback.answer("❌ Доступ запрещен. Только участники и администраторы могут управлять объявлением.", show_alert=True)
        return

    # Get listing info
    listing = listings_repo.get_listing_by_id(listing_id)
    if not listing:
        await callback.message.answer("❌ Объявление не найдено")
        return

    # Show management menu
    management_text = (
        f"<b>Управление объявлением #{listing_id}</b>\n\n"
        f"Заголовок: {listing.title}\n"
        f"Текущий статус: <b>{_format_status(listing.status)}</b>\n\n"
        f"Выберите действие:"
    )

    await callback.message.edit_text(
        text=management_text,
        reply_markup=get_status_management_keyboard(listing_id)
    )


@router.callback_query(F.data.startswith("listing:mark_rented:"))
async def mark_as_rented(callback: CallbackQuery) -> None:
    """Mark listing as rented"""
    await callback.answer()

    listing_id = int(callback.data.split(":")[-1])

    # Check permissions
    user = users_repo.get_user_by_tg_id(callback.from_user.id)
    if not user:
        await callback.message.answer("❌ Ошибка: пользователь не найден")
        return

    is_participant = listings_repo.is_user_participant(listing_id, user.id)
    is_user_admin = is_admin(callback.from_user.id)

    if not is_participant and not is_user_admin:
        await callback.answer("❌ Доступ запрещен", show_alert=True)
        return

    # Update status
    success = listings_repo.update_listing_status(listing_id, 'rented')

    if success:
        await callback.message.edit_text(
            f"✅ Объявление #{listing_id} помечено как <b>СДАНО</b>\n\n"
            f"Объявление больше не будет отображаться в поиске.",
            reply_markup=get_listing_card_keyboard(listing_id)
        )
        logger.info(f"Listing #{listing_id} marked as rented by user {user.id}")
    else:
        await callback.message.answer("❌ Ошибка при обновлении статуса")


@router.callback_query(F.data.startswith("listing:mark_sold:"))
async def mark_as_sold(callback: CallbackQuery) -> None:
    """Mark listing as sold"""
    await callback.answer()

    listing_id = int(callback.data.split(":")[-1])

    # Check permissions
    user = users_repo.get_user_by_tg_id(callback.from_user.id)
    if not user:
        await callback.message.answer("❌ Ошибка: пользователь не найден")
        return

    is_participant = listings_repo.is_user_participant(listing_id, user.id)
    is_user_admin = is_admin(callback.from_user.id)

    if not is_participant and not is_user_admin:
        await callback.answer("❌ Доступ запрещен", show_alert=True)
        return

    # Update status
    success = listings_repo.update_listing_status(listing_id, 'sold')

    if success:
        await callback.message.edit_text(
            f"✅ Объявление #{listing_id} помечено как <b>ПРОДАНО</b>\n\n"
            f"Объявление больше не будет отображаться в поиске.",
            reply_markup=get_listing_card_keyboard(listing_id)
        )
        logger.info(f"Listing #{listing_id} marked as sold by user {user.id}")
    else:
        await callback.message.answer("❌ Ошибка при обновлении статуса")


@router.callback_query(F.data.startswith("listing:archive:"))
async def archive_listing(callback: CallbackQuery) -> None:
    """Archive listing"""
    await callback.answer()

    listing_id = int(callback.data.split(":")[-1])

    # Check permissions
    user = users_repo.get_user_by_tg_id(callback.from_user.id)
    if not user:
        await callback.message.answer("❌ Ошибка: пользователь не найден")
        return

    is_participant = listings_repo.is_user_participant(listing_id, user.id)
    is_user_admin = is_admin(callback.from_user.id)

    if not is_participant and not is_user_admin:
        await callback.answer("❌ Доступ запрещен", show_alert=True)
        return

    # Update status
    success = listings_repo.update_listing_status(listing_id, 'archived')

    if success:
        await callback.message.edit_text(
            f"✅ Объявление #{listing_id} <b>архивировано</b>\n\n"
            f"Объявление больше не будет отображаться в поиске.",
            reply_markup=get_listing_card_keyboard(listing_id)
        )
        logger.info(f"Listing #{listing_id} archived by user {user.id}")
    else:
        await callback.message.answer("❌ Ошибка при обновлении статуса")


@router.callback_query(F.data.startswith("listing:back:"))
async def back_to_listing(callback: CallbackQuery) -> None:
    """Go back to listing card"""
    await callback.answer()

    listing_id = int(callback.data.split(":")[-1])

    # Get listing
    listing = listings_repo.get_listing_by_id(listing_id)
    if not listing:
        await callback.message.answer("❌ Объявление не найдено")
        return

    # Get participants
    participants = listings_repo.get_participants_by_listing(listing_id)

    # Format card
    card_text = _format_listing_card(listing, participants)

    await callback.message.edit_text(
        text=card_text,
        reply_markup=get_listing_card_keyboard(listing_id)
    )


def _format_status(status: str) -> str:
    """Format status for display"""
    status_map = {
        'active': '🟢 Активное',
        'rented': '🟩 Сдано',
        'sold': '🟥 Продано',
        'archived': '🗄️ Архив'
    }
    return status_map.get(status, status)


def _format_listing_card(listing, participants) -> str:
    """
    Format listing as a card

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
