import asyncio
import logging
import json
import os
import requests
from datetime import datetime
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

# Настройка логирования
log_dir = "/home/uchenichok/uchenichok/logs"
os.makedirs(log_dir, exist_ok=True)
logging.basicConfig(level=logging.INFO, filename=f"{log_dir}/auth_bot.log", format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# Токен бота авторизации
AUTH_BOT_TOKEN = "8235310094:AAGQ-GH6SsX73nMvfZ2yKM992alog5wXTVQ"

# Директория для кодов авторизации
AUTH_CODES_DIR = '/home/uchenichok/uchenichok/web/auth_codes'
logger.info(f"Auth codes directory: {AUTH_CODES_DIR}")

def save_auth_code_file(auth_code, status='pending', telegram_id=None, name=None):
    code_data = {
        'status': status,
        'created_at': datetime.now().isoformat(),
        'telegram_id': telegram_id,
        'name': name
    }
    os.makedirs(AUTH_CODES_DIR, exist_ok=True)
    filepath = os.path.join(AUTH_CODES_DIR, f'{auth_code}.json')
    with open(filepath, 'w') as f:
        json.dump(code_data, f)

def load_auth_code_file(auth_code):
    filepath = os.path.join(AUTH_CODES_DIR, f'{auth_code}.json')
    if os.path.exists(filepath):
        try:
            with open(filepath, 'r') as f:
                return json.load(f)
        except:
            return None
    return None

bot = Bot(token=AUTH_BOT_TOKEN)
dp = Dispatcher()

@dp.message(Command("start"))
async def start_command(message: types.Message):
    """Обработчик команды /start для авторизации"""
    args = message.text.split(' ', 1)

    logger.info(f"Start command received: {message.text}")

    if len(args) > 1 and args[1].startswith('auth_'):
        auth_code = args[1][5:]  # Убираем 'auth_' префикс

        logger.info(f"Auth code extracted: {auth_code}")

        # Проверяем, существует ли код авторизации
        if load_auth_code_file(auth_code):
            telegram_id = message.from_user.id
            first_name = message.from_user.first_name or ''
            last_name = message.from_user.last_name or ''
            username = message.from_user.username or ''

            # Формируем имя
            if first_name and last_name:
                name = f"{first_name} {last_name}"
            elif first_name:
                name = first_name
            elif username:
                name = username
            else:
                name = f"Пользователь {telegram_id}"

            # Создаем клавиатуру для подтверждения
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="✅ Авторизовать", callback_data=f"auth_confirm:{auth_code}")],
                [InlineKeyboardButton(text="❌ Отмена", callback_data=f"auth_cancel:{auth_code}")]
            ])

            await message.answer(
                f"🔐 Авторизация на сайте УчениЧОК\n\n"
                f"Привет, {name}!\n\n"
                f"Вы хотите авторизоваться на сайте УчениЧОК?\n"
                f"Это позволит вам создавать и управлять тестами.",
                reply_markup=keyboard
            )

            # Сохраняем информацию о пользователе
            save_auth_code_file(auth_code, 'pending', None, name)

        else:
            logger.warning(f"Invalid or expired auth code: {auth_code}")
            await message.answer(
                "❌ Неверный или истекший код авторизации\n\n"
                "Пожалуйста, вернитесь на сайт и попробуйте снова."
            )
    else:
        logger.info("Start command without auth code")
        await message.answer(
            "👋 Привет!\n\n"
            "Этот бот предназначен для авторизации на сайте УчениЧОК.\n"
            "Перейдите на сайт и нажмите 'Войти через Telegram'."
        )

@dp.callback_query(lambda c: c.data.startswith('auth_confirm:'))
async def auth_confirm(callback: types.CallbackQuery):
    """Подтверждение авторизации"""
    auth_code = callback.data.split(':')[1]
    telegram_id = callback.from_user.id

    logger.info(f"Auth confirm callback received for code {auth_code}, telegram_id {telegram_id}")

    try:
        # Проверяем, что код все еще активен
        if load_auth_code_file(auth_code):
            # Сохраняем подтверждение авторизации
            code_data = load_auth_code_file(auth_code)
            name = code_data.get('name') if code_data else None
            save_auth_code_file(auth_code, 'completed', telegram_id, name)

            # Отправляем запрос на сервер для создания JWT токена
            try:
                # Используем production URL или localhost для разработки
                server_url = os.environ.get('SERVER_URL', 'http://localhost:8000')
                logger.info(f"Sending auth completion to {server_url}/api/complete_auth_code for code {auth_code}")
                logger.info(f"Data: telegram_id={telegram_id}, name={name}")
                response = requests.post(f"{server_url}/api/complete_auth_code", json={
                    'auth_code': auth_code,
                    'telegram_id': telegram_id,
                    'name': name
                }, timeout=10)
                logger.info(f"Response status: {response.status_code}, body: {response.text}")
                if response.status_code == 200:
                    logger.info(f"Auth code {auth_code} completed successfully")
                    # Отправляем сообщение пользователю об успехе
                    await callback.message.edit_text(
                        "✅ Авторизация успешна!\n\n"
                        "Теперь вы можете вернуться на сайт УчениЧОК.\n"
                        "Страница автоматически обновится через несколько секунд.",
                        reply_markup=None
                    )
                else:
                    logger.error(f"Failed to complete auth code {auth_code}: {response.status_code} - {response.text}")
                    await callback.message.edit_text(
                        f"❌ Ошибка авторизации\n\nКод ошибки: {response.status_code}\nПопробуйте еще раз.",
                        reply_markup=None
                    )
            except requests.exceptions.RequestException as e:
                logger.error(f"Network error completing auth code {auth_code}: {e}")
                await callback.message.edit_text(
                    "❌ Ошибка сети\n\n"
                    "Не удалось связаться с сервером. Попробуйте еще раз.",
                    reply_markup=None
                )
            except Exception as e:
                logger.error(f"Error completing auth code {auth_code}: {e}")
                await callback.message.edit_text(
                    "❌ Произошла ошибка\n\n"
                    "Попробуйте еще раз.",
                    reply_markup=None
                )

            await callback.answer("✅ Авторизация подтверждена!")
            # Убираем дублирование сообщения - теперь оно отправляется в блоке try/except
        else:
            await callback.answer("❌ Код авторизации истек")
            await callback.message.edit_text(
                "❌ Код авторизации истек\n\n"
                "Пожалуйста, вернитесь на сайт и попробуйте снова.",
                reply_markup=None
            )
            return

    except Exception as e:
        logger.error(f"Error in auth_confirm: {e}")
        await callback.answer("❌ Произошла ошибка")
        await callback.message.edit_text(
            "❌ Произошла ошибка при авторизации\n\n"
            "Попробуйте еще раз.",
            reply_markup=None
        )
        return

@dp.callback_query(lambda c: c.data.startswith('auth_cancel:'))
async def auth_cancel(callback: types.CallbackQuery):
    """Отмена авторизации"""
    auth_code = callback.data.split(':')[1]

    try:
        # Удаляем код авторизации
        filepath = os.path.join(AUTH_CODES_DIR, f'{auth_code}.json')
        if os.path.exists(filepath):
            os.remove(filepath)

        await callback.answer("❌ Авторизация отменена")

        await callback.message.edit_text(
            "❌ Авторизация отменена\n\n"
            "Если вы передумали, можете попробовать снова на сайте.",
            reply_markup=None
        )

    except Exception as e:
        logger.error(f"Error in auth_cancel: {e}")
        await callback.answer("❌ Произошла ошибка")

async def main():
    logger.info("Auth bot запущен")
    logger.info("Bot token: " + AUTH_BOT_TOKEN[:10] + "...")
    logger.info("Auth codes dir: " + AUTH_CODES_DIR)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())