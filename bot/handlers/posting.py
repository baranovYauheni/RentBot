"""
Posting handlers for creating new listings with co-listing support
"""

import json
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, ReplyKeyboardRemove
from aiogram.fsm.context import FSMContext

from bot.states.posting import PostingStates
from bot.keyboards.posting import (
    get_listing_types_keyboard,
    get_currency_keyboard,
    get_skip_coordinates_keyboard,
    get_confirm_keyboard,
    get_cancel_keyboard
)
from bot.keyboards.districts import get_districts_keyboard
from repositories.listings_repo import ListingsRepository, UsersRepository
from domain.models import Listing, Participant
from core.utils.fingerprint import calculate_fingerprint
from core.logging import get_logger

logger = get_logger(__name__)

# Create router for posting handlers
router = Router(name="posting")

# Initialize repositories
listings_repo = ListingsRepository()
users_repo = UsersRepository()

# Type mapping
TYPE_MAPPING = {
    "🏠 Сдам жилье": "rent_res",
    "🏠 Продам жилье": "sell_res",
    "🏢 Сдам коммерцию": "rent_com",
    "🏢 Продам коммерцию": "sell_com",
}


@router.callback_query(F.data == "post:new_listing")
async def start_posting(callback: CallbackQuery, state: FSMContext) -> None:
    """Start posting flow"""
    await callback.answer()
    await state.clear()

    await callback.message.answer(
        "📤 <b>Публикация объявления</b>\n\n"
        "Выберите тип объявления:",
        reply_markup=get_listing_types_keyboard()
    )
    await state.set_state(PostingStates.choosing_type)


@router.message(PostingStates.choosing_type)
async def process_type(message: Message, state: FSMContext) -> None:
    """Process listing type selection"""
    if message.text == "❌ Отменить":
        await state.clear()
        await message.answer("Публикация отменена", reply_markup=ReplyKeyboardRemove())
        return

    if message.text not in TYPE_MAPPING:
        await message.answer("Пожалуйста, выберите тип из предложенных вариантов")
        return

    listing_type = TYPE_MAPPING[message.text]
    await state.update_data(type=listing_type)

    await message.answer(
        "Выберите район:",
        reply_markup=get_districts_keyboard()
    )
    await state.set_state(PostingStates.choosing_district)


@router.message(PostingStates.choosing_district)
async def process_district(message: Message, state: FSMContext) -> None:
    """Process district selection"""
    if message.text == "❌ Отменить":
        await state.clear()
        await message.answer("Публикация отменена", reply_markup=ReplyKeyboardRemove())
        return

    if message.text == "Свой вариант":
        await message.answer(
            "Введите название района:",
            reply_markup=get_cancel_keyboard()
        )
        return

    await state.update_data(district=message.text)

    # Ask for coordinates (optional)
    await message.answer(
        "Введите координаты (широта, долгота) или пропустите:",
        reply_markup=get_skip_coordinates_keyboard()
    )
    await state.set_state(PostingStates.entering_coordinates)


@router.message(PostingStates.entering_coordinates)
async def process_coordinates(message: Message, state: FSMContext) -> None:
    """Process coordinates (optional)"""
    if message.text == "❌ Отменить":
        await state.clear()
        await message.answer("Публикация отменена", reply_markup=ReplyKeyboardRemove())
        return

    if message.text == "Пропустить":
        await state.update_data(lat=None, lon=None)
    else:
        # Try to parse coordinates
        try:
            parts = message.text.replace(",", " ").split()
            lat = float(parts[0])
            lon = float(parts[1])
            await state.update_data(lat=lat, lon=lon)
        except (ValueError, IndexError):
            await message.answer("Неверный формат. Введите координаты (например: 41.6415 41.6333) или пропустите")
            return

    # Check if residential - ask for rooms
    data = await state.get_data()
    if data["type"] in ["rent_res", "sell_res"]:
        await message.answer(
            "Введите количество комнат (1-10):",
            reply_markup=get_cancel_keyboard()
        )
        await state.set_state(PostingStates.entering_rooms)
    else:
        await state.update_data(rooms=None)
        await message.answer(
            "Введите цену (только число):",
            reply_markup=get_cancel_keyboard()
        )
        await state.set_state(PostingStates.entering_price)


@router.message(PostingStates.entering_rooms)
async def process_rooms(message: Message, state: FSMContext) -> None:
    """Process number of rooms"""
    if message.text == "❌ Отменить":
        await state.clear()
        await message.answer("Публикация отменена", reply_markup=ReplyKeyboardRemove())
        return

    try:
        rooms = int(message.text)
        if rooms < 1 or rooms > 10:
            await message.answer("Количество комнат должно быть от 1 до 10")
            return
        await state.update_data(rooms=rooms)
    except ValueError:
        await message.answer("Введите число от 1 до 10")
        return

    await message.answer(
        "Введите цену (только число):",
        reply_markup=get_cancel_keyboard()
    )
    await state.set_state(PostingStates.entering_price)


@router.message(PostingStates.entering_price)
async def process_price(message: Message, state: FSMContext) -> None:
    """Process price"""
    if message.text == "❌ Отменить":
        await state.clear()
        await message.answer("Публикация отменена", reply_markup=ReplyKeyboardRemove())
        return

    try:
        price = float(message.text.replace(",", "."))
        if price <= 0:
            await message.answer("Цена должна быть больше нуля")
            return
        await state.update_data(price=price)
    except ValueError:
        await message.answer("Введите корректное число")
        return

    await message.answer(
        "Выберите валюту:",
        reply_markup=get_currency_keyboard()
    )
    await state.set_state(PostingStates.entering_area)


@router.message(PostingStates.entering_area)
async def process_currency_and_ask_area(message: Message, state: FSMContext) -> None:
    """Process currency and ask for area"""
    if message.text == "❌ Отменить":
        await state.clear()
        await message.answer("Публикация отменена", reply_markup=ReplyKeyboardRemove())
        return

    if message.text == "USD $":
        currency = "USD"
    elif message.text == "GEL ₾":
        currency = "GEL"
    else:
        await message.answer("Выберите валюту из предложенных")
        return

    await state.update_data(currency=currency)

    await message.answer(
        "Введите площадь в м² (или 0 чтобы пропустить):",
        reply_markup=get_cancel_keyboard()
    )
    await state.set_state(PostingStates.entering_title)


@router.message(PostingStates.entering_title)
async def process_area_and_ask_title(message: Message, state: FSMContext) -> None:
    """Process area and ask for title"""
    if message.text == "❌ Отменить":
        await state.clear()
        await message.answer("Публикация отменена", reply_markup=ReplyKeyboardRemove())
        return

    try:
        area = int(message.text)
        if area < 0:
            await message.answer("Площадь не может быть отрицательной")
            return
        await state.update_data(area_m2=area if area > 0 else None)
    except ValueError:
        await message.answer("Введите целое число")
        return

    await message.answer(
        "Введите заголовок объявления (до 100 символов):",
        reply_markup=get_cancel_keyboard()
    )
    await state.set_state(PostingStates.entering_description)


@router.message(PostingStates.entering_description)
async def process_title_and_ask_description(message: Message, state: FSMContext) -> None:
    """Process title and ask for description"""
    if message.text == "❌ Отменить":
        await state.clear()
        await message.answer("Публикация отменена", reply_markup=ReplyKeyboardRemove())
        return

    title = message.text.strip()
    if len(title) > 100:
        await message.answer("Заголовок слишком длинный. Максимум 100 символов")
        return

    await state.update_data(title=title)

    await message.answer(
        "Введите описание объявления (до 500 символов):",
        reply_markup=get_cancel_keyboard()
    )
    await state.set_state(PostingStates.entering_phone)


@router.message(PostingStates.entering_phone)
async def process_description_and_ask_phone(message: Message, state: FSMContext) -> None:
    """Process description and ask for phone"""
    if message.text == "❌ Отменить":
        await state.clear()
        await message.answer("Публикация отменена", reply_markup=ReplyKeyboardRemove())
        return

    description = message.text.strip()
    if len(description) > 500:
        await message.answer("Описание слишком длинное. Максимум 500 символов")
        return

    await state.update_data(description=description)

    await message.answer(
        "Введите контактный телефон (например: +995555123456):",
        reply_markup=get_cancel_keyboard()
    )
    await state.set_state(PostingStates.uploading_photos)


@router.message(PostingStates.uploading_photos)
async def process_phone_and_ask_photos(message: Message, state: FSMContext) -> None:
    """Process phone and ask for photos"""
    if message.text == "❌ Отменить":
        await state.clear()
        await message.answer("Публикация отменена", reply_markup=ReplyKeyboardRemove())
        return

    phone = message.text.strip()
    if len(phone) < 10:
        await message.answer("Введите корректный номер телефона")
        return

    await state.update_data(phone=phone)

    # For now, skip photos and go to confirmation
    await state.update_data(photos_json="[]", first_photo_hash=None)

    # Show confirmation
    data = await state.get_data()
    preview = format_listing_preview(data)

    await message.answer(
        f"<b>Проверьте данные:</b>\n\n{preview}",
        reply_markup=get_confirm_keyboard()
    )
    await state.set_state(PostingStates.confirming)


@router.callback_query(PostingStates.confirming, F.data == "post:confirm")
async def confirm_posting(callback: CallbackQuery, state: FSMContext) -> None:
    """Confirm and publish listing"""
    await callback.answer()
    data = await state.get_data()

    # Get or create user
    user = users_repo.get_user_by_tg_id(callback.from_user.id)
    if not user:
        from domain.models import User
        user_obj = User(
            tg_id=callback.from_user.id,
            username=callback.from_user.username,
            phone=data["phone"],
            language="ru"
        )
        user_id = users_repo.create_user(user_obj)
        user = users_repo.get_user_by_tg_id(callback.from_user.id)

    # Calculate fingerprint
    fingerprint = calculate_fingerprint(
        listing_type=data["type"],
        district=data["district"],
        rooms=data.get("rooms"),
        price=data["price"],
        area_m2=data.get("area_m2"),
        first_photo_hash=data.get("first_photo_hash"),
        phone=data["phone"]
    )

    # Check for duplicate
    existing_listing = listings_repo.find_by_fingerprint(fingerprint)

    if existing_listing:
        # CO-LISTING: Add user as participant to existing listing
        try:
            participant = Participant(
                listing_id=existing_listing.id,
                user_id=user.id,
                role="agent"
            )
            listings_repo.add_participant(participant)

            await callback.message.answer(
                f"✅ Похоже, это тот же объект!\n\n"
                f"Вас добавили как риелтора к существующей карточке #{existing_listing.id}\n\n"
                f"Заголовок: {existing_listing.title}",
                reply_markup=ReplyKeyboardRemove()
            )
            logger.info(f"Co-listing: User {user.id} added as participant to listing #{existing_listing.id}")

        except Exception as e:
            if "UNIQUE constraint failed" in str(e):
                await callback.message.answer(
                    f"ℹ️ Вы уже являетесь риелтором объявления #{existing_listing.id}",
                    reply_markup=ReplyKeyboardRemove()
                )
            else:
                logger.error(f"Error adding participant: {e}")
                await callback.message.answer(
                    "❌ Произошла ошибка при добавлении",
                    reply_markup=ReplyKeyboardRemove()
                )
    else:
        # Create NEW listing
        listing = Listing(
            type=data["type"],
            district=data["district"],
            lat=data.get("lat"),
            lon=data.get("lon"),
            rooms=data.get("rooms"),
            price=int(data["price"]),
            currency=data["currency"],
            area_m2=data.get("area_m2"),
            title=data["title"],
            description=data["description"],
            photos_json=data["photos_json"],
            phone=data["phone"],
            status="active",  # Will need moderation in production
            fingerprint=fingerprint,
            first_photo_hash=data.get("first_photo_hash"),
            created_by_user_id=user.id
        )

        try:
            listing_id = listings_repo.create_listing(listing)

            # Add user as participant
            participant = Participant(
                listing_id=listing_id,
                user_id=user.id,
                role="owner"
            )
            listings_repo.add_participant(participant)

            await callback.message.answer(
                f"✅ Объявление опубликовано!\n\n"
                f"ID: #{listing_id}\n"
                f"Заголовок: {data['title']}\n\n"
                f"Объявление будет видно в поиске после проверки модератором.",
                reply_markup=ReplyKeyboardRemove()
            )
            logger.info(f"New listing created: #{listing_id} by user {user.id}")

        except Exception as e:
            logger.error(f"Error creating listing: {e}")
            await callback.message.answer(
                "❌ Произошла ошибка при публикации",
                reply_markup=ReplyKeyboardRemove()
            )

    await state.clear()


@router.callback_query(PostingStates.confirming, F.data == "post:cancel")
async def cancel_posting(callback: CallbackQuery, state: FSMContext) -> None:
    """Cancel posting"""
    await callback.answer()
    await state.clear()
    await callback.message.answer("Публикация отменена", reply_markup=ReplyKeyboardRemove())


def format_listing_preview(data: dict) -> str:
    """Format listing data for preview"""
    type_names = {
        "rent_res": "Сдам жилье",
        "sell_res": "Продам жилье",
        "rent_com": "Сдам коммерцию",
        "sell_com": "Продам коммерцию",
    }

    preview = f"Тип: {type_names.get(data['type'], data['type'])}\n"
    preview += f"Район: {data['district']}\n"

    if data.get("rooms"):
        preview += f"Комнат: {data['rooms']}\n"

    if data.get("area_m2"):
        preview += f"Площадь: {data['area_m2']} м²\n"

    currency_symbol = "$" if data['currency'] == "USD" else "₾"
    preview += f"Цена: {currency_symbol}{int(data['price'])}\n"

    preview += f"\nЗаголовок: {data['title']}\n"
    preview += f"Описание: {data['description'][:100]}...\n" if len(data['description']) > 100 else f"Описание: {data['description']}\n"
    preview += f"Телефон: {data['phone']}\n"

    return preview
