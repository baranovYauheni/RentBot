"""
Batumi Realty Bot - Main Entry Point
Telegram bot for real estate market in Batumi (rental/sale of residential and commercial property)
"""

import sys
import asyncio

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from core.config import config
from core.logging import setup_logging, get_logger
from bot.handlers import start, intents, search, moderation, posting, status, commands

# Initialize logger
logger = get_logger(__name__)


async def main() -> None:
    """
    Main entry point for the bot.
    Initializes bot, dispatcher, and starts polling.
    """
    # Setup logging
    setup_logging(level="INFO")

    logger.info(f"Starting {config.BOT_NAME} v{config.BOT_VERSION}")
    logger.info(f"City: {config.CITY}")
    logger.info(f"Default language: {config.DEFAULT_LANGUAGE}")

    # Validate configuration
    try:
        config.validate()
        logger.info("Configuration validated successfully")
    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        sys.exit(1)

    # Initialize bot with default parse mode as HTML
    bot = Bot(
        token=config.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )

    # Initialize FSM storage
    storage = MemoryStorage()

    # Initialize dispatcher with storage
    dp = Dispatcher(storage=storage)

    # Register routers
    dp.include_router(start.router)
    dp.include_router(commands.router)
    dp.include_router(intents.router)
    dp.include_router(search.router)
    dp.include_router(moderation.router)
    dp.include_router(posting.router)
    dp.include_router(status.router)
    logger.info("Handlers registered successfully")

    # Start polling
    logger.info("Bot is starting polling...")
    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    except Exception as e:
        logger.error(f"Error during polling: {e}", exc_info=True)
        raise
    finally:
        await bot.session.close()
        logger.info("Bot stopped")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot stopped by user (Ctrl+C)")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)
