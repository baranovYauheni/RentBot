"""
Reminder callback handlers
Handles user responses to listing status reminder messages
"""

from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.filters import Command
from aiogram.types import Message

try:
    from repositories.listings_repo import ListingsRepository, UsersRepository
    from core.config import config
    from core.logging import get_logger
except ImportError:
    import logging
    def get_logger(name):
        return logging.getLogger(name)
    ListingsRepository = None
    UsersRepository = None
    class config:
        ADMIN_TG_IDS = []

logger = get_logger(__name__)

# Create router for reminder handlers
router = Router(name="reminders")

# Initialize repositories
listings_repo = ListingsRepository() if ListingsRepository else None
users_repo = UsersRepository() if UsersRepository else None

# Admin IDs for /remind_now command
ADMIN_IDS = config.ADMIN_TG_IDS if hasattr(config, 'ADMIN_TG_IDS') else []


def is_admin(tg_id: int) -> bool:
    """Check if user is admin"""
    return tg_id in ADMIN_IDS


@router.callback_query(F.data.startswith("reminder:still_active:"))
async def callback_still_active(callback: CallbackQuery) -> None:
    """
    Handle 'Still Active' button click
    Updates last_checked_at to current time
    """
    await callback.answer()

    if not listings_repo or not users_repo:
        await callback.message.edit_text("❌ Ошибка: репозитории недоступны")
        return

    # Extract listing_id from callback data
    listing_id = int(callback.data.split(":")[-1])

    # Get user
    user = users_repo.get_user_by_tg_id(callback.from_user.id)
    if not user:
        await callback.message.edit_text("❌ Ошибка: пользователь не найден")
        return

    # Check if user is participant
    is_participant = listings_repo.is_user_participant(listing_id, user.id)
    if not is_participant:
        await callback.answer("❌ Доступ запрещен", show_alert=True)
        return

    # Update last_checked_at
    success = listings_repo.update_last_checked(listing_id)

    if success:
        await callback.message.edit_text(
            f"✅ <b>Статус обновлен</b>\n\n"
            f"Объявление №{listing_id} отмечено как актуальное.\n"
            f"Следующее напоминание будет через 30 дней."
        )
        logger.info(f"Listing #{listing_id} marked as still active by user {user.id}")
    else:
        await callback.message.edit_text("❌ Ошибка при обновлении статуса")


@router.callback_query(F.data.startswith("reminder:mark_rented:"))
async def callback_mark_rented(callback: CallbackQuery) -> None:
    """
    Handle 'Mark as Rented' button click
    Changes listing status to 'rented'
    """
    await callback.answer()

    if not listings_repo or not users_repo:
        await callback.message.edit_text("❌ Ошибка: репозитории недоступны")
        return

    listing_id = int(callback.data.split(":")[-1])

    user = users_repo.get_user_by_tg_id(callback.from_user.id)
    if not user:
        await callback.message.edit_text("❌ Ошибка: пользователь не найден")
        return

    is_participant = listings_repo.is_user_participant(listing_id, user.id)
    if not is_participant:
        await callback.answer("❌ Доступ запрещен", show_alert=True)
        return

    # Update status to 'rented'
    success = listings_repo.update_listing_status(listing_id, 'rented')

    if success:
        await callback.message.edit_text(
            f"✅ <b>Статус обновлен</b>\n\n"
            f"Объявление №{listing_id} помечено как <b>СДАНО</b>\n\n"
            f"Объявление больше не будет отображаться в поиске."
        )
        logger.info(f"Listing #{listing_id} marked as rented by user {user.id} via reminder")
    else:
        await callback.message.edit_text("❌ Ошибка при обновлении статуса")


@router.callback_query(F.data.startswith("reminder:mark_sold:"))
async def callback_mark_sold(callback: CallbackQuery) -> None:
    """
    Handle 'Mark as Sold' button click
    Changes listing status to 'sold'
    """
    await callback.answer()

    if not listings_repo or not users_repo:
        await callback.message.edit_text("❌ Ошибка: репозитории недоступны")
        return

    listing_id = int(callback.data.split(":")[-1])

    user = users_repo.get_user_by_tg_id(callback.from_user.id)
    if not user:
        await callback.message.edit_text("❌ Ошибка: пользователь не найден")
        return

    is_participant = listings_repo.is_user_participant(listing_id, user.id)
    if not is_participant:
        await callback.answer("❌ Доступ запрещен", show_alert=True)
        return

    # Update status to 'sold'
    success = listings_repo.update_listing_status(listing_id, 'sold')

    if success:
        await callback.message.edit_text(
            f"✅ <b>Статус обновлен</b>\n\n"
            f"Объявление №{listing_id} помечено как <b>ПРОДАНО</b>\n\n"
            f"Объявление больше не будет отображаться в поиске."
        )
        logger.info(f"Listing #{listing_id} marked as sold by user {user.id} via reminder")
    else:
        await callback.message.edit_text("❌ Ошибка при обновлении статуса")


@router.callback_query(F.data == "reminder:mute")
async def callback_mute_reminders(callback: CallbackQuery) -> None:
    """
    Handle 'Mute Reminders' button click
    Sets user's mute_reminders flag to True
    """
    await callback.answer()

    if not users_repo:
        await callback.message.edit_text("❌ Ошибка: репозитории недоступны")
        return

    user = users_repo.get_user_by_tg_id(callback.from_user.id)
    if not user:
        await callback.message.edit_text("❌ Ошибка: пользователь не найден")
        return

    # Mute reminders for this user
    success = users_repo.set_mute_reminders(callback.from_user.id, True)

    if success:
        await callback.message.edit_text(
            "🔕 <b>Напоминания отключены</b>\n\n"
            "Вы больше не будете получать напоминания об актуализации объявлений.\n\n"
            "Для включения напоминаний используйте команду /unmute_reminders"
        )
        logger.info(f"User {user.id} muted reminders")
    else:
        await callback.message.edit_text("❌ Ошибка при отключении напоминаний")


@router.message(Command("mute_reminders"))
async def cmd_mute_reminders(message: Message) -> None:
    """
    Handle /mute_reminders command
    Disables reminder notifications for the user
    """
    if not users_repo:
        await message.answer("❌ Ошибка: репозитории недоступны")
        return

    user = users_repo.get_user_by_tg_id(message.from_user.id)
    if not user:
        await message.answer("❌ Ошибка: пользователь не найден")
        return

    success = users_repo.set_mute_reminders(message.from_user.id, True)

    if success:
        await message.answer(
            "🔕 <b>Напоминания отключены</b>\n\n"
            "Вы больше не будете получать напоминания об актуализации объявлений.\n\n"
            "Для включения напоминаний используйте команду /unmute_reminders"
        )
        logger.info(f"User {message.from_user.id} muted reminders via command")
    else:
        await message.answer("❌ Ошибка при отключении напоминаний")


@router.message(Command("unmute_reminders"))
async def cmd_unmute_reminders(message: Message) -> None:
    """
    Handle /unmute_reminders command
    Enables reminder notifications for the user
    """
    if not users_repo:
        await message.answer("❌ Ошибка: репозитории недоступны")
        return

    user = users_repo.get_user_by_tg_id(message.from_user.id)
    if not user:
        await message.answer("❌ Ошибка: пользователь не найден")
        return

    success = users_repo.set_mute_reminders(message.from_user.id, False)

    if success:
        await message.answer(
            "🔔 <b>Напоминания включены</b>\n\n"
            "Вы снова будете получать напоминания об актуализации объявлений.\n\n"
            "Для отключения напоминаний используйте команду /mute_reminders"
        )
        logger.info(f"User {message.from_user.id} unmuted reminders")
    else:
        await message.answer("❌ Ошибка при включении напоминаний")


@router.message(Command("remind_now"))
async def cmd_remind_now(message: Message) -> None:
    """
    Handle /remind_now command (admin only)
    Manually triggers the reminder check job
    """
    # Check if user is admin
    if not is_admin(message.from_user.id):
        await message.answer(
            "❌ Доступ запрещен. Эта команда доступна только администраторам."
        )
        logger.warning(f"User {message.from_user.id} attempted to use /remind_now without permissions")
        return

    await message.answer(
        "⏳ Запускаю проверку напоминаний...\n\n"
        "Это может занять несколько минут."
    )

    try:
        # Get the scheduler instance from bot data
        scheduler = message.bot.get("reminder_scheduler")

        if scheduler:
            await scheduler.send_manual_reminders()
            await message.answer(
                "✅ <b>Проверка завершена</b>\n\n"
                "Напоминания отправлены всем участникам с неакту

альными объявлениями."
            )
            logger.info(f"Admin {message.from_user.id} triggered manual reminder check")
        else:
            await message.answer(
                "❌ Ошибка: планировщик напоминаний не инициализирован"
            )
            logger.error("Reminder scheduler not found in bot data")

    except Exception as e:
        await message.answer(
            "❌ Ошибка при выполнении проверки напоминаний"
        )
        logger.error(f"Error during manual reminder check: {e}", exc_info=True)
