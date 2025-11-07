"""
i18n (internationalization) utility for multi-language support
Provides translation functions for the bot
"""

import json
from pathlib import Path
from typing import Dict, Any, Optional

from core.logging import get_logger

logger = get_logger(__name__)

# Cache for loaded translations
_translations_cache: Dict[str, Dict[str, Any]] = {}

# Path to i18n directory
I18N_DIR = Path(__file__).parent.parent / "i18n"

# Supported languages
SUPPORTED_LANGUAGES = ["ru", "en"]
DEFAULT_LANGUAGE = "ru"


def load_translations(language: str) -> Dict[str, Any]:
    """
    Load translations for a specific language

    Args:
        language: Language code (e.g., 'ru', 'en')

    Returns:
        Dictionary with translations
    """
    # Return from cache if already loaded
    if language in _translations_cache:
        return _translations_cache[language]

    # Fallback to default language if not supported
    if language not in SUPPORTED_LANGUAGES:
        logger.warning(f"Language '{language}' not supported, falling back to '{DEFAULT_LANGUAGE}'")
        language = DEFAULT_LANGUAGE

    # Load translations from JSON file
    translation_file = I18N_DIR / f"{language}.json"

    try:
        with open(translation_file, "r", encoding="utf-8") as f:
            translations = json.load(f)
            _translations_cache[language] = translations
            logger.info(f"Loaded translations for language: {language}")
            return translations
    except FileNotFoundError:
        logger.error(f"Translation file not found: {translation_file}")
        # Try to load default language
        if language != DEFAULT_LANGUAGE:
            return load_translations(DEFAULT_LANGUAGE)
        return {}
    except json.JSONDecodeError as e:
        logger.error(f"Error parsing translation file {translation_file}: {e}")
        return {}


def get_text(language: str, key: str, **kwargs) -> str:
    """
    Get translated text by key with parameter substitution

    Args:
        language: Language code (e.g., 'ru', 'en')
        key: Translation key in dot notation (e.g., 'welcome.title')
        **kwargs: Parameters to substitute in the text (e.g., bot_name='MyBot')

    Returns:
        Translated text with substituted parameters

    Examples:
        get_text('ru', 'welcome.title', bot_name='Batumi Bot')
        get_text('en', 'search.found', count=42)
    """
    translations = load_translations(language)

    # Navigate through nested dictionary using dot notation
    keys = key.split('.')
    value = translations

    try:
        for k in keys:
            value = value[k]
    except (KeyError, TypeError):
        logger.error(f"Translation key not found: {key} for language: {language}")
        return f"[Missing: {key}]"

    # Substitute parameters if provided
    if kwargs:
        try:
            value = value.format(**kwargs)
        except KeyError as e:
            logger.error(f"Missing parameter for translation '{key}': {e}")

    return value


def get_user_language(user_language: Optional[str]) -> str:
    """
    Get user's language or default

    Args:
        user_language: User's preferred language from database

    Returns:
        Valid language code
    """
    if user_language and user_language in SUPPORTED_LANGUAGES:
        return user_language
    return DEFAULT_LANGUAGE


def format_language_name(language: str) -> str:
    """
    Get human-readable language name

    Args:
        language: Language code

    Returns:
        Language name
    """
    language_names = {
        "ru": "Русский",
        "en": "English"
    }
    return language_names.get(language, language)
