# 🤖 Telegram боты для УчениЧОК

Два бота для работы с системой УчениЧОК через Telegram.

## 📦 Боты

### 1. **Основной бот** (`bot.py`)
Для создания тестов и взаимодействия с системой:
- Создание тестов
- Просмотр списка тестов
- Получение результатов
- Ссылка на веб-версию

### 2. **Бот авторизации** (`auth_bot.py`)
Для связи Telegram аккаунта с веб-аккаунтом:
- Авторизация через QR-код
- Быстрый вход через Telegram
- Связывание аккаунтов

---

## 🔧 Что изменено (обновлено под PostgreSQL)

### ✅ Исправлено:
- ✅ Работа через Web API (не прямой доступ к БД)
- ✅ Токены вынесены в `.env` (безопасно!)
- ✅ Логи в текущую директорию (не жесткие пути)
- ✅ Совместимость с Docker
- ✅ Поддержка переменных окружения

### ❌ Старая версия (src/bot.py, src/auth_bot.py):
- ❌ Прямой доступ к SQLite
- ❌ Токены в коде
- ❌ Жесткие пути `/home/uchenichok/`
- ❌ Несовместимо с PostgreSQL

---

## 🚀 Запуск

### Вариант 1: Через Docker (рекомендуется)

```bash
# В папке bots/
docker compose -f docker-compose.bots.yml up -d

# Проверка логов
docker compose -f docker-compose.bots.yml logs -f
```

### Вариант 2: Локально (для разработки)

```bash
# В папке bots/
pip install -r requirements.txt

# Запуск основного бота
python bot.py

# Запуск бота авторизации (в другом терминале)
python auth_bot.py
```

---

## ⚙️ Настройка

### 1. Создайте ботов в BotFather

```
/newbot
Название: УчениЧОК
Username: uchenichok_bot

/newbot
Название: УчениЧОК Auth
Username: uchenichok_auth_bot
```

### 2. Добавьте токены в .env

В корневой `.env` файл добавьте:
```env
BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz
AUTH_BOT_TOKEN=987654321:ZYXwvuTSRqponMLKjihGFEdcba
WEB_APP_URL=https://your-domain.ru
```

### 3. Запустите

```bash
cd bots/
docker compose -f docker-compose.bots.yml up -d
```

---

## 📊 Команды ботов

### Основной бот:
- `/start` - Начало работы
- Меню: Преподаватель / Студент
- Создание тестов
- Просмотр результатов

### Бот авторизации:
- `/start` - Начало работы
- `/auth <код>` - Авторизация по коду
- `/status` - Проверка статуса
- `/help` - Помощь

---

## 🔍 Логи

```bash
# Логи основного бота
docker compose -f docker-compose.bots.yml logs -f main_bot

# Логи бота авторизации
docker compose -f docker-compose.bots.yml logs -f auth_bot

# Или локально:
tail -f bot.log
tail -f auth_bot.log
```

---

## 🛠️ Управление

```bash
# Остановить
docker compose -f docker-compose.bots.yml down

# Перезапустить
docker compose -f docker-compose.bots.yml restart

# Пересобрать
docker compose -f docker-compose.bots.yml build --no-cache
docker compose -f docker-compose.bots.yml up -d
```

---

## ⚠️ Важно

### Старые боты (src/):
- ❌ **НЕ ИСПОЛЬЗУЙТЕ** `src/bot.py` и `src/auth_bot.py`
- ❌ Они работают только с SQLite
- ❌ Несовместимы с новой PostgreSQL структурой

### Новые боты (bots/):
- ✅ **ИСПОЛЬЗУЙТЕ** `bots/bot.py` и `bots/auth_bot.py`
- ✅ Работают через API
- ✅ Совместимы с PostgreSQL
- ✅ Безопасные (токены в .env)

---

## 🔗 Интеграция с веб-приложением

Боты работают через Web API:
- `POST /api/create_test` - создание теста
- `POST /api/get_teacher_tests` - список тестов
- `POST /api/telegram_login` - авторизация
- `POST /api/check_auth` - проверка авторизации
- `POST /api/complete_auth_code` - завершение авторизации

---

## 📝 Примечания

1. Боты должны быть запущены **после** веб-приложения
2. `WEB_APP_URL` должен быть доступен (HTTPS)
3. Папка `auth_codes` должна быть общей между веб-приложением и auth_bot

---

**Готово к использованию! 🎉**

