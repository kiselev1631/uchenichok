# ⚡ Быстрый чеклист деплоя

## ✅ Чек-лист: что нужно сделать

### Подготовка (на своем компе)

- [ ] Есть сервер (VPS с Ubuntu)
- [ ] Есть домен/поддомен (test.uchenichok.ru)
- [ ] DNS A-запись настроена (домен → IP сервера)
- [ ] Есть пароль от email noreply@uchenichok.ru
- [ ] Есть DeepSeek API ключ
- [ ] Есть Telegram bot token

### На сервере (по порядку)

```bash
# 1. Подключаемся
ssh root@IP_СЕРВЕРА

# 2. Устанавливаем Docker
curl -fsSL https://get.docker.com | sh

# 3. Клонируем проект
cd /opt
git clone https://github.com/YOUR_REPO/uchenichok.git
cd uchenichok

# 4. Создаем .env
nano .env
# Вставляем конфиг (см. ниже)

# 5. Генерируем SECRET_KEY
python3 -c "import secrets; print(secrets.token_hex(32))"
# Копируем и вставляем в .env

# 6. Настраиваем домен в Nginx
nano nginx/conf.d/uchenichok.conf
# Меняем test.uchenichok.ru на свой домен

# 7. ВРЕМЕННО комментируем SSL (добавляем # перед строками)
nano nginx/conf.d/uchenichok.conf
# Строки 17-18: ssl_certificate...

# 8. Firewall
ufw allow 22/tcp && ufw allow 80/tcp && ufw allow 443/tcp && ufw --force enable

# 9. Создаем папки
mkdir -p logs certbot/conf certbot/www

# 10. ЗАПУСК!
docker compose up -d

# 11. Проверяем
docker compose ps
docker compose logs -f web
# Должно быть: "✅ Database initialized"

# 12. Получаем SSL
docker compose run --rm certbot certonly \
  --webroot --webroot-path=/var/www/certbot \
  --email admin@uchenichok.ru --agree-tos \
  -d ВАШ_ДОМЕН.ru

# 13. Раскомментируем SSL в nginx
nano nginx/conf.d/uchenichok.conf
# Убираем # перед ssl_certificate

# 14. Перезапускаем nginx
docker compose restart nginx

# 15. ГОТОВО!
# Открываем в браузере: https://ВАШ_ДОМЕН.ru
```

---

## 📝 Шаблон .env файла

```env
# PostgreSQL
POSTGRES_DB=uchenichok_db
POSTGRES_USER=uchenichok
POSTGRES_PASSWORD=СЛОЖНЫЙ_ПАРОЛЬ_123

# Redis  
REDIS_PASSWORD=ДРУГОЙ_ПАРОЛЬ_456

# Flask
SECRET_KEY=ГЕНЕРИРУЕМ_ЧЕРЕЗ_python3
FLASK_ENV=production
DATABASE_URL=postgresql://uchenichok:СЛОЖНЫЙ_ПАРОЛЬ_123@postgres:5432/uchenichok_db

# Email
SMTP_SERVER=mail.beget.com
SMTP_PORT=587
SMTP_USERNAME=noreply@uchenichok.ru
SMTP_PASSWORD=ПАРОЛЬ_ОТ_ПОЧТЫ
FROM_EMAIL=noreply@uchenichok.ru

# AI
DEEPSEEK_API_KEY=ВАШ_КЛЮЧ

# Telegram
BOT_TOKEN=ВАШ_ТОКЕН

# Domain
DOMAIN=test.uchenichok.ru
```

---

## 🔧 Частые команды

```bash
# Статус
docker compose ps

# Логи
docker compose logs -f web

# Рестарт
docker compose restart

# Остановка
docker compose down

# Запуск
docker compose up -d

# База данных
docker compose exec postgres psql -U uchenichok -d uchenichok_db

# Бэкап
docker compose exec postgres pg_dump -U uchenichok uchenichok_db > backup.sql
```

---

## 🆘 Проблемы

| Проблема | Решение |
|----------|---------|
| 502 Gateway | `docker compose restart web nginx` |
| Не подключается к БД | `docker compose logs postgres` |
| SSL не работает | Проверить домен: `ping ваш-домен.ru` |
| Все сломалось | `docker compose down -v && docker compose up -d` |

---

**Детальная инструкция:** `DEPLOY_INSTRUKCIYA.md`

