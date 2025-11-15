FROM python:3.11-slim

WORKDIR /app

# Копируем requirements
COPY requirements.txt .

# Устанавливаем зависимости
RUN pip install --no-cache-dir -r requirements.txt

# Копируем боты
COPY *.py .

# Команда запуска (будет переопределена в docker-compose)
CMD ["python", "bot.py"]

