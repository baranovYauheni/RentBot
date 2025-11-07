"""
Moderation handlers for admin commands
Handles /approve command and listing moderation
"""

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message

from repositories.listings_repo import ListingsRepository
from core.config import config
from core.logging import get_logger

logger = get_logger(__name__)

# Create router for moderation handlers
router = Router(name="moderation")

# Initialize repository
listings_repo = ListingsRepository()


def is_admin(user_id: int) -> bool:
    """Check if user is an admin"""
    return user_id in config.ADMIN_IDS


@router.message(Command("approve"))
async def cmd_approve(message: Message) -> None:
    """
    Handle /approve command - approve a listing by ID
    Usage: /approve <listing_id>

    Args:
        message: Incoming message with /approve command
    """
    # Check if user is admin
    if not is_admin(message.from_user.id):
        await message.answer("❌ У вас нет прав для выполнения этой команды.")
        logger.warning(f"User {message.from_user.id} tried to use /approve without admin rights")
        return

    # Parse listing ID from command
    parts = message.text.split()
    if len(parts) != 2:
        await message.answer(
            "❌ Неверный формат команды.\n\n"
            "Использование: /approve <listing_id>\n"
            "Пример: /approve 123"
        )
        return

    try:
        listing_id = int(parts[1])
    except ValueError:
        await message.answer("❌ ID объявления должен быть числом.")
        return

    # Check if listing exists
    listing = listings_repo.get_listing_by_id(listing_id)
    if not listing:
        await message.answer(f"❌ Объявление #{listing_id} не найдено.")
        return

    # Update status to 'active'
    success = listings_repo.update_listing_status(listing_id, "active")

    if success:
        await message.answer(
            f"✅ Объявление #{listing_id} одобрено и опубликовано.\n\n"
            f"Заголовок: {listing.title}\n"
            f"Статус: active"
        )
        logger.info(f"Admin {message.from_user.id} approved listing #{listing_id}")
    else:
        await message.answer(f"❌ Не удалось обновить статус объявления #{listing_id}.")


@router.message(Command("reject"))
async def cmd_reject(message: Message) -> None:
    """
    Handle /reject command - reject a listing by ID
    Usage: /reject <listing_id>

    Args:
        message: Incoming message with /reject command
    """
    # Check if user is admin
    if not is_admin(message.from_user.id):
        await message.answer("❌ У вас нет прав для выполнения этой команды.")
        logger.warning(f"User {message.from_user.id} tried to use /reject without admin rights")
        return

    # Parse listing ID from command
    parts = message.text.split()
    if len(parts) != 2:
        await message.answer(
            "❌ Неверный формат команды.\n\n"
            "Использование: /reject <listing_id>\n"
            "Пример: /reject 123"
        )
        return

    try:
        listing_id = int(parts[1])
    except ValueError:
        await message.answer("❌ ID объявления должен быть числом.")
        return

    # Check if listing exists
    listing = listings_repo.get_listing_by_id(listing_id)
    if not listing:
        await message.answer(f"❌ Объявление #{listing_id} не найдено.")
        return

    # Update status to 'archived' (rejected)
    success = listings_repo.update_listing_status(listing_id, "archived")

    if success:
        await message.answer(
            f"🚫 Объявление #{listing_id} отклонено и архивировано.\n\n"
            f"Заголовок: {listing.title}\n"
            f"Статус: archived"
        )
        logger.info(f"Admin {message.from_user.id} rejected listing #{listing_id}")
    else:
        await message.answer(f"❌ Не удалось обновить статус объявления #{listing_id}.")
