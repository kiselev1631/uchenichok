"""
Telegram бот для авторизации в УчениЧОК
Связывает Telegram аккаунт с веб-аккаунтом
"""
import asyncio
import logging
import json
import os
import sys
import requests
from datetime import datetime
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("auth_bot.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Токен бота авторизации из .env
AUTH_BOT_TOKEN = os.getenv('AUTH_BOT_TOKEN')
if not AUTH_BOT_TOKEN:
    logger.error("AUTH_BOT_TOKEN не найден в .env!")
    sys.exit(1)

# URL веб-приложения
WEB_APP_URL = os.getenv('WEB_APP_URL', 'https://uchenichok.ru')
API_URL = f"{WEB_APP_URL}/api"

# Директория для кодов авторизации (будет создана Docker или вручную)
AUTH_CODES_DIR = os.getenv('AUTH_CODES_DIR', '/app/web/auth_codes')
logger.info(f"Auth codes directory: {AUTH_CODES_DIR}")

def save_auth_code_file(auth_code, status='pending', telegram_id=None, name=None):
    """Сохранить файл с кодом авторизации"""
    code_data = {
        'status': status,
        'created_at': datetime.now().isoformat(),
        'telegram_id': telegram_id,
        'name': name
    }
    os.makedirs(AUTH_CODES_DIR, exist_ok=True)
    filepath = os.path.join(AUTH_CODES_DIR, f'{auth_code}.json')
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(code_data, f, ensure_ascii=False, indent=2)
        logger.info(f"Saved auth code file: {auth_code}")
        return True
    except Exception as e:
        logger.error(f"Error saving auth code file: {e}")
        return False

def load_auth_code_file(auth_code):
    """Загрузить файл с кодом авторизации"""
    filepath = os.path.join(AUTH_CODES_DIR, f'{auth_code}.json')
    if os.path.exists(filepath):
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading auth code file: {e}")
            return None
    return None

def cleanup_expired_codes():
    """Очистить истекшие коды (старше 10 минут)"""
    try:
        if not os.path.exists(AUTH_CODES_DIR):
            return
        
        now = datetime.now()
        for filename in os.listdir(AUTH_CODES_DIR):
            if filename.endswith('.json'):
                filepath = os.path.join(AUTH_CODES_DIR, filename)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    
                    created_at = datetime.fromisoformat(data.get('created_at', ''))
                    age = (now - created_at).total_seconds() / 60
                    
                    if age > 10:  # Старше 10 минут
                        os.remove(filepath)
                        logger.info(f"Removed expired auth code: {filename}")
                except Exception as e:
                    logger.error(f"Error processing {filename}: {e}")
    except Exception as e:
        logger.error(f"Error cleaning up codes: {e}")

bot = Bot(token=AUTH_BOT_TOKEN)
dp = Dispatcher()

@dp.message(Command("start"))
async def start_command(message: types.Message):
    """Обработка команды /start"""
    telegram_id = message.from_user.id
    name = message.from_user.full_name
    
    # Извлекаем код авторизации если есть
    args = message.text.split()
    if len(args) > 1:
        auth_code = args[1]
        await process_auth_code(message, auth_code)
        return
    
    # Обычный старт без кода
    welcome_text = f"""
👋 Привет, {name}!

Это бот для авторизации в системе УчениЧОК.

🔑 Как войти через Telegram:
1. Зайдите на сайт {WEB_APP_URL}
2. Нажмите "Войти через Telegram"
3. Отсканируйте QR-код или нажмите на кнопку
4. Вернитесь сюда - авторизация завершится автоматически

📱 Или используйте команду:
/auth <код>

ℹ️ Помощь: /help
"""
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🌐 Открыть сайт", url=WEB_APP_URL)],
        [InlineKeyboardButton(text="ℹ️ Помощь", callback_data="help")]
    ])
    
    await message.answer(welcome_text, reply_markup=keyboard)

@dp.message(Command("auth"))
async def auth_command(message: types.Message):
    """Обработка команды /auth <код>"""
    args = message.text.split()
    
    if len(args) < 2:
        await message.answer(
            "❌ Неверный формат команды.\n\n"
            "Использование: /auth <код>\n"
            "Код можно получить на сайте при попытке входа."
        )
        return
    
    auth_code = args[1]
    await process_auth_code(message, auth_code)

async def process_auth_code(message: types.Message, auth_code: str):
    """Обработка кода авторизации"""
    telegram_id = message.from_user.id
    name = message.from_user.full_name
    
    # Загружаем данные кода
    code_data = load_auth_code_file(auth_code)
    
    if not code_data:
        await message.answer(
            "❌ Код авторизации не найден или истек.\n\n"
            "Получите новый код на сайте и попробуйте снова."
        )
        return
    
    # Проверяем статус
    if code_data.get('status') == 'completed':
        await message.answer(
            "✅ Этот код уже использован.\n\n"
            "Если вы не авторизовались, получите новый код на сайте."
        )
        return
    
    # Завершаем авторизацию
    if save_auth_code_file(auth_code, status='completed', telegram_id=telegram_id, name=name):
        # Уведомляем API
        try:
            requests.post(
                f"{API_URL}/complete_auth_code",
                json={
                    'auth_code': auth_code,
                    'telegram_id': telegram_id,
                    'name': name
                },
                timeout=5
            )
        except Exception as e:
            logger.error(f"Error notifying API: {e}")
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🌐 Открыть сайт", url=WEB_APP_URL)]
        ])
        
        await message.answer(
            f"✅ Авторизация успешна!\n\n"
            f"Ваш Telegram аккаунт связан с УчениЧОК.\n"
            f"Теперь вы можете войти на сайте.",
            reply_markup=keyboard
        )
    else:
        await message.answer(
            "❌ Ошибка при завершении авторизации.\n\n"
            "Попробуйте получить новый код."
        )

@dp.message(Command("help"))
async def help_command(message: types.Message):
    """Справка"""
    help_text = """
ℹ️ Помощь по боту авторизации УчениЧОК

🔑 Как войти через Telegram:

1️⃣ Зайдите на сайт {}
2️⃣ Нажмите "Войти через Telegram"
3️⃣ Отсканируйте QR-код или нажмите кнопку
4️⃣ Бот автоматически завершит авторизацию

📱 Альтернатива - команда:
/auth <код>

Код можно получить на сайте при входе.

❓ Вопросы: @uchenichok_support
""".format(WEB_APP_URL)
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🌐 Открыть сайт", url=WEB_APP_URL)]
    ])
    
    await message.answer(help_text, reply_markup=keyboard)

@dp.message(Command("status"))
async def status_command(message: types.Message):
    """Проверка статуса авторизации"""
    telegram_id = message.from_user.id
    
    try:
        response = requests.post(
            f"{API_URL}/check_auth",
            json={'telegram_id': telegram_id},
            timeout=5
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get('authenticated'):
                await message.answer(
                    f"✅ Вы авторизованы как: {data.get('name', 'Пользователь')}\n\n"
                    f"Перейти на сайт: {WEB_APP_URL}"
                )
            else:
                await message.answer(
                    "❌ Вы не авторизованы.\n\n"
                    "Для входа используйте /auth <код>"
                )
        else:
            await message.answer("❌ Ошибка проверки статуса")
    except Exception as e:
        logger.error(f"Status check error: {e}")
        await message.answer("❌ Ошибка подключения к серверу")

@dp.callback_query(lambda c: c.data == "help")
async def help_callback(callback: types.CallbackQuery):
    """Обработка кнопки помощи"""
    await help_command(callback.message)
    await callback.answer()

async def periodic_cleanup():
    """Периодическая очистка истекших кодов"""
    while True:
        try:
            cleanup_expired_codes()
        except Exception as e:
            logger.error(f"Cleanup error: {e}")
        await asyncio.sleep(300)  # Каждые 5 минут

async def main():
    """Запуск бота"""
    logger.info("Starting УчениЧОК Auth bot...")
    
    # Создаем директорию для кодов
    os.makedirs(AUTH_CODES_DIR, exist_ok=True)
    
    # Запускаем фоновую задачу очистки
    asyncio.create_task(periodic_cleanup())
    
    try:
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"Bot error: {e}")
    finally:
        await bot.session.close()

if __name__ == '__main__':
    asyncio.run(main())

