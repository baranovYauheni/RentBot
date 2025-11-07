"""
Bot commands handlers: /lang, /help, /stats
Provides language switching, help information, and statistics
"""

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

from bot.utils.i18n import get_text, get_user_language, format_language_name, SUPPORTED_LANGUAGES
from repositories.listings_repo import ListingsRepository, UsersRepository
from core.config import config
from core.logging import get_logger

logger = get_logger(__name__)

# Create router for command handlers
router = Router(name="commands")

# Initialize repositories
listings_repo = ListingsRepository()
users_repo = UsersRepository()

# Admin telegram IDs
ADMIN_IDS = config.ADMIN_TG_IDS if hasattr(config, 'ADMIN_TG_IDS') else []


def is_admin(tg_id: int) -> bool:
    """Check if user is admin"""
    return tg_id in ADMIN_IDS


@router.message(Command("lang"))
async def cmd_lang(message: Message) -> None:
    """
    Handle /lang command - show language selection menu

    Args:
        message: Incoming message with /lang command
    """
    user = users_repo.get_user_by_tg_id(message.from_user.id)
    if not user:
        await message.answer("❌ User not found. Please use /start first.")
        return

    user_lang = get_user_language(user.language)

    # Get translated text
    title = get_text(user_lang, 'language.title')
    current = get_text(user_lang, 'language.current', language=format_language_name(user_lang))
    choose = get_text(user_lang, 'language.choose')

    text = f"{title}\n\n{current}\n\n{choose}"

    # Create language selection keyboard
    keyboard = get_language_keyboard()

    await message.answer(text, reply_markup=keyboard)
    logger.info(f"User {message.from_user.id} opened language menu")


@router.callback_query(F.data.startswith("lang:set:"))
async def callback_set_language(callback: CallbackQuery) -> None:
    """Handle language selection callback"""
    await callback.answer()

    # Extract language code from callback data
    language = callback.data.split(":")[-1]

    if language not in SUPPORTED_LANGUAGES:
        await callback.message.answer("❌ Invalid language")
        return

    # Update user language in database
    users_repo.update_user_language(callback.from_user.id, language)

    # Get confirmation text in new language
    changed_text = get_text(language, 'language.changed', language=format_language_name(language))

    await callback.message.edit_text(changed_text)
    logger.info(f"User {callback.from_user.id} changed language to: {language}")


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    """
    Handle /help command - show help information

    Args:
        message: Incoming message with /help command
    """
    user = users_repo.get_user_by_tg_id(message.from_user.id)
    user_lang = get_user_language(user.language if user else None)

    # Get translated help text
    title = get_text(user_lang, 'help.title')
    description = get_text(user_lang, 'help.description', city=config.CITY)
    features = get_text(user_lang, 'help.features')
    feature_rent = get_text(user_lang, 'help.feature_rent')
    feature_commercial = get_text(user_lang, 'help.feature_commercial')
    feature_post = get_text(user_lang, 'help.feature_post')
    feature_favorites = get_text(user_lang, 'help.feature_favorites')
    commands = get_text(user_lang, 'help.commands')
    cmd_start = get_text(user_lang, 'help.cmd_start')
    cmd_help = get_text(user_lang, 'help.cmd_help')
    cmd_lang = get_text(user_lang, 'help.cmd_lang')
    back_to_menu = get_text(user_lang, 'help.back_to_menu')

    help_text = (
        f"{title}\n\n"
        f"{description}\n\n"
        f"{features}\n"
        f"{feature_rent}\n"
        f"{feature_commercial}\n"
        f"{feature_post}\n"
        f"{feature_favorites}"
        f"{commands}\n"
        f"{cmd_start}\n"
        f"{cmd_help}\n"
        f"{cmd_lang}"
        f"{back_to_menu}"
    )

    await message.answer(help_text)
    logger.info(f"User {message.from_user.id} requested help")


@router.message(Command("stats"))
async def cmd_stats(message: Message) -> None:
    """
    Handle /stats command - show bot statistics (admins only)

    Args:
        message: Incoming message with /stats command
    """
    # Check if user is admin
    if not is_admin(message.from_user.id):
        user = users_repo.get_user_by_tg_id(message.from_user.id)
        user_lang = get_user_language(user.language if user else None)
        access_denied = get_text(user_lang, 'stats.access_denied')
        await message.answer(access_denied)
        logger.warning(f"User {message.from_user.id} attempted to access /stats without permissions")
        return

    user = users_repo.get_user_by_tg_id(message.from_user.id)
    user_lang = get_user_language(user.language if user else None)

    # Get statistics
    total_listings = listings_repo.count_listings()
    active_listings = count_active_listings()
    total_users = users_repo.count_users()

    # Get translated text
    title = get_text(user_lang, 'stats.title')
    active_text = get_text(user_lang, 'stats.active_listings', count=active_listings)
    total_listings_text = get_text(user_lang, 'stats.total_listings', count=total_listings)
    users_text = get_text(user_lang, 'stats.total_users', count=total_users)

    stats_text = (
        f"{title}\n\n"
        f"{active_text}\n"
        f"{total_listings_text}\n"
        f"{users_text}"
    )

    await message.answer(stats_text)
    logger.info(f"Admin {message.from_user.id} requested stats")


def get_language_keyboard() -> InlineKeyboardMarkup:
    """Create keyboard for language selection"""
    buttons = []

    for lang in SUPPORTED_LANGUAGES:
        lang_name = format_language_name(lang)
        if lang == "ru":
            lang_name = "🇷🇺 " + lang_name
        elif lang == "en":
            lang_name = "🇬🇧 " + lang_name

        buttons.append([
            InlineKeyboardButton(
                text=lang_name,
                callback_data=f"lang:set:{lang}"
            )
        ])

    return InlineKeyboardMarkup(inline_keyboard=buttons)


def count_active_listings() -> int:
    """Count active listings"""
    # This is a helper function to count only active listings
    # We'll need to add this to the repository, but for now we can use search_listings
    active_count = 0
    for listing_type in ["rent_res", "sell_res", "rent_com", "sell_com"]:
        active_count += listings_repo.count_search_results(listing_type)
    return active_count
