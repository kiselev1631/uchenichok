import asyncio
import logging
import random
import string
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo
from database import Database

# Настройка логирования
import os
# Создаем директорию для логов в домашней директории пользователя
log_dir = "/home/uchenichok/uchenichok/logs"
os.makedirs(log_dir, exist_ok=True)
logging.basicConfig(level=logging.INFO, filename=f"{log_dir}/bot.log", format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# Токен бота (замените на свой)
BOT_TOKEN = "8197207513:AAHYtjVS6LcfBytJ6n3LYbO5aTpgptXgpWw"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
db = Database()

class TeacherStates(StatesGroup):
    waiting_for_title = State()
    adding_questions = State()
    waiting_for_question = State()
    waiting_for_options = State()
    waiting_for_correct = State()

class StudentStates(StatesGroup):
    waiting_for_test_id = State()
    waiting_for_password = State()
    waiting_for_name = State()
    waiting_for_group = State()
    taking_test = State()

def generate_id(length=4):
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(length))

def generate_password(length=4):
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(length))

@dp.message(Command("start"))
async def start_command(message: types.Message):
    telegram_id = message.from_user.id

    # Проверяем, зарегистрирован ли пользователь
    teacher = db.get_teacher_by_telegram_id(telegram_id)

    if teacher:
        # Пользователь зарегистрирован - показываем меню преподавателя
        keyboard = ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text="🎓 Открыть приложение", web_app=WebAppInfo(url="https://uchenichok.ru"))],
                [KeyboardButton(text="📊 Мои тесты")],
                [KeyboardButton(text="➕ Создать тест")]
            ],
            resize_keyboard=True
        )
        await message.answer(f"Добро пожаловать, {teacher[2]}!\nВыберите действие:", reply_markup=keyboard)
    else:
        # Пользователь не зарегистрирован - предлагаем зарегистрироваться
        keyboard = ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text="🎓 Открыть приложение", web_app=WebAppInfo(url="https://uchenichok.ru"))],
                [KeyboardButton(text="📝 Зарегистрироваться")]
            ],
            resize_keyboard=True
        )
        await message.answer("Добро пожаловать в УчениЧОК!\n\nДля создания тестов необходимо зарегистрироваться.\nНажмите кнопку ниже, чтобы открыть приложение и зарегистрироваться:", reply_markup=keyboard)

# Обработчики сообщений
@dp.message(lambda message: message.text == "📝 Зарегистрироваться")
async def register_command(message: types.Message):
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🎓 Открыть приложение", web_app=WebAppInfo(url="https://uchenichok.ru/teacher/login"))]
        ],
        resize_keyboard=True
    )
    await message.answer("Для регистрации откройте приложение и выберите 'Войти через Telegram':", reply_markup=keyboard)

@dp.message(lambda message: message.text == "📊 Мои тесты")
async def my_tests_command(message: types.Message):
    telegram_id = message.from_user.id
    teacher = db.get_teacher_by_telegram_id(telegram_id)

    if not teacher:
        await message.answer("Вы не зарегистрированы. Используйте /start для регистрации.")
        return

    tests = db.get_teacher_tests(teacher[0])

    if not tests:
        await message.answer("У вас пока нет созданных тестов.")
        return

    response = "📊 Ваши тесты:\n\n"
    for test in tests:
        response += f"📝 {test[2]}\n"
        response += f"🆔 ID: {test[0]}\n"
        response += f"🔑 Пароль: {test[1]}\n"
        response += f"📅 Создан: {test[7]}\n\n"

    await message.answer(response)

@dp.message(lambda message: message.text == "➕ Создать тест")
async def create_test_command(message: types.Message):
    telegram_id = message.from_user.id
    teacher = db.get_teacher_by_telegram_id(telegram_id)

    if not teacher:
        await message.answer("Вы не зарегистрированы. Используйте /start для регистрации.")
        return

    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🎓 Открыть приложение", web_app=WebAppInfo(url="https://uchenichok.ru/teacher"))],
            [KeyboardButton(text="⬅️ Назад")]
        ],
        resize_keyboard=True
    )
    await message.answer("Для создания теста откройте приложение:", reply_markup=keyboard)

@dp.message(lambda message: message.text == "⬅️ Назад")
async def back_command(message: types.Message):
    await start_command(message)

async def main():
    logger.info("Бот запущен")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())