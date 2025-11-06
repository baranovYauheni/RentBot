# Batumi Realty Bot

Telegram-бот для рынка недвижимости Батуми (аренда/продажа жилья и коммерческой недвижимости).

## Возможности

- 🏠 Поиск жилья в аренду
- 🏷️ Поиск жилья для покупки
- 🏢 Поиск коммерческой недвижимости в аренду
- 💼 Поиск коммерческой недвижимости для продажи
- 📤 Публикация объявлений
- ⭐ Избранное
- 🌐 Многоязычность (RU/EN, планируется KA)

## Технологический стек

- **Python**: 3.11+
- **Framework**: aiogram 3.15
- **БД**: SQLite (на MVP, планируется миграция на PostgreSQL)
- **Архитектура**: Слоистая (handlers → services → repositories)

## Быстрый старт

### 1. Клонирование репозитория

```bash
git clone <repository-url>
cd rentBot
```

### 2. Создание виртуального окружения

```bash
python3.11 -m venv .venv
source .venv/bin/activate  # Linux/Mac
# или
.venv\Scripts\activate  # Windows
```

### 3. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 4. Настройка переменных окружения

Скопируйте `.env.example` в `.env` и заполните необходимые значения:

```bash
cp .env.example .env
```

Отредактируйте `.env` и укажите:

```env
# Обязательные параметры:
BOT_TOKEN=<ваш_токен_от_@BotFather>
ADMIN_IDS=<ваш_telegram_id>

# Опциональные (можно оставить по умолчанию):
DB_URL=sqlite:///./data/realty.db
CITY=Batumi
DEFAULT_LANGUAGE=ru
```

**Как получить BOT_TOKEN:**
1. Напишите [@BotFather](https://t.me/botfather) в Telegram
2. Отправьте команду `/newbot`
3. Следуйте инструкциям и скопируйте полученный токен

**Как узнать свой Telegram ID:**
1. Напишите [@userinfobot](https://t.me/userinfobot) в Telegram
2. Бот пришлет ваш ID

### 5. Запуск бота

```bash
python -m bot.main
```

При успешном запуске вы увидите:

```
2025-11-07 12:00:00 - core.logging - INFO - Logging configured successfully
2025-11-07 12:00:00 - bot.main - INFO - Starting Batumi Realty Bot v0.1.0
2025-11-07 12:00:00 - bot.main - INFO - City: Batumi
2025-11-07 12:00:00 - bot.main - INFO - Default language: ru
2025-11-07 12:00:00 - bot.main - INFO - Configuration validated successfully
2025-11-07 12:00:00 - bot.main - INFO - Handlers registered successfully
2025-11-07 12:00:00 - bot.main - INFO - Bot is starting polling...
```

### 6. Использование бота

Найдите вашего бота в Telegram и отправьте команду `/start`

Вы увидите главное меню с кнопками:
- 🏠 Арендовать жильё
- 🏷️ Купить жильё
- 🏢 Арендовать коммерцию
- 💼 Купить коммерцию
- ⭐ Избранное
- 📤 Опубликовать объявление
- 🌐 Язык | ❓ Помощь

## Структура проекта

```
batumi_realty_bot/
 ├─ bot/               # Telegram bot handlers и UI
 │   ├─ handlers/      # Обработчики команд и callback'ов
 │   ├─ keyboards/     # Инлайн и реплай клавиатуры
 │   ├─ middlewares/   # Middleware для обработки обновлений
 │   ├─ i18n/          # Файлы локализации (RU/EN/KA)
 │   └─ main.py        # Точка входа бота
 ├─ core/              # Конфигурация, логирование, утилиты
 │   ├─ config.py      # Загрузка переменных окружения
 │   └─ logging.py     # Настройка логирования
 ├─ domain/            # Модели данных и схемы
 ├─ repositories/      # Доступ к данным (БД)
 ├─ services/          # Бизнес-логика
 ├─ scripts/           # Вспомогательные скрипты
 ├─ tests/             # Тесты
 └─ data/              # SQLite БД (не коммитится)
```

## Разработка

### Политика ветвления

- **main** — основная ветка (защищена от прямых коммитов)
- **feat/step-N-slug** — ветки для каждого этапа разработки

### Команды для разработки

```bash
# Создание новой ветки для фичи
git checkout main
git pull origin main
git checkout -b feat/step-N-description

# Запуск тестов
pytest tests/

# Форматирование кода
black .
isort .

# Проверка типов
mypy bot/ core/ services/ repositories/
```

### Требования к коду

- Python 3.11+
- Type hints обязательны
- Документация в формате docstrings
- Покрытие тестами критической функциональности

## Текущий статус

**Реализовано в Step 1:**
- ✅ Инициализация бота с aiogram 3
- ✅ Загрузка конфигурации из .env
- ✅ Настройка логирования
- ✅ Команда /start с приветственным сообщением
- ✅ Главное меню (инлайн-клавиатура 2×2 + дополнительные кнопки)
- ✅ Обработчики всех кнопок главного меню (заглушки)

**В разработке (следующие шаги):**
- База данных и модели
- Поиск объявлений с фильтрами
- Публикация объявлений
- Избранное
- Модерация
- Интеграция платежей

## Troubleshooting

### Ошибка: "BOT_TOKEN environment variable is required"

Убедитесь, что:
1. Файл `.env` создан в корне проекта
2. В `.env` указан токен: `BOT_TOKEN=ваш_токен`
3. Токен скопирован полностью без пробелов

### Ошибка: "ADMIN_IDS environment variable must contain at least one valid ID"

Укажите ваш Telegram ID в `.env`:
```env
ADMIN_IDS=123456789
```

Для нескольких админов используйте запятую:
```env
ADMIN_IDS=123456789,987654321
```

### Бот не отвечает на команды

1. Проверьте, что бот запущен и в логах нет ошибок
2. Убедитесь, что вы используете правильное имя бота
3. Попробуйте перезапустить бота

## Лицензия

TBD

## Контакты

TBD
