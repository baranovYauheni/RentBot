"""
Batumi Realty Bot - Main Entry Point
Telegram bot for real estate market in Batumi (rental/sale of residential and commercial property)
"""

import sys
import logging


def main() -> None:
    """
    Main entry point for the bot.
    This is a safe stub that prevents crashes during initial setup.
    """
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    logger = logging.getLogger(__name__)
    logger.info("Batumi Realty Bot - Starting...")
    logger.info("Bot initialization in progress (stub mode)")
    logger.warning("This is a development stub. Full bot functionality will be implemented in Step 1.")

    # TODO: Step 1 - Initialize bot, load config, start polling

    logger.info("Stub execution completed successfully")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nBot stopped by user")
        sys.exit(0)
    except Exception as e:
        logging.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)
