# 🚀 УчениЧОК - Деплой для НАЧИНАЮЩИХ (пошагово)

## 📖 ЧТО ВЫ БУДЕТЕ ДЕЛАТЬ

Вы установите **полную систему УчениЧОК** на сервер:
- 🌐 Веб-сайт (для создания тестов и прохождения)
- 🤖 2 Telegram бота (для работы через Telegram)

**Важно понимать:** 
- ❌ НЕ нужно устанавливать PostgreSQL вручную
- ❌ НЕ нужно устанавливать Redis вручную  
- ❌ НЕ нужно устанавливать Python вручную
- ❌ НЕ нужно настраивать Telegram ботов вручную

✅ **Docker сделает всё сам!** Docker - это программа, которая создаст "контейнеры" (как виртуальные компьютеры), и в них автоматически установит PostgreSQL, Redis, ваше приложение И ботов.

---

## 🎯 ЧТО ВАМ НУЖНО

### 1. **Сервер** (виртуальный компьютер в интернете)
- Где взять: Beget, Timeweb, DigitalOcean, Hetzner
- Минимум: 2GB RAM, 2 CPU, 20GB диск
- ОС: Ubuntu 20.04 или 22.04

### 2. **Домен** (адрес сайта)
- Например: `test.uchenichok.ru`
- В настройках домена должна быть **A-запись** → IP вашего сервера

### 3. **Telegram боты** (создайте заранее!)

**У вас уже есть:**
- Основной бот: `@uchenichok_test_bot`
- Бот авторизации: `@uchenichok_auth_test_bot`

Токены уже в конфигурации, ничего делать не нужно! ✅

### 4. **Данные для настройки**
- Пароль от почты `noreply@uchenichok.ru`
- API ключ DeepSeek (для AI генерации тестов)
- Ваш домен

**Всё остальное (пароли БД, токены ботов) уже сгенерировано!**

---

## 📝 ПОШАГОВАЯ ИНСТРУКЦИЯ

---

## ЧАСТЬ 1: ПОДГОТОВКА ВАШЕГО КОМПЬЮТЕРА (Windows)

### Шаг 1.1: Создайте репозиторий на GitHub

**Что это:** GitHub - это сайт где хранится ваш код. Оттуда вы его скопируете на сервер.

1. Зайдите на https://github.com
2. Войдите в свой аккаунт (или создайте новый)
3. Нажмите зеленую кнопку **"New"** (или "New repository")
4. Назовите репозиторий: `uchenichok`
5. **ВАЖНО:** НЕ ставьте галочку "Initialize with README"
6. Нажмите **"Create repository"**
7. Скопируйте URL который появится (типа `https://github.com/ВАШ_ПОЛЬЗОВАТЕЛЬ/uchenichok.git`)

### Шаг 1.2: Отправьте код на GitHub

**Откройте PowerShell:**
- Нажмите `Win + X`
- Выберите "Windows PowerShell" или "Terminal"

**Введите команды (по одной, нажимая Enter после каждой):**

```powershell
# Переходим в папку с проектом
cd C:\uchenichok\uchenichok

# Инициализируем Git (создаем локальный репозиторий)
git init

# Добавляем все файлы
git add .

# Создаем первый "снимок" кода
git commit -m "Initial commit - УчениЧОК"

# Связываем с GitHub (ЗАМЕНИТЕ URL на свой!)
git remote add origin https://github.com/ВАШ_ПОЛЬЗОВАТЕЛЬ/uchenichok.git

# Отправляем код на GitHub
git push -u origin main
```

**Если просит логин/пароль GitHub:**
- Используйте Personal Access Token вместо пароля
- Как создать: GitHub → Settings → Developer settings → Personal access tokens → Generate new token

✅ **Готово!** Ваш код теперь на GitHub.

---

## ЧАСТЬ 2: РАБОТА НА СЕРВЕРЕ

### Шаг 2.1: Подключаемся к серверу

**Что это:** SSH - это способ управлять удаленным компьютером через командную строку.

**На Windows используйте:**
- PowerShell (встроенный)
- Или скачайте **PuTTY** (если PowerShell не работает)

**В PowerShell введите:**
```bash
ssh root@192.168.1.100
```
**ЗАМЕНИТЕ `192.168.1.100` на IP вашего сервера!**

Введите пароль когда попросит (пароль не видно при вводе - это нормально).

**После успешного входа увидите что-то вроде:**
```
root@server:~#
```

✅ **Вы подключены к серверу!** Теперь все команды вводите там.

---

### Шаг 2.2: Обновляем систему

**Что это делает:** Обновляет Ubuntu до последних версий (как Windows Update).

```bash
apt update && apt upgrade -y
```

**Разбор команды:**
- `apt update` - обновить список доступных программ
- `apt upgrade -y` - установить обновления (флаг `-y` означает "да на все вопросы")
- `&&` - выполнить вторую команду после первой

**Это займет 3-5 минут.** Ждите пока не появится снова `root@server:~#`

---

### Шаг 2.3: Устанавливаем Git

**Что это:** Git - программа для работы с репозиториями (чтобы скачать код с GitHub).

```bash
apt install git -y
```

**Проверяем что установилось:**
```bash
git --version
```

Должно показать что-то вроде: `git version 2.34.1`

---

### Шаг 2.4: Устанавливаем Docker

**Что это:** Docker - программа которая автоматически установит и запустит PostgreSQL, Redis, ваше приложение, Nginx и ботов в "контейнерах" (изолированных средах).

**⚠️ ВАЖНО:** После установки Docker, вам НЕ нужно устанавливать PostgreSQL, Redis, Python - Docker сделает это сам!

```bash
curl -fsSL https://get.docker.com | sh
```

**Разбор команды:**
- `curl` - программа для скачивания из интернета
- `-fsSL` - флаги (скачать тихо, следовать редиректам)
- `https://get.docker.com` - официальный скрипт установки Docker
- `| sh` - сразу выполнить скачанный скрипт

**Это займет 2-3 минуты.**

**Проверяем что Docker установился:**
```bash
docker --version
docker compose version
```

**Должно показать:**
```
Docker version 24.0.7, build ...
Docker Compose version v2.21.0
```

✅ **Docker установлен!** Теперь у вас есть "движок" для запуска контейнеров.

---

### Шаг 2.5: Настраиваем Firewall (ВАЖНО для безопасности!)

**Что это:** Firewall - это "стена", которая блокирует все входящие соединения, кроме разрешенных портов.

**⚠️ КРИТИЧЕСКИ ВАЖНО выполнить ВСЕ команды по порядку!**

```bash
# СНАЧАЛА разрешаем SSH (порт 22), иначе потеряете доступ!
ufw allow 22/tcp

# Проверяем что SSH разрешен ПЕРЕД включением firewall
ufw status

# Теперь разрешаем веб-сайт
ufw allow 80/tcp    # HTTP (незащищенный)
ufw allow 443/tcp   # HTTPS (защищенный)

# Включаем firewall (флаг --force = не спрашивать подтверждение)
ufw --force enable

# Проверяем что всё разрешено
ufw status
```

**Должны увидеть:**
```
Status: active

To                         Action      From
--                         ------      ----
22/tcp                     ALLOW       Anywhere
80/tcp                     ALLOW       Anywhere
443/tcp                    ALLOW       Anywhere
```

**❓ А как же Telegram боты?**
Ботам НЕ нужны открытые порты! Они работают изнутри сервера и сами подключаются к Telegram через HTTPS (порт 443 исходящий, он всегда открыт).

**⚠️ ПОДВОДНЫЙ КАМЕНЬ:** Если вы забудете разрешить порт 22 ПЕРЕД включением firewall, вы потеряете доступ по SSH! Придется заходить через веб-консоль хостинга.

---

### Шаг 2.6: Клонируем проект с GitHub

**Что это делает:** Скачивает ваш код с GitHub на сервер.

```bash
# Создаем папку и переходим в нее
mkdir -p /opt
cd /opt

# Клонируем репозиторий (ЗАМЕНИТЕ URL на свой!)
git clone https://github.com/ВАШ_ПОЛЬЗОВАТЕЛЬ/uchenichok.git

# Переходим в папку проекта
cd uchenichok

# Проверяем что файлы на месте
ls -la
```

**Должны увидеть список файлов:**
```
docker-compose.yml
Dockerfile
env.production.TEMPLATE
bots/
nginx/
web/
...
```

✅ **Код скачан на сервер!**

---

### Шаг 2.7: Создаем файл с настройками (.env)

**Что это:** Файл `.env` содержит все пароли и настройки. Docker будет читать его при запуске.

**Я УЖЕ СГЕНЕРИРОВАЛ пароли для вас!** Они в файле `env.production.TEMPLATE`.

**⚠️ ВНИМАНИЕ:** Токены ваших Telegram ботов УЖЕ там! Ничего менять не нужно!

```bash
# Копируем готовый файл с паролями
cp env.production.TEMPLATE .env

# Открываем для редактирования
nano .env
```

**Откроется текстовый редактор nano.**

**Вы увидите файл с таким содержимым:**
```env
# PostgreSQL (ПАРОЛИ УЖЕ СГЕНЕРИРОВАНЫ!)
POSTGRES_PASSWORD=luXgwhhhM0Sl6Mf6ezibGJQ7ebwLszJ4wHASRRF7qm8
REDIS_PASSWORD=TfJBBIMxC_DROTNYm3JtQ5KXx9Dd5Pi5rCB6qPGqqjY
SECRET_KEY=c7a71793d03be0e8f63f626fcfba648e13ecbfc217969963e0ba0adea72a3c06

# Email (ЗАМЕНИТЕ!)
SMTP_PASSWORD=ВАШ_ПАРОЛЬ_ОТ_ПОЧТЫ_ЗДЕСЬ

# AI (ЗАМЕНИТЕ!)
DEEPSEEK_API_KEY=ВАШ_API_КЛЮЧ_DEEPSEEK_ЗДЕСЬ

# Telegram боты (УЖЕ НАСТРОЕНЫ!)
BOT_TOKEN=8509134983:AAEpx4RIrBQlj-2nlWV3i0ZeAuBDq1bOpzU
AUTH_BOT_TOKEN=8318761634:AAFdvQ_3KdY5DpFukBreFZavZ94RKHxEHPU

# Domain (ЗАМЕНИТЕ если не test.uchenichok.ru!)
DOMAIN=test.uchenichok.ru
WEB_APP_URL=https://test.uchenichok.ru
```

**ЗАМЕНИТЕ только 3 строки:**
1. `SMTP_PASSWORD=` - вставьте пароль от почты `noreply@uchenichok.ru`
2. `DEEPSEEK_API_KEY=` - вставьте API ключ DeepSeek
3. `DOMAIN=` и `WEB_APP_URL=` - если у вас другой домен, замените

**✅ Токены ботов УЖЕ там! Не нужно ничего менять!**

**Как редактировать в nano:**
- Стрелками перемещайтесь по тексту
- Просто печатайте чтобы редактировать
- Удаляйте текст кнопкой `Backspace` или `Delete`

**Как сохранить и выйти:**
1. Нажмите `Ctrl + X` (выход)
2. Нажмите `Y` (да, сохранить)
3. Нажмите `Enter` (подтвердить имя файла)

✅ **Файл .env создан!** Все пароли БД и токены ботов уже там!

---

### Шаг 2.8: Настраиваем домен в Nginx

**Что это:** Nginx - это веб-сервер (как Apache). Ему нужно сказать на каком домене работать.

```bash
nano nginx/conf.d/uchenichok.conf
```

**В nano нажмите `Ctrl + W` (поиск) и найдите:**
```
test.uchenichok.ru
```

**Замените на ваш домен во ВСЕХ местах (их 3-4 штуки).**

**Как искать дальше:**
- После замены первого, снова нажмите `Ctrl + W`
- Введите снова `test.uchenichok.ru`
- Замените
- Повторяйте пока не найдете все

**ВАЖНО: Также временно закомментируйте SSL:**

Найдите строки (примерно 36-37):
```nginx
ssl_certificate /etc/letsencrypt/live/test.uchenichok.ru/fullchain.pem;
ssl_certificate_key /etc/letsencrypt/live/test.uchenichok.ru/privkey.pem;
```

Добавьте `#` в начало каждой строки:
```nginx
# ssl_certificate /etc/letsencrypt/live/test.uchenichok.ru/fullchain.pem;
# ssl_certificate_key /etc/letsencrypt/live/test.uchenichok.ru/privkey.pem;
```

**Сохраните:** `Ctrl + X`, `Y`, `Enter`

**⚠️ ПОДВОДНЫЙ КАМЕНЬ:** Если забудете закомментировать SSL на этом этапе, Nginx не запустится! SSL сертификата еще нет, он будет получен позже.

---

### Шаг 2.9: Создаем папки для логов

**Что это:** Папки где будут храниться логи (записи о работе) и SSL сертификаты.

```bash
mkdir -p logs certbot/conf certbot/www
```

**Разбор:**
- `mkdir` - создать папку
- `-p` - создать все промежуточные папки если их нет
- Создаются 3 папки: `logs/`, `certbot/conf/`, `certbot/www/`

---

### Шаг 2.10: ЗАПУСКАЕМ ВЕБ-ПРИЛОЖЕНИЕ!

**Что произойдет:** Docker скачает образы (шаблоны) PostgreSQL, Redis, Nginx, Python и создаст из них контейнеры. Автоматически установит все зависимости, создаст базу данных, запустит ваше приложение.

```bash
docker compose up -d
```

**Разбор команды:**
- `docker compose` - команда для работы с несколькими контейнерами
- `up` - запустить
- `-d` - в фоновом режиме (detached, чтобы не занимать терминал)

**⏳ ЭТО ЗАЙМЕТ 3-5 МИНУТ ПЕРВЫЙ РАЗ!**

Docker будет:
1. ✅ Скачивать образ PostgreSQL 15 (~80MB)
2. ✅ Скачивать образ Redis 7 (~30MB)
3. ✅ Скачивать образ Nginx (~20MB)
4. ✅ Собирать ваше приложение (устанавливать Python зависимости)
5. ✅ Запускать все 4-5 контейнеров

**Вы увидите что-то вроде:**
```
[+] Running 5/5
 ✔ Network uchenichok_network      Created
 ✔ Container uchenichok_postgres   Started
 ✔ Container uchenichok_redis      Started
 ✔ Container uchenichok_web        Started
 ✔ Container uchenichok_nginx      Started
```

---

### Шаг 2.11: Проверяем что веб-приложение запустилось

```bash
docker compose ps
```

**Должны увидеть 4-5 контейнеров со статусом "Up" или "Up (healthy)":**
```
NAME                    STATUS
uchenichok_postgres     Up (healthy)
uchenichok_redis        Up (healthy)
uchenichok_web          Up (healthy)
uchenichok_nginx        Up
```

**Смотрим логи приложения:**
```bash
docker compose logs web
```

**Ищите эти строки (означают что всё хорошо):**
```
✅ Connecting to PostgreSQL...
✅ Database initialized
```

**Чтобы выйти из логов, нажмите `Ctrl + C`**

**⚠️ ПОДВОДНЫЙ КАМЕНЬ:** Если видите ошибки типа "Cannot connect to database" - подождите 30 секунд и проверьте снова. PostgreSQL нужно время на инициализацию.

---

### Шаг 2.12: Проверяем в браузере (HTTP, без SSL)

**На своем компьютере откройте браузер и введите:**
```
http://ваш-домен.ru
```

**Должна открыться главная страница УчениЧОК!**

⚠️ Пока без зеленого замочка (без HTTPS), но это нормально - мы получим SSL на следующем шаге.

**⚠️ ПОДВОДНЫЙ КАМЕНЬ:** Если страница не открывается:
- Проверьте что DNS A-запись настроена: `ping ваш-домен.ru`
- Проверьте что firewall разрешает порт 80: `ufw status`
- Проверьте что Nginx работает: `docker compose ps nginx`

---

### Шаг 2.13: Получаем SSL сертификат (HTTPS)

**Что это:** SSL сертификат делает соединение защищенным (появится зеленый замочек 🔒 в браузере).

**Вернитесь в терминал на сервере и введите:**

```bash
docker compose run --rm certbot certonly \
  --webroot \
  --webroot-path=/var/www/certbot \
  --email admin@uchenichok.ru \
  --agree-tos \
  --no-eff-email \
  -d ваш-домен.ru
```

**⚠️ ЗАМЕНИТЕ `ваш-домен.ru` на ваш реальный домен!**

**Разбор команды:**
- `docker compose run` - запустить контейнер
- `--rm` - удалить контейнер после выполнения
- `certbot` - имя контейнера
- `certonly` - только получить сертификат
- `--webroot` - метод проверки домена (через веб-сервер)
- `--webroot-path=/var/www/certbot` - где certbot создаст файлы для проверки
- `--email admin@uchenichok.ru` - ваш email (можно поменять)
- `--agree-tos` - согласие с условиями Let's Encrypt
- `--no-eff-email` - не подписываться на рассылку EFF
- `-d ваш-домен.ru` - для какого домена получить сертификат

**Если успешно, увидите:**
```
Congratulations! Your certificate and chain have been saved at:
/etc/letsencrypt/live/ваш-домен.ru/fullchain.pem
```

✅ **SSL сертификат получен!**

**⚠️ ПОДВОДНЫЙ КАМЕНЬ:** Если ошибка "Failed to verify domain":
- Проверьте что сайт доступен по HTTP: `curl http://ваш-домен.ru`
- Проверьте DNS: `ping ваш-домен.ru`
- Убедитесь что порт 80 открыт: `ufw status`

---

### Шаг 2.14: Включаем SSL в Nginx

**Теперь нужно раскомментировать строки SSL в конфигурации Nginx:**

```bash
nano nginx/conf.d/uchenichok.conf
```

**Найдите строки которые вы закомментировали (с `#` в начале):**
```nginx
# ssl_certificate /etc/letsencrypt/live/ваш-домен.ru/fullchain.pem;
# ssl_certificate_key /etc/letsencrypt/live/ваш-домен.ru/privkey.pem;
```

**УБЕРИТЕ `#` в начале:**
```nginx
ssl_certificate /etc/letsencrypt/live/ваш-домен.ru/fullchain.pem;
ssl_certificate_key /etc/letsencrypt/live/ваш-домен.ru/privkey.pem;
```

**⚠️ ВАЖНО:** Проверьте что в пути указан ВАШ домен!

**Сохраните:** `Ctrl + X`, `Y`, `Enter`

**Перезапускаем Nginx чтобы применить изменения:**
```bash
docker compose restart nginx
```

---

### Шаг 2.15: Проверяем HTTPS

**Откройте браузер и введите (с HTTPS!):**
```
https://ваш-домен.ru
```

**Должны увидеть:**
- ✅ Зеленый замочек 🔒 в адресной строке
- ✅ Главная страница УчениЧОК

✅ **ВЕБ-ПРИЛОЖЕНИЕ РАБОТАЕТ!**

---

### Шаг 2.16: ЗАПУСКАЕМ TELEGRAM БОТОВ! 🤖

**Что это:** Сейчас мы запустим 2 Telegram бота:
1. **Основной бот** (@uchenichok_test_bot) - для создания тестов
2. **Бот авторизации** (@uchenichok_auth_test_bot) - для входа через Telegram

**⚠️ ВАЖНО:** Боты уже настроены! Токены в `.env`, всё готово к запуску!

**Переходим в папку с ботами:**
```bash
cd /opt/uchenichok/bots
```

**Запускаем ботов:**
```bash
docker compose -f docker-compose.bots.yml up -d
```

**Что происходит:**
- Docker создаст 2 контейнера для ботов
- Установит все зависимости (aiogram, requests)
- Запустит оба бота в фоновом режиме
- Боты автоматически подключатся к вашему веб-приложению

**Это займет 1-2 минуты первый раз.**

**Проверяем статус:**
```bash
docker compose -f docker-compose.bots.yml ps
```

**Должны увидеть:**
```
NAME                        STATUS
uchenichok_main_bot         Up
uchenichok_auth_bot         Up
```

**Смотрим логи ботов:**
```bash
docker compose -f docker-compose.bots.yml logs
```

**Ищите эти строки:**
```
main_bot    | Starting УчениЧОК bot...
auth_bot    | Starting УчениЧОК Auth bot...
```

**Не должно быть ошибок!**

**Чтобы выйти из логов, нажмите `Ctrl + C`**

**⚠️ ПОДВОДНЫЙ КАМЕНЬ:** Если видите ошибку "Cannot connect to API":
- Проверьте что `WEB_APP_URL` в `.env` правильный
- Проверьте что веб-приложение работает: `curl https://ваш-домен.ru`
- Подождите 30 секунд и перезапустите: `docker compose -f docker-compose.bots.yml restart`

---

### Шаг 2.17: Проверяем ботов в Telegram

**На своем телефоне откройте Telegram и найдите ботов:**

**1. Основной бот:**
```
https://t.me/uchenichok_test_bot
```
Напишите: `/start`

**Должен ответить:**
```
👋 Привет!
Добро пожаловать в УчениЧОК...
```

**2. Бот авторизации:**
```
https://t.me/uchenichok_auth_test_bot
```
Напишите: `/start`

**Должен ответить:**
```
👋 Привет!
Это бот для авторизации в системе УчениЧОК...
```

✅ **Если боты отвечают - ВСЁ РАБОТАЕТ!**

**⚠️ ПОДВОДНЫЙ КАМЕНЬ:** Если боты не отвечают:
1. Проверьте логи: `docker compose -f docker-compose.bots.yml logs`
2. Проверьте что контейнеры запущены: `docker compose -f docker-compose.bots.yml ps`
3. Проверьте токены в `.env`: `cat /opt/uchenichok/.env | grep BOT_TOKEN`
4. Перезапустите: `docker compose -f docker-compose.bots.yml restart`

---

## 🎉 ПОЗДРАВЛЯЮ! ВЫ СДЕЛАЛИ ЭТО!

Ваша система УчениЧОК полностью работает:
- ✅ Веб-сайт: `https://ваш-домен.ru`
- ✅ Основной бот: `@uchenichok_test_bot`
- ✅ Бот авторизации: `@uchenichok_auth_test_bot`
- ✅ PostgreSQL база данных (автоматически установлена Docker)
- ✅ Redis кэш (автоматически установлен Docker)
- ✅ Nginx веб-сервер (автоматически установлен Docker)
- ✅ HTTPS защита (зеленый замочек)
- ✅ Firewall настроен (защита сервера)

**Docker сделал всё сам - вы НЕ устанавливали PostgreSQL, Redis, Python, Nginx вручную!**

---

## 📊 ЧТО ВНУТРИ (для понимания)

### Веб-приложение (5 контейнеров):

1. **`uchenichok_postgres`** - PostgreSQL 15 база данных
2. **`uchenichok_redis`** - Redis 7 кэш
3. **`uchenichok_web`** - ваше Flask приложение на Python
4. **`uchenichok_nginx`** - Nginx веб-сервер
5. **`uchenichok_certbot`** - Certbot для SSL (работает фоном)

### Telegram боты (2 контейнера):

6. **`uchenichok_main_bot`** - Основной бот для работы с тестами
7. **`uchenichok_auth_bot`** - Бот для авторизации

Всего **7 контейнеров** работают вместе!

---

## 🔧 ПОЛЕЗНЫЕ КОМАНДЫ

### Веб-приложение:

```bash
# В папке /opt/uchenichok

# Статус всех контейнеров
docker compose ps

# Логи приложения (в реальном времени)
docker compose logs -f web

# Логи базы данных
docker compose logs postgres

# Логи Nginx
docker compose logs nginx

# Все логи сразу
docker compose logs -f

# Перезапустить всё
docker compose restart

# Перезапустить только приложение
docker compose restart web

# Остановить всё
docker compose down

# Запустить снова
docker compose up -d
```

### Telegram боты:

```bash
# В папке /opt/uchenichok/bots

# Статус ботов
docker compose -f docker-compose.bots.yml ps

# Логи обоих ботов
docker compose -f docker-compose.bots.yml logs -f

# Логи только основного бота
docker compose -f docker-compose.bots.yml logs main_bot

# Логи только бота авторизации
docker compose -f docker-compose.bots.yml logs auth_bot

# Перезапустить ботов
docker compose -f docker-compose.bots.yml restart

# Остановить ботов
docker compose -f docker-compose.bots.yml down

# Запустить ботов
docker compose -f docker-compose.bots.yml up -d
```

### База данных:

```bash
# Подключиться к PostgreSQL
docker compose exec postgres psql -U uchenichok -d uchenichok_db

# Внутри базы данных можно:
\dt                           # Посмотреть таблицы
SELECT * FROM teachers;       # Посмотреть преподавателей
SELECT * FROM tests;          # Посмотреть тесты
\q                            # Выйти

# Создать бэкап базы
docker compose exec postgres pg_dump -U uchenichok uchenichok_db > backup_$(date +%Y%m%d).sql

# Восстановить из бэкапа
cat backup_20241115.sql | docker compose exec -T postgres psql -U uchenichok uchenichok_db
```

### Firewall:

```bash
# Посмотреть статус
ufw status

# Добавить порт (если нужно)
ufw allow 8080/tcp

# Удалить порт
ufw delete allow 8080/tcp

# Отключить firewall (НЕ РЕКОМЕНДУЕТСЯ!)
ufw disable
```

---

## 🆘 ЧТО ДЕЛАТЬ ЕСЛИ ЧТО-ТО ПОШЛО НЕ ТАК

### ❌ Веб-приложение: "502 Bad Gateway" в браузере

```bash
# Смотрим логи приложения
docker compose logs web

# Если видите ошибки - перезапускаем
docker compose restart web nginx

# Если не помогло - полная переустановка
docker compose down
docker compose up -d
```

### ❌ Веб-приложение: Контейнеры не запускаются

```bash
# Смотрим что случилось
docker compose logs

# Проверяем файл .env
cat .env

# Перезапускаем с нуля
docker compose down -v
docker compose up -d
```

### ❌ Веб-приложение: "Cannot connect to database"

```bash
# Проверяем что PostgreSQL работает
docker compose ps postgres
docker compose logs postgres

# Перезапускаем базу
docker compose restart postgres
sleep 10
docker compose restart web
```

### ❌ Веб-приложение: SSL сертификат не получается

```bash
# Проверяем что домен доступен
ping ваш-домен.ru

# Проверяем что HTTP работает
curl http://ваш-домен.ru

# Пробуем получить сертификат снова с флагом --force-renewal
docker compose run --rm certbot certonly \
  --webroot --webroot-path=/var/www/certbot \
  --email admin@uchenichok.ru \
  --agree-tos --force-renewal \
  -d ваш-домен.ru
```

### ❌ Telegram боты: Не отвечают

```bash
# Смотрим логи ботов
cd /opt/uchenichok/bots
docker compose -f docker-compose.bots.yml logs

# Проверяем что контейнеры запущены
docker compose -f docker-compose.bots.yml ps

# Проверяем токены в .env
cd /opt/uchenichok
cat .env | grep BOT_TOKEN

# Перезапускаем ботов
cd bots
docker compose -f docker-compose.bots.yml restart

# Если не помогло - пересоздаем
docker compose -f docker-compose.bots.yml down
docker compose -f docker-compose.bots.yml up -d
```

### ❌ Telegram боты: Ошибка "Cannot connect to API"

```bash
# Проверяем WEB_APP_URL в .env
cat .env | grep WEB_APP_URL

# Должно быть:
WEB_APP_URL=https://ваш-домен.ru

# Если нет или неправильно - исправляем
nano .env
# Добавьте: WEB_APP_URL=https://ваш-домен.ru

# Перезапускаем ботов
cd bots
docker compose -f docker-compose.bots.yml restart
```

### ❌ Firewall: "Нет доступа по SSH"

Если вы случайно заблокировали себя:
1. Зайдите через веб-консоль вашего хостинга
2. Выполните: `ufw allow 22/tcp`
3. Или отключите firewall: `ufw disable` (потом включите обратно!)

### ❌ Firewall: Проверка портов

```bash
# Посмотреть какие порты открыты
ufw status

# Посмотреть какие программы слушают порты
netstat -tulpn | grep LISTEN

# Проверить конкретный порт снаружи (с вашего компа)
telnet ВАШ_IP 80
telnet ВАШ_IP 443
```

---

## 🔄 КАК ОБНОВИТЬ ПРИЛОЖЕНИЕ В БУДУЩЕМ

Когда вы измените код и захотите обновить:

```bash
# Подключаемся к серверу
ssh root@ВАШ_IP

# Переходим в папку проекта
cd /opt/uchenichok

# Скачиваем новый код с GitHub
git pull

# Останавливаем старые контейнеры
docker compose down
cd bots
docker compose -f docker-compose.bots.yml down
cd ..

# Собираем заново (с новым кодом)
docker compose build --no-cache
cd bots
docker compose -f docker-compose.bots.yml build --no-cache
cd ..

# Запускаем
docker compose up -d
cd bots
docker compose -f docker-compose.bots.yml up -d
cd ..

# Проверяем логи
docker compose logs -f web
```

---

## 📝 ВАЖНЫЕ ЗАМЕТКИ

### 🔐 Безопасность:

1. **Файл `.env` НИКОГДА не загружайте на GitHub!**
   - Там пароли от базы данных и токены ботов
   - Файл `.gitignore` уже настроен - `.env` не попадет в Git

2. **Пароли уже безопасные:**
   - Я сгенерировал их криптографически безопасно
   - POSTGRES_PASSWORD: 43 символа
   - REDIS_PASSWORD: 43 символа
   - SECRET_KEY: 64 символа

3. **Токены ботов в .env:**
   - BOT_TOKEN для основного бота
   - AUTH_BOT_TOKEN для бота авторизации
   - Никому не показывайте `.env`!

4. **Сделайте копию `.env`:**
   ```bash
   # На сервере
   cp .env .env.backup
   
   # Скачайте на свой компьютер
   # В PowerShell на Windows:
   scp root@ВАШ_IP:/opt/uchenichok/.env C:\backup\
   ```

### 🛡️ Firewall - КРИТИЧЕСКИ ВАЖНО:

1. **ВСЕГДА** разрешайте порт 22 ПЕРЕД включением firewall!
2. **НЕ НУЖНО** открывать порты для ботов - они работают изнутри
3. Порты 80 и 443 нужны только для веб-сайта
4. Проверяйте статус: `ufw status`

### 🤖 Telegram боты:

1. **Боты работают через API** - не прямой доступ к БД
2. **WEB_APP_URL должен быть доступен** - боты подключаются к вашему сайту
3. **Не редактируйте токены** - они уже правильные в `.env`
4. Если боты не работают - сначала проверьте что веб-приложение работает

---

## ✅ ЧЕКЛИСТ ПОСЛЕ УСТАНОВКИ

Проверьте что всё работает:

### Веб-приложение:
- [ ] Все контейнеры запущены: `docker compose ps`
- [ ] Сайт открывается: `https://ваш-домен.ru`
- [ ] Зеленый замочек в браузере (HTTPS)
- [ ] Можно зарегистрироваться как преподаватель
- [ ] Можно войти в аккаунт
- [ ] Можно создать тестовый тест
- [ ] Email приходят на почту
- [ ] Нет ошибок в логах: `docker compose logs web`

### Telegram боты:
- [ ] Контейнеры ботов запущены: `cd bots && docker compose -f docker-compose.bots.yml ps`
- [ ] Основной бот отвечает: https://t.me/uchenichok_test_bot → `/start`
- [ ] Бот авторизации отвечает: https://t.me/uchenichok_auth_test_bot → `/start`
- [ ] Нет ошибок в логах: `docker compose -f docker-compose.bots.yml logs`
- [ ] Можно создать тест через бота
- [ ] Авторизация через Telegram работает

### Безопасность:
- [ ] Firewall включен: `ufw status` показывает "Status: active"
- [ ] Порт 22 разрешен (SSH)
- [ ] Порт 80 разрешен (HTTP)
- [ ] Порт 443 разрешен (HTTPS)
- [ ] Файл `.env` скопирован в бэкап

---

## 📞 ПОДДЕРЖКА

Если что-то не работает:

1. **Веб-приложение:** Смотрите логи: `docker compose logs web`
2. **Боты:** Смотрите логи: `cd bots && docker compose -f docker-compose.bots.yml logs`
3. **База данных:** Смотрите логи: `docker compose logs postgres`
4. **Firewall:** Проверяйте статус: `ufw status`
5. **Общие проблемы:** Читайте раздел "ЧТО ДЕЛАТЬ ЕСЛИ ЧТО-ТО ПОШЛО НЕ ТАК" выше

---

## 🎯 ИТОГОВАЯ СТРУКТУРА

```
/opt/uchenichok/
├── docker-compose.yml          ← Веб-приложение (5 контейнеров)
├── .env                        ← ВСЕ настройки и пароли!
├── web/                        ← Код приложения
├── nginx/                      ← Конфигурация веб-сервера
├── bots/                       ← Telegram боты
│   ├── docker-compose.bots.yml ← Боты (2 контейнера)
│   ├── bot.py                  ← Основной бот
│   └── auth_bot.py             ← Бот авторизации
├── logs/                       ← Логи приложения
└── certbot/                    ← SSL сертификаты
```

**Всего 7 контейнеров работают вместе!**

---

## 🎉 ГОТОВО!

Ваша система УчениЧОК полностью развернута и работает!

**Ссылки:**
- 🌐 Сайт: https://ваш-домен.ru
- 🤖 Основной бот: https://t.me/uchenichok_test_bot
- 🤖 Бот авторизации: https://t.me/uchenichok_auth_test_bot

**Следующие шаги:**
1. Зарегистрируйтесь как преподаватель на сайте
2. Создайте первый тест
3. Попробуйте ботов в Telegram
4. Настройте автоматические бэкапы (рекомендуется)
5. Настройте мониторинг (опционально)

**ГОТОВО! Удачи с вашим проектом! 🚀**
