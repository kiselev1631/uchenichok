FROM python:3.11-slim

# Установка системных зависимостей
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Рабочая директория
WORKDIR /app

# Копируем requirements
COPY requirements_production.txt .

# Устанавливаем Python зависимости
RUN pip install --no-cache-dir -r requirements_production.txt

# Копируем код приложения
COPY web /app/web
COPY config.py /app/

# Создаем директории
RUN mkdir -p /app/logs /app/web/auth_codes /app/web/sessions

# Порт приложения
EXPOSE 5000

# Healthcheck
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:5000/health || exit 1

# Запуск через Gunicorn
CMD ["gunicorn", \
     "--bind", "0.0.0.0:5000", \
     "--workers", "4", \
     "--threads", "2", \
     "--timeout", "120", \
     "--access-logfile", "/app/logs/access.log", \
     "--error-logfile", "/app/logs/error.log", \
     "--log-level", "info", \
     "--chdir", "/app/web", \
     "app:app"]

