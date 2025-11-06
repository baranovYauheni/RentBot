"""
Intent handlers for property search
Handles 4 main user intents: rent/sell × residential/commercial
"""

from aiogram import Router, F
from aiogram.types import CallbackQuery

from bot.keyboards.filters import get_residential_filters_keyboard, get_commercial_filters_keyboard
from domain.models import User
from repositories.listings_repo import UsersRepository
from core.logging import get_logger

logger = get_logger(__name__)

# Create router for intent handlers
router = Router(name="intents")

# Initialize repository
users_repo = UsersRepository()


async def save_user_intent(tg_id: int, username: str | None, intent: str) -> None:
    """
    Create or update user and save their intent

    Args:
        tg_id: Telegram user ID
        username: Telegram username
        intent: Intent identifier (rent_res, sell_res, rent_com, sell_com)
    """
    # Check if user exists
    user = users_repo.get_user_by_tg_id(tg_id)

    if user:
        # Update existing user's intent
        users_repo.update_user_intent(tg_id, intent)
    else:
        # Create new user with intent
        new_user = User(
            tg_id=tg_id,
            username=username,
            language="ru",
            last_intent=intent
        )
        users_repo.create_user(new_user)
        logger.info(f"Created new user {tg_id} with intent {intent}")


@router.callback_query(F.data == "intent:rent_res")
async def handle_rent_residential(callback: CallbackQuery) -> None:
    """
    Handle 'Rent Residential' intent
    User wants to find an apartment/house to rent
    """
    await callback.answer("🏠 Поиск жилья в аренду")

    # Save user intent
    await save_user_intent(
        tg_id=callback.from_user.id,
        username=callback.from_user.username,
        intent="rent_res"
    )

    # Send response with filters
    response_text = (
        "🏠 <b>Аренда жилья в Батуми</b>\n\n"
        "Используйте фильтры ниже, чтобы уточнить поиск:\n"
        "• Выберите район\n"
        "• Укажите ценовой диапазон\n"
        "• Выберите количество комнат\n"
        "• Укажите желаемую площадь\n\n"
        "Или нажмите «Показать все», чтобы увидеть все доступные варианты."
    )

    await callback.message.edit_text(
        text=response_text,
        reply_markup=get_residential_filters_keyboard()
    )


@router.callback_query(F.data == "intent:sell_res")
async def handle_sell_residential(callback: CallbackQuery) -> None:
    """
    Handle 'Sell Residential' intent
    User wants to find an apartment/house to buy
    """
    await callback.answer("🏷️ Поиск жилья для покупки")

    # Save user intent
    await save_user_intent(
        tg_id=callback.from_user.id,
        username=callback.from_user.username,
        intent="sell_res"
    )

    # Send response with filters
    response_text = (
        "🏷️ <b>Покупка жилья в Батуми</b>\n\n"
        "Используйте фильтры ниже, чтобы уточнить поиск:\n"
        "• Выберите район\n"
        "• Укажите ценовой диапазон\n"
        "• Выберите количество комнат\n"
        "• Укажите желаемую площадь\n\n"
        "Или нажмите «Показать все», чтобы увидеть все доступные варианты."
    )

    await callback.message.edit_text(
        text=response_text,
        reply_markup=get_residential_filters_keyboard()
    )


@router.callback_query(F.data == "intent:rent_com")
async def handle_rent_commercial(callback: CallbackQuery) -> None:
    """
    Handle 'Rent Commercial' intent
    User wants to find commercial property to rent
    """
    await callback.answer("🏢 Поиск коммерческой недвижимости в аренду")

    # Save user intent
    await save_user_intent(
        tg_id=callback.from_user.id,
        username=callback.from_user.username,
        intent="rent_com"
    )

    # Send response with filters
    response_text = (
        "🏢 <b>Аренда коммерческой недвижимости в Батуми</b>\n\n"
        "Используйте фильтры ниже, чтобы уточнить поиск:\n"
        "• Выберите район\n"
        "• Укажите ценовой диапазон\n"
        "• Укажите желаемую площадь\n"
        "• Выберите тип помещения\n\n"
        "Или нажмите «Показать все», чтобы увидеть все доступные варианты."
    )

    await callback.message.edit_text(
        text=response_text,
        reply_markup=get_commercial_filters_keyboard()
    )


@router.callback_query(F.data == "intent:sell_com")
async def handle_sell_commercial(callback: CallbackQuery) -> None:
    """
    Handle 'Sell Commercial' intent
    User wants to find commercial property to buy
    """
    await callback.answer("💼 Поиск коммерческой недвижимости для покупки")

    # Save user intent
    await save_user_intent(
        tg_id=callback.from_user.id,
        username=callback.from_user.username,
        intent="sell_com"
    )

    # Send response with filters
    response_text = (
        "💼 <b>Покупка коммерческой недвижимости в Батуми</b>\n\n"
        "Используйте фильтры ниже, чтобы уточнить поиск:\n"
        "• Выберите район\n"
        "• Укажите ценовой диапазон\n"
        "• Укажите желаемую площадь\n"
        "• Выберите тип помещения\n\n"
        "Или нажмите «Показать все», чтобы увидеть все доступные варианты."
    )

    await callback.message.edit_text(
        text=response_text,
        reply_markup=get_commercial_filters_keyboard()
    )


# Stub handlers for filter buttons (will be implemented later)
@router.callback_query(F.data.startswith("filter:"))
async def handle_filter(callback: CallbackQuery) -> None:
    """Handle filter button clicks (stub)"""
    await callback.answer("⚙️ Фильтры в разработке", show_alert=True)


@router.callback_query(F.data == "search:show_all")
async def handle_show_all(callback: CallbackQuery) -> None:
    """Handle 'Show All' button (stub)"""
    await callback.answer("📋 Показать все объявления - в разработке", show_alert=True)


@router.callback_query(F.data == "back:main_menu")
async def handle_back_to_menu(callback: CallbackQuery) -> None:
    """Handle 'Back to Menu' button"""
    from bot.keyboards.main_menu import get_main_menu_keyboard

    await callback.answer()
    await callback.message.edit_text(
        text="Выберите интересующий вас раздел:",
        reply_markup=get_main_menu_keyboard()
    )
