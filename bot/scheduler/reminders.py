"""
Reminder scheduler for listing status updates
Sends periodic reminders to participants to check if their listings are still active
"""

import asyncio
from datetime import datetime, timedelta
from typing import Optional

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from aiogram import Bot
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

try:
    from repositories.listings_repo import ListingsRepository, UsersRepository
    from core.logging import get_logger
except ImportError:
    # Fallback for when modules are not yet available
    import logging
    def get_logger(name):
        return logging.getLogger(name)
    ListingsRepository = None
    UsersRepository = None

logger = get_logger(__name__)

# Configuration
REMINDER_INTERVAL_DAYS = 30  # Send reminder if listing not checked in 30 days
MIN_REMINDER_INTERVAL_DAYS = 7  # Don't send reminders more often than every 7 days


class ReminderScheduler:
    """Scheduler for sending listing status reminders"""

    def __init__(self, bot: Bot):
        """
        Initialize reminder scheduler

        Args:
            bot: Bot instance for sending messages
        """
        self.bot = bot
        self.scheduler = AsyncIOScheduler()
        self.listings_repo = ListingsRepository() if ListingsRepository else None
        self.users_repo = UsersRepository() if UsersRepository else None

    def start(self):
        """Start the scheduler"""
        # Schedule daily reminder check at 10:00 AM
        self.scheduler.add_job(
            self.send_daily_reminders,
            trigger=CronTrigger(hour=10, minute=0),
            id='daily_reminders',
            name='Send daily listing reminders',
            replace_existing=True
        )

        self.scheduler.start()
        logger.info("Reminder scheduler started")

    def shutdown(self):
        """Shutdown the scheduler"""
        self.scheduler.shutdown()
        logger.info("Reminder scheduler stopped")

    async def send_daily_reminders(self):
        """
        Daily job to send reminders for listings that need status update

        Criteria:
        - Listing status is 'active'
        - (last_checked_at IS NULL AND created_at < NOW() - 30 days)
           OR (last_checked_at < NOW() - 30 days)
        - User has not muted reminders
        - Last reminder sent > 7 days ago (anti-spam)
        """
        if not self.listings_repo or not self.users_repo:
            logger.warning("Repositories not available, skipping reminders")
            return

        logger.info("Starting daily reminder check...")

        try:
            # Get listings that need reminder
            listings_to_remind = self.listings_repo.get_listings_needing_reminder(
                days_threshold=REMINDER_INTERVAL_DAYS
            )

            logger.info(f"Found {len(listings_to_remind)} listings needing reminders")

            for listing in listings_to_remind:
                # Get participants for this listing
                participants = self.listings_repo.get_participants_by_listing(listing.id)

                for participant, user in participants:
                    # Skip if user has muted reminders
                    if user.mute_reminders:
                        logger.debug(f"Skipping reminder for user {user.id} (muted)")
                        continue

                    # Check if we sent a reminder recently (anti-spam)
                    last_reminder = self.listings_repo.get_last_reminder_sent(
                        listing.id,
                        user.id
                    )

                    if last_reminder:
                        days_since_reminder = (datetime.now() - last_reminder).days
                        if days_since_reminder < MIN_REMINDER_INTERVAL_DAYS:
                            logger.debug(
                                f"Skipping reminder for listing {listing.id}, "
                                f"user {user.id} (sent {days_since_reminder} days ago)"
                            )
                            continue

                    # Send reminder
                    await self.send_reminder(listing, user)

                    # Record reminder sent
                    self.listings_repo.record_reminder_sent(listing.id, user.id)

            logger.info("Daily reminder check completed")

        except Exception as e:
            logger.error(f"Error during reminder check: {e}", exc_info=True)

    async def send_reminder(self, listing, user):
        """
        Send reminder message to user about a specific listing

        Args:
            listing: Listing object
            user: User object
        """
        try:
            # Calculate days since last check
            if listing.last_checked_at:
                days_old = (datetime.now() - listing.last_checked_at).days
                time_text = f"{days_old} дней назад"
            else:
                days_old = (datetime.now() - listing.created_at).days
                time_text = f"{days_old} дней назад (не проверялось)"

            # Format message
            message_text = (
                f"📋 <b>Напоминание об актуализации</b>\n\n"
                f"Объявление №{listing.id}\n"
                f"{listing.title or 'Без названия'}\n\n"
                f"Последняя проверка: {time_text}\n\n"
                f"Пожалуйста, обновите статус вашего объявления:"
            )

            # Create keyboard with action buttons
            keyboard = get_reminder_keyboard(listing.id)

            # Send message
            await self.bot.send_message(
                chat_id=user.tg_id,
                text=message_text,
                reply_markup=keyboard
            )

            logger.info(f"Sent reminder for listing {listing.id} to user {user.id}")

        except Exception as e:
            logger.error(
                f"Failed to send reminder for listing {listing.id} "
                f"to user {user.id}: {e}"
            )

    async def send_manual_reminders(self):
        """
        Manually trigger reminder check (for admin command)
        Same as daily reminders but can be triggered on demand
        """
        logger.info("Manual reminder check triggered")
        await self.send_daily_reminders()


def get_reminder_keyboard(listing_id: int) -> InlineKeyboardMarkup:
    """
    Create keyboard for reminder message with action buttons

    Args:
        listing_id: Listing ID

    Returns:
        InlineKeyboardMarkup with action buttons
    """
    buttons = [
        [
            InlineKeyboardButton(
                text="✅ Актуален",
                callback_data=f"reminder:still_active:{listing_id}"
            )
        ],
        [
            InlineKeyboardButton(
                text="🟩 Сдано",
                callback_data=f"reminder:mark_rented:{listing_id}"
            )
        ],
        [
            InlineKeyboardButton(
                text="🟥 Продано",
                callback_data=f"reminder:mark_sold:{listing_id}"
            )
        ],
        [
            InlineKeyboardButton(
                text="🔕 Отключить напоминания",
                callback_data="reminder:mute"
            )
        ]
    ]

    return InlineKeyboardMarkup(inline_keyboard=buttons)
