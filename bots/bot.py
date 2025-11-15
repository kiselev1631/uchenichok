"""
Telegram бот для УчениЧОК
Работает с PostgreSQL через web API
"""
import asyncio
import logging
import os
import sys
import json
from datetime import datetime
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo
import requests
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("bot.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Токен бота из .env
BOT_TOKEN = os.getenv('BOT_TOKEN')
if not BOT_TOKEN:
    logger.error("BOT_TOKEN не найден в .env!")
    sys.exit(1)

# URL веб-приложения
WEB_APP_URL = os.getenv('WEB_APP_URL', 'https://uchenichok.ru')
API_URL = f"{WEB_APP_URL}/api"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

class TeacherStates(StatesGroup):
    """Состояния для преподавателя"""
    waiting_for_title = State()
    waiting_for_question_count = State()
    waiting_for_time_limit = State()

class StudentStates(StatesGroup):
    """Состояния для студента"""
    waiting_for_test_id = State()
    waiting_for_password = State()

def make_api_request(endpoint: str, method: str = 'GET', data: dict = None):
    """Выполнить запрос к API"""
    try:
        url = f"{API_URL}/{endpoint}"
        if method == 'GET':
            response = requests.get(url, params=data, timeout=10)
        elif method == 'POST':
            response = requests.post(url, json=data, timeout=10)
        else:
            return None, "Неподдерживаемый метод"
        
        if response.status_code == 200:
            return response.json(), None
        else:
            return None, f"Ошибка API: {response.status_code}"
    except Exception as e:
        logger.error(f"API request error: {e}")
        return None, str(e)

@dp.message(Command("start"))
async def start_command(message: types.Message):
    """Обработка команды /start"""
    telegram_id = message.from_user.id
    name = message.from_user.full_name
    
    # Проверяем зарегистрирован ли пользователь
    result, error = make_api_request('check_auth', 'POST', {
        'telegram_id': telegram_id
    })
    
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="👨‍🏫 Я преподаватель")],
            [KeyboardButton(text="👨‍🎓 Я студент")],
            [KeyboardButton(text="ℹ️ Помощь")]
        ],
        resize_keyboard=True
    )
    
    welcome_text = f"""
👋 Привет, {name}!

Добро пожаловать в УчениЧОК - систему для создания и прохождения тестов.

Выбери свою роль:
👨‍🏫 Преподаватель - создание тестов
👨‍🎓 Студент - прохождение тестов
"""
    
    await message.answer(welcome_text, reply_markup=keyboard)

@dp.message(F.text == "👨‍🏫 Я преподаватель")
async def teacher_menu(message: types.Message):
    """Меню преподавателя"""
    telegram_id = message.from_user.id
    
    # Проверяем авторизацию
    result, error = make_api_request('telegram_login', 'POST', {
        'telegram_id': telegram_id,
        'name': message.from_user.full_name
    })
    
    if error:
        await message.answer(
            "❌ Сначала авторизуйтесь через веб-приложение!\n\n"
            f"Перейдите на {WEB_APP_URL} и войдите в аккаунт."
        )
        return
    
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="➕ Создать тест")],
            [KeyboardButton(text="📊 Мои тесты")],
            [KeyboardButton(text="🌐 Открыть веб-версию", web_app=WebAppInfo(url=WEB_APP_URL))],
            [KeyboardButton(text="◀️ Назад")]
        ],
        resize_keyboard=True
    )
    
    await message.answer(
        "👨‍🏫 Меню преподавателя\n\n"
        "Выберите действие:",
        reply_markup=keyboard
    )

@dp.message(F.text == "➕ Создать тест")
async def create_test_start(message: types.Message, state: FSMContext):
    """Начало создания теста"""
    await message.answer(
        "📝 Создание теста\n\n"
        "Введите название теста:"
    )
    await state.set_state(TeacherStates.waiting_for_title)

@dp.message(TeacherStates.waiting_for_title)
async def process_test_title(message: types.Message, state: FSMContext):
    """Обработка названия теста"""
    title = message.text.strip()
    
    if not title or len(title) < 3:
        await message.answer("❌ Название должно быть не менее 3 символов. Попробуйте еще раз:")
        return
    
    await state.update_data(title=title)
    await message.answer(
        f"✅ Название: {title}\n\n"
        "Введите количество вопросов (от 1 до 50):"
    )
    await state.set_state(TeacherStates.waiting_for_question_count)

@dp.message(TeacherStates.waiting_for_question_count)
async def process_question_count(message: types.Message, state: FSMContext):
    """Обработка количества вопросов"""
    try:
        count = int(message.text.strip())
        if count < 1 or count > 50:
            await message.answer("❌ Количество вопросов должно быть от 1 до 50. Попробуйте еще раз:")
            return
    except ValueError:
        await message.answer("❌ Введите число. Попробуйте еще раз:")
        return
    
    await state.update_data(question_count=count)
    
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Без ограничения")],
            [KeyboardButton(text="10 минут")],
            [KeyboardButton(text="30 минут")],
            [KeyboardButton(text="60 минут")]
        ],
        resize_keyboard=True,
        one_time_keyboard=True
    )
    
    await message.answer(
        f"✅ Вопросов: {count}\n\n"
        "Выберите ограничение по времени:",
        reply_markup=keyboard
    )
    await state.set_state(TeacherStates.waiting_for_time_limit)

@dp.message(TeacherStates.waiting_for_time_limit)
async def process_time_limit(message: types.Message, state: FSMContext):
    """Обработка времени теста"""
    time_text = message.text.strip()
    
    time_limit = None
    if "10" in time_text:
        time_limit = 10
    elif "30" in time_text:
        time_limit = 30
    elif "60" in time_text:
        time_limit = 60
    
    data = await state.get_data()
    title = data['title']
    question_count = data['question_count']
    
    # Создаем тест через API
    telegram_id = message.from_user.id
    
    result, error = make_api_request('create_test', 'POST', {
        'telegram_id': telegram_id,
        'title': title,
        'question_count': question_count,
        'time_limit': time_limit
    })
    
    if error or not result or not result.get('success'):
        await message.answer(f"❌ Ошибка создания теста: {error or result.get('message', 'Неизвестная ошибка')}")
        await state.clear()
        return
    
    test_id = result.get('test_id')
    password = result.get('password')
    
    await message.answer(
        f"✅ Тест создан успешно!\n\n"
        f"📝 Название: {title}\n"
        f"🔢 ID теста: `{test_id}`\n"
        f"🔑 Пароль: `{password}`\n"
        f"❓ Вопросов: {question_count}\n"
        f"⏱ Время: {time_limit if time_limit else 'Без ограничения'} мин\n\n"
        f"Добавьте вопросы через веб-версию:\n"
        f"{WEB_APP_URL}/teacher/create",
        parse_mode="Markdown"
    )
    
    await state.clear()

@dp.message(F.text == "📊 Мои тесты")
async def my_tests(message: types.Message):
    """Список тестов преподавателя"""
    telegram_id = message.from_user.id
    
    result, error = make_api_request('get_teacher_tests', 'POST', {
        'telegram_id': telegram_id
    })
    
    if error or not result or not result.get('success'):
        await message.answer("❌ Ошибка получения тестов")
        return
    
    tests = result.get('tests', [])
    
    if not tests:
        await message.answer("📭 У вас пока нет тестов.\n\nНажмите '➕ Создать тест' чтобы начать.")
        return
    
    text = "📊 Ваши тесты:\n\n"
    for test in tests[:10]:  # Показываем первые 10
        text += f"📝 {test['title']}\n"
        text += f"   ID: `{test['id']}`\n"
        text += f"   Пароль: `{test['password']}`\n"
        text += f"   Вопросов: {test['question_count']}\n\n"
    
    if len(tests) > 10:
        text += f"\n... и еще {len(tests) - 10} тестов.\n"
        text += f"Посмотреть все: {WEB_APP_URL}/teacher/dashboard"
    
    await message.answer(text, parse_mode="Markdown")

@dp.message(F.text == "👨‍🎓 Я студент")
async def student_menu(message: types.Message):
    """Меню студента"""
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📝 Пройти тест")],
            [KeyboardButton(text="🌐 Открыть веб-версию", web_app=WebAppInfo(url=WEB_APP_URL))],
            [KeyboardButton(text="◀️ Назад")]
        ],
        resize_keyboard=True
    )
    
    await message.answer(
        "👨‍🎓 Меню студента\n\n"
        "Для прохождения теста откройте веб-версию.",
        reply_markup=keyboard
    )

@dp.message(F.text == "📝 Пройти тест")
async def take_test(message: types.Message):
    """Прохождение теста"""
    await message.answer(
        f"📝 Прохождение теста доступно в веб-версии:\n\n"
        f"{WEB_APP_URL}\n\n"
        f"Введите ID теста и пароль на сайте."
    )

@dp.message(F.text == "ℹ️ Помощь")
async def help_command(message: types.Message):
    """Справка"""
    help_text = """
ℹ️ Помощь по УчениЧОК

👨‍🏫 Для преподавателей:
• Создавайте тесты через бота
• Добавляйте вопросы в веб-версии
• Смотрите результаты студентов

👨‍🎓 Для студентов:
• Проходите тесты в веб-версии
• Получайте моментальные результаты

🌐 Веб-версия:
{}

📞 Поддержка: @uchenichok_support
""".format(WEB_APP_URL)
    
    await message.answer(help_text)

@dp.message(F.text == "◀️ Назад")
async def back_to_start(message: types.Message):
    """Возврат в начало"""
    await start_command(message)

async def main():
    """Запуск бота"""
    logger.info("Starting УчениЧОК bot...")
    try:
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"Bot error: {e}")
    finally:
        await bot.session.close()

if __name__ == '__main__':
    asyncio.run(main())

