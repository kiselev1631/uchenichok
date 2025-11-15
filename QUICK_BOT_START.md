# 🤖 Быстрый запуск Telegram ботов

## ✅ Ваши боты готовы!

### 📱 Боты созданы:

1. **УчениЧОК тест** - Основной бот
   - Username: `@uchenichok_test_bot`
   - Токен: `8509134983:AAEpx4RIrBQlj-2nlWV3i0ZeAuBDq1bOpzU`

2. **УчениЧОК Auth Test** - Бот авторизации
   - Username: `@uchenichok_auth_test_bot`
   - Токен: `8318761634:AAFdvQ_3KdY5DpFukBreFZavZ94RKHxEHPU`

---

## 🚀 Запуск (3 шага)

### Шаг 1: Проверьте .env файл

```bash
cd /opt/uchenichok
cat .env | grep BOT_TOKEN
```

**Должно быть:**
```
BOT_TOKEN=8509134983:AAEpx4RIrBQlj-2nlWV3i0ZeAuBDq1bOpzU
AUTH_BOT_TOKEN=8318761634:AAFdvQ_3KdY5DpFukBreFZavZ94RKHxEHPU
```

Если нет - добавьте:
```bash
nano .env
# Добавьте эти строки в конец файла
```

### Шаг 2: Запустите веб-приложение (если еще не запущено)

```bash
cd /opt/uchenichok
docker compose up -d

# Проверка
docker compose ps
```

### Шаг 3: Запустите ботов

```bash
cd /opt/uchenichok/bots
docker compose -f docker-compose.bots.yml up -d

# Проверка логов
docker compose -f docker-compose.bots.yml logs -f
```

**Ожидайте увидеть:**
```
main_bot    | Starting УчениЧОК bot...
auth_bot    | Starting УчениЧОК Auth bot...
```

---

## ✅ Проверка работы

### 1. Проверьте статус контейнеров:

```bash
cd /opt/uchenichok/bots
docker compose -f docker-compose.bots.yml ps
```

**Должно быть:**
```
NAME                        STATUS
uchenichok_main_bot         Up
uchenichok_auth_bot         Up
```

### 2. Проверьте логи:

```bash
# Логи основного бота
docker compose -f docker-compose.bots.yml logs main_bot

# Логи бота авторизации
docker compose -f docker-compose.bots.yml logs auth_bot
```

Не должно быть ошибок подключения.

### 3. Протестируйте ботов в Telegram:

**Основной бот:**
```
Откройте: https://t.me/uchenichok_test_bot
Напишите: /start
```

**Бот авторизации:**
```
Откройте: https://t.me/uchenichok_auth_test_bot
Напишите: /start
```

---

## 🔧 Управление ботами

```bash
# Остановить
docker compose -f docker-compose.bots.yml down

# Перезапустить
docker compose -f docker-compose.bots.yml restart

# Посмотреть логи в реальном времени
docker compose -f docker-compose.bots.yml logs -f

# Посмотреть статус
docker compose -f docker-compose.bots.yml ps
```

---

## 🆘 Если что-то не работает

### ❌ Боты не отвечают в Telegram:

1. Проверьте что контейнеры запущены:
```bash
docker compose -f docker-compose.bots.yml ps
```

2. Проверьте логи на ошибки:
```bash
docker compose -f docker-compose.bots.yml logs
```

3. Проверьте что веб-приложение работает:
```bash
curl https://ваш-домен.ru
```

### ❌ Ошибка "Cannot connect to API":

Проверьте `WEB_APP_URL` в `.env`:
```bash
cat .env | grep WEB_APP_URL
```

Должно быть:
```
WEB_APP_URL=https://ваш-домен.ru
```

### ❌ Контейнеры не запускаются:

```bash
# Пересоздайте контейнеры
docker compose -f docker-compose.bots.yml down
docker compose -f docker-compose.bots.yml build --no-cache
docker compose -f docker-compose.bots.yml up -d
```

---

## 📱 Как пользоваться

### Для преподавателей:

1. Откройте `@uchenichok_test_bot`
2. Нажмите `/start`
3. Выберите "👨‍🏫 Я преподаватель"
4. Создайте тест или посмотрите список
5. Для добавления вопросов - используйте веб-версию

### Для студентов:

1. Откройте `@uchenichok_test_bot`
2. Нажмите `/start`
3. Выберите "👨‍🎓 Я студент"
4. Перейдите в веб-версию для прохождения теста

### Авторизация через Telegram:

1. Зайдите на сайт
2. Нажмите "Войти через Telegram"
3. Отсканируйте QR-код или нажмите кнопку
4. Вас перенаправит в `@uchenichok_auth_test_bot`
5. Авторизация завершится автоматически

---

## 🎉 Готово!

Ваши боты запущены и работают!

**Ссылки:**
- Основной бот: https://t.me/uchenichok_test_bot
- Бот авторизации: https://t.me/uchenichok_auth_test_bot
- Веб-версия: https://ваш-домен.ru

---

## 📝 Команды для копирования

```bash
# Полная последовательность запуска
cd /opt/uchenichok
docker compose up -d
cd bots
docker compose -f docker-compose.bots.yml up -d
docker compose -f docker-compose.bots.yml logs -f
```

**Всё работает! 🚀**

