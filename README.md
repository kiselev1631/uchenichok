# 🎓 УчениЧОК - Система тестирования с PostgreSQL

Production-ready приложение для создания и проведения онлайн-тестов с Telegram ботами.

---

## 🚀 Быстрый старт

### 1. **Веб-приложение:**
👉 **[DEPLOY_FOR_BEGINNERS.md](DEPLOY_FOR_BEGINNERS.md)** - Полная инструкция для новичков

### 2. **Telegram боты:**
👉 **[QUICK_BOT_START.md](QUICK_BOT_START.md)** - Запуск ботов за 3 шага

---

## ✨ Возможности

### 🌐 Веб-приложение:
- ✅ Создание тестов с любым количеством вопросов
- ✅ AI генерация тестов (DeepSeek API)
- ✅ Результаты в реальном времени
- ✅ Email уведомления
- ✅ Красивый интерфейс

### 🤖 Telegram боты:
- ✅ **@uchenichok_test_bot** - создание тестов, просмотр результатов
- ✅ **@uchenichok_auth_test_bot** - авторизация через Telegram
- ✅ Интеграция с веб-версией

### 🔒 Безопасность:
- ✅ PostgreSQL (не SQLite!)
- ✅ Bcrypt для паролей
- ✅ Rate limiting
- ✅ CSRF защита
- ✅ HTTPS из коробки

---

## 📦 Технологии

**Backend:**
- Python 3.11, Flask 3.0
- SQLAlchemy 2.0, Alembic
- PostgreSQL 15, Redis 7

**Frontend:**
- HTML5, CSS3, JavaScript
- Progressive Web App (PWA)

**Инфраструктура:**
- Docker & Docker Compose
- Nginx, Let's Encrypt SSL
- Gunicorn WSGI

**Боты:**
- Aiogram 3.10
- Telegram Bot API

---

## 🎯 Структура проекта

```
uchenichok/
├── 📖 README.md                      ← Вы здесь
├── 🚀 DEPLOY_FOR_BEGINNERS.md        ← Деплой веб-приложения
├── 🤖 QUICK_BOT_START.md             ← Запуск ботов
├── 📋 QUICK_DEPLOY_CHECKLIST.md
│
├── 🐳 docker-compose.yml              ← Docker stack (PostgreSQL, Redis, Web, Nginx)
├── 📦 Dockerfile
├── 🔐 env.production.TEMPLATE         ← Шаблон .env (с токенами!)
├── 📄 requirements_production.txt
│
├── web/                               ← Веб-приложение
│   ├── app.py                         ← Main (PostgreSQL)
│   ├── models/                        ← SQLAlchemy модели
│   ├── routes/                        ← Flask Blueprints
│   ├── services/                      ← Бизнес-логика
│   ├── templates/                     ← HTML
│   └── static/                        ← CSS, JS
│
├── bots/                              ← Telegram боты
│   ├── bot.py                         ← Основной бот
│   ├── auth_bot.py                    ← Бот авторизации
│   ├── docker-compose.bots.yml
│   └── README.md
│
└── nginx/                             ← Nginx конфигурация
    └── conf.d/uchenichok.conf
```

---

## 🔐 Конфигурация готова!

Токены ботов уже в `env.production.TEMPLATE`:

```env
# PostgreSQL (пароли сгенерированы безопасно)
POSTGRES_PASSWORD=luXgwhhhM0Sl6Mf6ezibGJQ7ebwLszJ4wHASRRF7qm8
REDIS_PASSWORD=TfJBBIMxC_DROTNYm3JtQ5KXx9Dd5Pi5rCB6qPGqqjY
SECRET_KEY=c7a71793d03be0e8f63f626fcfba648e13ecbfc217969963e0ba0adea72a3c06

# Telegram боты (ваши токены)
BOT_TOKEN=8509134983:AAEpx4RIrBQlj-2nlWV3i0ZeAuBDq1bOpzU
AUTH_BOT_TOKEN=8318761634:AAFdvQ_3KdY5DpFukBreFZavZ94RKHxEHPU

# Нужно заменить только:
SMTP_PASSWORD=ваш_пароль_от_почты
DEEPSEEK_API_KEY=ваш_api_ключ
DOMAIN=ваш-домен.ru
```

---

## ⚡ Деплой за 5 минут

### На сервере:

```bash
# 1. Клонируем
git clone https://github.com/YOUR_USER/uchenichok.git /opt/uchenichok
cd /opt/uchenichok

# 2. Создаем .env
cp env.production.TEMPLATE .env
nano .env
# Замените: SMTP_PASSWORD, DEEPSEEK_API_KEY, DOMAIN

# 3. Запускаем веб-приложение
docker compose up -d

# 4. Запускаем ботов
cd bots
docker compose -f docker-compose.bots.yml up -d

# 5. Получаем SSL
docker compose run --rm certbot certonly --webroot \
  --webroot-path=/var/www/certbot -d ваш-домен.ru
```

**Детали:** [DEPLOY_FOR_BEGINNERS.md](DEPLOY_FOR_BEGINNERS.md)

---

## 🤖 Telegram боты

### @uchenichok_test_bot (Основной)
- Создание тестов
- Просмотр списка тестов
- Получение результатов
- Ссылка на веб-версию

### @uchenichok_auth_test_bot (Авторизация)
- Вход через QR-код
- Быстрая авторизация
- Связка Telegram ↔ Веб-аккаунт

**Инструкция:** [QUICK_BOT_START.md](QUICK_BOT_START.md)

---

## 🛠️ Управление

### Веб-приложение:
```bash
docker compose ps              # Статус
docker compose logs -f web     # Логи
docker compose restart         # Перезапуск
```

### Боты:
```bash
cd bots/
docker compose -f docker-compose.bots.yml logs -f
docker compose -f docker-compose.bots.yml restart
```

### База данных:
```bash
docker compose exec postgres psql -U uchenichok -d uchenichok_db
docker compose exec postgres pg_dump -U uchenichok uchenichok_db > backup.sql
```

---

## 📚 Документация

### Для деплоя:
1. **[DEPLOY_FOR_BEGINNERS.md](DEPLOY_FOR_BEGINNERS.md)** ⭐ - Полная инструкция для новичков
2. **[QUICK_BOT_START.md](QUICK_BOT_START.md)** ⭐ - Запуск Telegram ботов
3. **[QUICK_DEPLOY_CHECKLIST.md](QUICK_DEPLOY_CHECKLIST.md)** - Краткий чеклист

### Для разработки:
4. **[bots/README.md](bots/README.md)** - Разработка ботов
5. **[BOTS_UPDATE_REPORT.md](BOTS_UPDATE_REPORT.md)** - Отчет по обновлению
6. **[SECURITY_AUDIT.md](SECURITY_AUDIT.md)** - Аудит безопасности

---

## 🎉 Результат

После установки:
- ✅ Сайт: `https://ваш-домен.ru`
- ✅ Основной бот: https://t.me/uchenichok_test_bot
- ✅ Бот авторизации: https://t.me/uchenichok_auth_test_bot
- ✅ PostgreSQL база данных
- ✅ Redis кэш
- ✅ HTTPS защита
- ✅ Production ready!

---

## 🆘 Поддержка

**Проблемы с веб-приложением:**
→ [DEPLOY_FOR_BEGINNERS.md](DEPLOY_FOR_BEGINNERS.md) → раздел "Решение проблем"

**Проблемы с ботами:**
→ [QUICK_BOT_START.md](QUICK_BOT_START.md) → раздел "Если что-то не работает"

**Логи:**
```bash
docker compose logs -f web                           # Веб
cd bots && docker compose -f docker-compose.bots.yml logs -f  # Боты
```

---

## 📊 Статус

| Компонент | Статус | Версия |
|-----------|--------|--------|
| Веб-приложение | ✅ Production ready | Flask 3.0 |
| PostgreSQL | ✅ Ready | 15 |
| Redis | ✅ Ready | 7 |
| Основной бот | ✅ Ready | @uchenichok_test_bot |
| Бот авторизации | ✅ Ready | @uchenichok_auth_test_bot |
| Документация | ✅ Complete | 6+ файлов |

---

## 🎯 Быстрые ссылки

- 🚀 [Деплой веб-приложения](DEPLOY_FOR_BEGINNERS.md)
- 🤖 [Запуск ботов](QUICK_BOT_START.md)
- 📋 [Краткий чеклист](QUICK_DEPLOY_CHECKLIST.md)
- 🔐 [Аудит безопасности](SECURITY_AUDIT.md)

---

**Сделано с ❤️ для образования**

🎓 УчениЧОК - делает тестирование простым!
