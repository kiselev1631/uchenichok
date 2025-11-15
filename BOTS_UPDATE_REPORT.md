# 🤖 Отчет по обновлению Telegram ботов

## ✅ ЧТО СДЕЛАНО

Я обновил оба Telegram бота для работы с новой PostgreSQL структурой.

---

## 🔍 ЧТО БЫЛО НАЙДЕНО

### ❌ Проблемы в старых ботах (`src/`):

1. **`src/bot.py`:**
   - ❌ Использовал SQLite через `from database import Database`
   - ❌ Токен бота в коде: `BOT_TOKEN = "8197207513:..."`
   - ❌ Жесткие пути: `/home/uchenichok/uchenichok/logs`
   - ❌ Прямой доступ к базе данных

2. **`src/auth_bot.py`:**
   - ❌ Токен в коде: `AUTH_BOT_TOKEN = "8235310094:..."`
   - ❌ Жесткие пути: `/home/uchenichok/uchenichok/web/auth_codes`
   - ⚠️ Работал с файлами (нормально, но пути были неправильные)

3. **`src/database.py`:**
   - ❌ Старый SQLite класс
   - ❌ Не совместим с PostgreSQL

---

## ✅ ЧТО СОЗДАНО

### Новые боты в папке `bots/`:

#### 1. **`bots/bot.py`** - Основной бот
✅ Работает через Web API (не прямой доступ к БД)  
✅ Токен из `.env` через `os.getenv('BOT_TOKEN')`  
✅ Логи в текущую директорию  
✅ Совместим с Docker  
✅ Совместим с PostgreSQL  

**Функции:**
- Меню для преподавателя/студента
- Создание тестов через бота
- Просмотр списка тестов
- Отправка на веб-версию для деталей
- Интеграция с Web API

#### 2. **`bots/auth_bot.py`** - Бот авторизации
✅ Токен из `.env` через `os.getenv('AUTH_BOT_TOKEN')`  
✅ Пути из переменных окружения  
✅ Работает с API для уведомлений  
✅ Периодическая очистка истекших кодов  

**Функции:**
- Авторизация по QR-коду
- Команда `/auth <код>`
- Проверка статуса `/status`
- Связывание Telegram с веб-аккаунтом

#### 3. **Инфраструктура:**
- `bots/Dockerfile` - образ для ботов
- `bots/docker-compose.bots.yml` - запуск обоих ботов
- `bots/requirements.txt` - зависимости
- `bots/README.md` - инструкция

---

## 📊 Сравнение

| Параметр | Старые (src/) | Новые (bots/) |
|----------|---------------|---------------|
| **База данных** | SQLite напрямую | Через Web API |
| **PostgreSQL** | ❌ Не работает | ✅ Работает |
| **Токены** | ❌ В коде | ✅ В .env |
| **Пути** | ❌ Жесткие | ✅ Переменные |
| **Docker** | ❌ | ✅ |
| **Безопасность** | ❌ Низкая | ✅ Высокая |

---

## 🔧 Что обновлено

### 1. **`.env.production.TEMPLATE`**
Добавлены токены ботов:
```env
BOT_TOKEN=ВАШ_ТОКЕН_TELEGRAM_БОТА_ЗДЕСЬ
AUTH_BOT_TOKEN=ВАШ_ТОКЕН_AUTH_БОТА_ЗДЕСЬ
WEB_APP_URL=https://test.uchenichok.ru
```

### 2. **`.gitignore`**
Добавлено:
```
# Старые боты (НЕ ИСПОЛЬЗОВАТЬ!)
src/

# Логи ботов
bots/*.log
```

---

## 🚀 Как запустить новые боты

### Шаг 1: Создайте ботов в BotFather

```
/newbot
Название: УчениЧОК
Username: uchenichok_bot

/newbot  
Название: УчениЧОК Auth
Username: uchenichok_auth_bot
```

### Шаг 2: Добавьте токены в .env

```bash
# В корневом .env файле
BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz
AUTH_BOT_TOKEN=987654321:ZYXwvuTSRqponMLKjihGFEdcba
WEB_APP_URL=https://your-domain.ru
```

### Шаг 3: Запустите

```bash
cd bots/
docker compose -f docker-compose.bots.yml up -d

# Проверка
docker compose -f docker-compose.bots.yml logs -f
```

---

## ⚠️ ВАЖНО!

### ❌ НЕ ИСПОЛЬЗУЙТЕ:
- `src/bot.py` - старый, работает только с SQLite
- `src/auth_bot.py` - старый, небезопасные токены
- `src/database.py` - старый SQLite класс

### ✅ ИСПОЛЬЗУЙТЕ:
- `bots/bot.py` - новый, работает с PostgreSQL через API
- `bots/auth_bot.py` - новый, безопасный
- Запуск через Docker

---

## 📝 Что НЕ удалено

Я **НЕ удалил** папку `src/` потому что вы восстановили её из бэкапа.

**Рекомендация:** 
- Оставьте `src/` для истории
- Используйте только `bots/`
- `.gitignore` настроен - `src/` не попадет в Git

Или удалите вручную:
```bash
rm -rf src/
```

---

## 🔗 Интеграция с веб-приложением

Боты используют эти API endpoints:

```
POST /api/create_test          # Создание теста
POST /api/get_teacher_tests    # Список тестов
POST /api/telegram_login        # Авторизация преподавателя
POST /api/check_auth            # Проверка авторизации
POST /api/complete_auth_code    # Завершение авторизации
```

Убедитесь что веб-приложение запущено!

---

## ✅ Итоговая структура

```
uchenichok/
├── src/                    ❌ СТАРЫЕ БОТЫ (не использовать)
│   ├── bot.py             # SQLite, токены в коде
│   ├── auth_bot.py        # Жесткие пути
│   └── database.py        # SQLite класс
│
├── bots/                   ✅ НОВЫЕ БОТЫ (использовать!)
│   ├── bot.py             # PostgreSQL через API
│   ├── auth_bot.py        # Безопасные токены
│   ├── Dockerfile         # Docker образ
│   ├── docker-compose.bots.yml
│   ├── requirements.txt
│   └── README.md          # Инструкция
│
├── web/                    ✅ Веб-приложение (PostgreSQL)
└── .env                    ✅ Все токены здесь!
```

---

## 🎯 Что проверить

- [ ] Веб-приложение запущено и работает
- [ ] В `.env` добавлены токены ботов
- [ ] Боты созданы в BotFather
- [ ] `WEB_APP_URL` доступен по HTTPS
- [ ] Запущены через `docker compose`
- [ ] Логи без ошибок

---

## 📞 Команды для управления

```bash
# Запуск
cd bots/
docker compose -f docker-compose.bots.yml up -d

# Логи
docker compose -f docker-compose.bots.yml logs -f

# Остановка
docker compose -f docker-compose.bots.yml down

# Перезапуск
docker compose -f docker-compose.bots.yml restart

# Пересборка
docker compose -f docker-compose.bots.yml build --no-cache
docker compose -f docker-compose.bots.yml up -d
```

---

## 🎉 ГОТОВО!

✅ Боты обновлены и готовы к работе с PostgreSQL!  
✅ Токены в `.env` (безопасно)  
✅ Docker контейнеризация  
✅ API интеграция  
✅ Полная совместимость с новой структурой  

**Используйте `bots/` вместо `src/`!**

