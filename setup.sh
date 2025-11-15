#!/bin/bash

# ============================================================
# УчениЧОК - Автоматическая установка
# ============================================================

set -e

echo "=========================================="
echo "🚀 УчениЧОК - Установка"
echo "=========================================="
echo ""

# Проверка прав root
if [ "$EUID" -ne 0 ]; then 
    echo "❌ Запустите скрипт с правами root: sudo ./setup.sh"
    exit 1
fi

# Проверка ОС
if [ ! -f /etc/os-release ]; then
    echo "❌ Неподдерживаемая ОС"
    exit 1
fi

source /etc/os-release
echo "✅ ОС: $PRETTY_NAME"
echo ""

# ============================================================
# 1. Установка Docker
# ============================================================

echo "📦 Проверка Docker..."
if ! command -v docker &> /dev/null; then
    echo "🔧 Установка Docker..."
    
    # Удаляем старые версии
    apt-get remove -y docker docker-engine docker.io containerd runc 2>/dev/null || true
    
    # Устанавливаем зависимости
    apt-get update
    apt-get install -y \
        ca-certificates \
        curl \
        gnupg \
        lsb-release
    
    # Добавляем GPG ключ Docker
    mkdir -p /etc/apt/keyrings
    curl -fsSL https://download.docker.com/linux/ubuntu/gpg | gpg --dearmor -o /etc/apt/keyrings/docker.gpg
    
    # Добавляем репозиторий
    echo \
      "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
      $(lsb_release -cs) stable" | tee /etc/apt/sources.list.d/docker.list > /dev/null
    
    # Устанавливаем Docker
    apt-get update
    apt-get install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin
    
    # Запускаем Docker
    systemctl enable docker
    systemctl start docker
    
    echo "✅ Docker установлен"
else
    echo "✅ Docker уже установлен: $(docker --version)"
fi

echo ""

# ============================================================
# 2. Установка Docker Compose
# ============================================================

echo "📦 Проверка Docker Compose..."
if ! docker compose version &> /dev/null; then
    echo "❌ Docker Compose не найден"
    echo "Установите вручную: https://docs.docker.com/compose/install/"
    exit 1
else
    echo "✅ Docker Compose: $(docker compose version)"
fi

echo ""

# ============================================================
# 3. Создание .env файла
# ============================================================

echo "⚙️ Настройка окружения..."

if [ ! -f .env ]; then
    echo "📝 Создаю .env файл..."
    cp .env.production.template .env
    
    # Генерируем случайные пароли
    SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_hex(32))")
    POSTGRES_PASSWORD=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))")
    REDIS_PASSWORD=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))")
    
    # Заменяем в .env
    sed -i "s/SECRET_KEY=.*/SECRET_KEY=$SECRET_KEY/" .env
    sed -i "s/POSTGRES_PASSWORD=.*/POSTGRES_PASSWORD=$POSTGRES_PASSWORD/g" .env
    sed -i "s/REDIS_PASSWORD=.*/REDIS_PASSWORD=$REDIS_PASSWORD/g" .env
    
    echo "✅ .env создан с случайными паролями"
    echo ""
    echo "⚠️  ВАЖНО: Отредактируйте .env и добавьте:"
    echo "   - SMTP_PASSWORD"
    echo "   - DEEPSEEK_API_KEY"
    echo "   - BOT_TOKEN"
    echo "   - DOMAIN (ваш поддомен)"
    echo ""
    echo "Откройте: nano .env"
    echo ""
    read -p "Нажмите Enter после редактирования .env..."
else
    echo "✅ .env уже существует"
fi

echo ""

# ============================================================
# 4. Настройка Nginx
# ============================================================

echo "🌐 Настройка Nginx..."
read -p "Введите ваш домен (например, test.uchenichok.ru): " DOMAIN

if [ ! -z "$DOMAIN" ]; then
    echo "📝 Обновляю конфигурацию Nginx для домена: $DOMAIN"
    sed -i "s/test\.uchenichok\.ru/$DOMAIN/g" nginx/conf.d/uchenichok.conf
    sed -i "s/DOMAIN=.*/DOMAIN=$DOMAIN/" .env
    echo "✅ Домен настроен: $DOMAIN"
else
    echo "⚠️  Домен не указан, используется test.uchenichok.ru"
fi

echo ""

# ============================================================
# 5. Создание директорий
# ============================================================

echo "📁 Создание директорий..."
mkdir -p logs certbot/conf certbot/www backups
chmod 755 logs certbot backups
chmod +x docker-entrypoint.sh
echo "✅ Директории созданы"

echo ""

# ============================================================
# 6. Настройка Firewall
# ============================================================

echo "🔥 Настройка Firewall..."
if command -v ufw &> /dev/null; then
    ufw --force enable
    ufw allow 22/tcp
    ufw allow 80/tcp
    ufw allow 443/tcp
    echo "✅ Firewall настроен"
else
    echo "⚠️  UFW не установлен, пропускаю настройку firewall"
fi

echo ""

# ============================================================
# 7. Запуск контейнеров
# ============================================================

echo "🚀 Запуск контейнеров..."
docker compose up -d

echo ""
echo "⏳ Ожидание запуска сервисов..."
sleep 10

echo ""
echo "📊 Статус сервисов:"
docker compose ps

echo ""

# ============================================================
# 8. SSL сертификат (опционально)
# ============================================================

echo "🔒 Настройка SSL сертификата..."
read -p "Получить SSL сертификат от Let's Encrypt? (y/n): " SSL_CHOICE

if [ "$SSL_CHOICE" = "y" ] || [ "$SSL_CHOICE" = "Y" ]; then
    read -p "Введите email для Let's Encrypt: " EMAIL
    
    if [ ! -z "$EMAIL" ] && [ ! -z "$DOMAIN" ]; then
        echo "📝 Получение сертификата для $DOMAIN..."
        
        docker compose run --rm certbot certonly \
            --webroot \
            --webroot-path=/var/www/certbot \
            --email $EMAIL \
            --agree-tos \
            --no-eff-email \
            -d $DOMAIN
        
        echo "✅ SSL сертификат получен"
        echo "🔄 Перезапуск Nginx..."
        docker compose restart nginx
    else
        echo "❌ Email или домен не указаны, пропускаю SSL"
    fi
fi

echo ""

# ============================================================
# 9. Проверка работоспособности
# ============================================================

echo "🧪 Проверка работоспособности..."
sleep 5

if curl -f http://localhost:5000/ > /dev/null 2>&1; then
    echo "✅ Приложение работает!"
else
    echo "⚠️  Приложение может быть еще не готово"
    echo "Проверьте логи: docker compose logs -f web"
fi

echo ""

# ============================================================
# Завершение
# ============================================================

echo "=========================================="
echo "✅ Установка завершена!"
echo "=========================================="
echo ""
echo "📌 Полезные команды:"
echo "   docker compose ps              # Статус сервисов"
echo "   docker compose logs -f web     # Логи приложения"
echo "   docker compose restart         # Перезапуск"
echo "   docker compose down            # Остановка"
echo ""

if [ ! -z "$DOMAIN" ]; then
    echo "🌐 Ваше приложение:"
    echo "   HTTP:  http://$DOMAIN"
    if [ "$SSL_CHOICE" = "y" ] || [ "$SSL_CHOICE" = "Y" ]; then
        echo "   HTTPS: https://$DOMAIN"
    fi
else
    echo "🌐 Ваше приложение: http://your-server-ip:80"
fi

echo ""
echo "📖 Документация: DEPLOYMENT_GUIDE.md"
echo ""
echo "🎉 Готово!"

