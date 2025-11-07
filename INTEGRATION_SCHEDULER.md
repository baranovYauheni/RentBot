# Интеграция планировщика напоминаний

Этот документ описывает как интегрировать планировщик напоминаний в bot/main.py

## Шаг 1: Импорты

Добавить в начало bot/main.py:

```python
from bot.scheduler.reminders import ReminderScheduler
from bot.handlers import start, intents, search, moderation, posting, status, reminders
```

## Шаг 2: Инициализация планировщика

В функции `async def main()` после создания bot и dispatcher, добавить:

```python
    # Initialize bot with default parse mode as HTML
    bot = Bot(
        token=config.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )

    # Initialize FSM storage
    storage = MemoryStorage()

    # Initialize dispatcher with storage
    dp = Dispatcher(storage=storage)

    # Initialize reminder scheduler
    reminder_scheduler = ReminderScheduler(bot)

    # Store scheduler in bot data for access in handlers
    bot["reminder_scheduler"] = reminder_scheduler
```

## Шаг 3: Регистрация обработчиков

Добавить router для reminders:

```python
    # Register routers
    dp.include_router(start.router)
    dp.include_router(intents.router)
    dp.include_router(search.router)
    dp.include_router(moderation.router)
    dp.include_router(posting.router)
    dp.include_router(status.router)
    dp.include_router(reminders.router)  # <--- Добавить эту строку
    logger.info("Handlers registered successfully")
```

## Шаг 4: Запуск и остановка планировщика

Обновить секцию polling:

```python
    # Start reminder scheduler
    reminder_scheduler.start()
    logger.info("Reminder scheduler started")

    # Start polling
    logger.info("Bot is starting polling...")
    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    except Exception as e:
        logger.error(f"Error during polling: {e}", exc_info=True)
        raise
    finally:
        # Stop scheduler before closing bot
        reminder_scheduler.shutdown()
        logger.info("Reminder scheduler stopped")

        await bot.session.close()
        logger.info("Bot stopped")
```

## Шаг 5: Применение миграций

Перед запуском бота применить миграции:

```bash
sqlite3 bot.db < migrations/add_reminder_fields.sql
```

## Шаг 6: Добавление методов в репозитории

Методы из `repositories/reminder_methods.py` должны быть добавлены в соответствующие классы:

- В `ListingsRepository`:
  - `get_listings_needing_reminder()`
  - `update_last_checked()`
  - `get_last_reminder_sent()`
  - `record_reminder_sent()`

- В `UsersRepository`:
  - `set_mute_reminders()`

## Полный пример main.py

```python
async def main() -> None:
    setup_logging(level="INFO")

    logger.info(f"Starting {config.BOT_NAME} v{config.BOT_VERSION}")

    try:
        config.validate()
    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        sys.exit(1)

    bot = Bot(
        token=config.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )

    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)

    # Initialize and store reminder scheduler
    reminder_scheduler = ReminderScheduler(bot)
    bot["reminder_scheduler"] = reminder_scheduler

    # Register routers
    dp.include_router(start.router)
    dp.include_router(intents.router)
    dp.include_router(search.router)
    dp.include_router(moderation.router)
    dp.include_router(posting.router)
    dp.include_router(status.router)
    dp.include_router(reminders.router)
    logger.info("Handlers registered successfully")

    # Start scheduler
    reminder_scheduler.start()
    logger.info("Reminder scheduler started")

    # Start polling
    logger.info("Bot is starting polling...")
    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    except Exception as e:
        logger.error(f"Error during polling: {e}", exc_info=True)
        raise
    finally:
        reminder_scheduler.shutdown()
        await bot.session.close()
        logger.info("Bot stopped")
```

## Команды для пользователей

- `/mute_reminders` - отключить напоминания об актуализации
- `/unmute_reminders` - включить напоминания
- `/remind_now` - ручной запуск проверки (только для админов)

## Настройка интервалов

В файле `bot/scheduler/reminders.py` можно настроить:

```python
REMINDER_INTERVAL_DAYS = 30  # Интервал проверки актуальности (по умолчанию 30 дней)
MIN_REMINDER_INTERVAL_DAYS = 7  # Минимальный интервал между напоминаниями (анти-спам)
```

## Тестирование

1. Создать тестовое объявление старше 30 дней
2. Запустить команду `/remind_now` (от админа)
3. Проверить что напоминание приходит участнику
4. Протестировать кнопки в напоминании:
   - ✅ Актуален - обновляет last_checked_at
   - 🟩 Сдано - меняет status на 'rented'
   - 🟥 Продано - меняет status на 'sold'
   - 🔕 Отключить напоминания - устанавливает mute_reminders=True
