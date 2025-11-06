"""
Configuration module for Batumi Realty Bot
Loads environment variables and provides configuration settings
"""

import os
from typing import List
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Application configuration loaded from environment variables"""

    # Telegram Bot Token
    BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")

    # Admin User IDs (comma-separated in .env)
    ADMIN_IDS: List[int] = [
        int(admin_id.strip())
        for admin_id in os.getenv("ADMIN_IDS", "").split(",")
        if admin_id.strip().isdigit()
    ]

    # Database URL
    DB_URL: str = os.getenv("DB_URL", "sqlite:///./data/realty.db")

    # City
    CITY: str = os.getenv("CITY", "Batumi")

    # Default Language
    DEFAULT_LANGUAGE: str = os.getenv("DEFAULT_LANGUAGE", "ru")

    # Bot information
    BOT_NAME: str = "Batumi Realty Bot"
    BOT_VERSION: str = "0.1.0"

    @classmethod
    def validate(cls) -> bool:
        """
        Validate that required configuration is present

        Returns:
            bool: True if configuration is valid, raises ValueError otherwise
        """
        if not cls.BOT_TOKEN:
            raise ValueError("BOT_TOKEN environment variable is required")

        if not cls.ADMIN_IDS:
            raise ValueError("ADMIN_IDS environment variable must contain at least one valid ID")

        return True


# Singleton instance
config = Config()
