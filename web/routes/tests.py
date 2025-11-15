"""
Blueprint для работы с тестами
"""
from flask import Blueprint, request, jsonify
from ..services import TestService, AIService
from ..utils.auth_helpers import get_current_teacher


tests_bp = Blueprint('tests', __name__, url_prefix='/api')


def init_tests_bp(db, ai_api_key):
    """Инициализация сервисов для blueprint"""
    tests_bp.test_service = TestService(db)
    tests_bp.ai_service = AIService(db, ai_api_key)
    tests_bp.db = db


# Создание и управление тестами
@tests_bp.route('/create_test', methods=['POST'])
def create_test():
    """Создание нового теста"""
    # Проверяем авторизацию
    teacher = get_current_teacher(tests_bp.db)
    if not teacher:
        return jsonify({'error': 'Доступ запрещен'}), 403
    
    data = request.json
    title = data.get('title')
    teacher_id = data.get('teacher_id')
    question_count = data.get('question_count')
    time_limit = data.get('time_limit')
    anti_cheating = data.get('anti_cheating', False)
    grading_scale = data.get('grading_scale')
    
    # Проверка прав доступа
    if teacher['teacher_id'] != int(teacher_id):
        return jsonify({'error': 'Доступ запрещен'}), 403
    
    success, message, test_data = tests_bp.test_service.create_test(
        title, teacher_id, question_count, time_limit, anti_cheating, grading_scale
    )
    
    if success:
        return jsonify(test_data)
    else:
        return jsonify({'error': message}), 400


@tests_bp.route('/get_teacher_tests/<int:teacher_id>', methods=['GET'])
def get_teacher_tests(teacher_id):
    """Получить все тесты преподавателя"""
    # Проверяем права доступа
    teacher = get_current_teacher(tests_bp.db)
    if not teacher or teacher['teacher_id'] != teacher_id:
        return jsonify({'error': 'Доступ запрещен'}), 403
    
    tests = tests_bp.test_service.get_teacher_tests(teacher_id)
    return jsonify(tests)


@tests_bp.route('/get_test_info/<test_id>', methods=['GET'])
def get_test_info(test_id):
    """Получить информацию о тесте"""
    # Проверяем авторизацию
    teacher = get_current_teacher(tests_bp.db)
    if not teacher:
        return jsonify({'error': 'Доступ запрещен'}), 403
    
    test_info = tests_bp.test_service.get_test_info(test_id)
    if not test_info:
        return jsonify({'error': 'Тест не найден'}), 404
    
    # Проверяем права доступа
    if test_info['teacher_id'] != teacher['teacher_id']:
        return jsonify({'error': 'Доступ запрещен'}), 403
    
    return jsonify(test_info)


@tests_bp.route('/delete_test/<test_id>', methods=['DELETE'])
def delete_test(test_id):
    """Удаление теста"""
    teacher = get_current_teacher(tests_bp.db)
    if not teacher:
        return jsonify({'error': 'Доступ запрещен'}), 403
    
    success, message = tests_bp.test_service.delete_test(test_id, teacher['teacher_id'])
    
    if success:
        return jsonify({'success': True, 'message': message})
    else:
        return jsonify({'error': message}), 400


# Работа с вопросами
@tests_bp.route('/add_question', methods=['POST'])
def add_question():
    """Добавление вопроса к тесту"""
    teacher = get_current_teacher(tests_bp.db)
    if not teacher:
        return jsonify({'error': 'Доступ запрещен'}), 403
    
    data = request.json
    test_id = data.get('test_id')
    question_text = data.get('question_text')
    options = data.get('options', [])
    correct_answer = data.get('correct_answer')
    points = data.get('points', 1)
    
    # Проверяем права доступа
    test_info = tests_bp.test_service.get_test_info(test_id)
    if not test_info or test_info['teacher_id'] != teacher['teacher_id']:
        return jsonify({'error': 'Доступ запрещен'}), 403
    
    success, message = tests_bp.test_service.add_question(
        test_id, question_text, options, correct_answer, points
    )
    
    if success:
        return jsonify({'success': True})
    else:
        return jsonify({'error': message}), 400


@tests_bp.route('/get_questions/<test_id>', methods=['GET'])
def get_questions(test_id):
    """Получить вопросы теста"""
    questions = tests_bp.db.get_test_questions(test_id)
    
    formatted_questions = []
    for q in questions:
        formatted_questions.append({
            'id': q[0],
            'question_text': q[3],
            'options': [q[4], q[5], q[6], q[7]],
            'correct_answer': q[8],
            'points': q[9]
        })
    
    return jsonify(formatted_questions)


# Прохождение тестов студентами
@tests_bp.route('/verify_test', methods=['POST'])
def verify_test():
    """Проверка доступа к тесту"""
    data = request.json
    test_id = data.get('test_id')
    password = data.get('password')
    
    valid, error_message = tests_bp.test_service.verify_test_access(test_id, password)
    
    if valid:
        return jsonify({'valid': True})
    else:
        return jsonify({'valid': False, 'error': error_message}), 400


@tests_bp.route('/register_student', methods=['POST'])
def register_student():
    """Регистрация студента для прохождения теста"""
    data = request.json
    telegram_id = data.get('telegram_id')
    name = data.get('name')
    group_name = data.get('group_name')
    test_id = data.get('test_id')
    
    success, message, student_id = tests_bp.test_service.register_student(
        telegram_id, name, group_name, test_id
    )
    
    if success:
        return jsonify({'student_id': student_id})
    else:
        status_code = 409 if 'уже проходил' in message else 400
        return jsonify({'error': message, 'already_completed': 'уже проходил' in message}), status_code


@tests_bp.route('/submit_result', methods=['POST'])
def submit_result():
    """Сохранение результата прохождения теста"""
    data = request.json
    student_id = data.get('student_id')
    test_id = data.get('test_id')
    score = data.get('score')
    total_points = data.get('total_points')
    answers = data.get('answers', {})
    time_spent = data.get('time_spent')
    
    success, message, grade = tests_bp.test_service.submit_result(
        student_id, test_id, score, total_points, answers, time_spent
    )
    
    if success:
        return jsonify({'success': True, 'grade': grade})
    else:
        return jsonify({'error': message}), 400


# Результаты
@tests_bp.route('/get_test_results/<test_id>', methods=['GET'])
def get_test_results(test_id):
    """Получить результаты теста"""
    teacher = get_current_teacher(tests_bp.db)
    if not teacher:
        return jsonify({'error': 'Доступ запрещен'}), 403
    
    success, message, results = tests_bp.test_service.get_test_results(
        test_id, teacher['teacher_id']
    )
    
    if success:
        return jsonify(results)
    else:
        return jsonify({'error': message}), 403


@tests_bp.route('/get_detailed_test_results/<test_id>', methods=['GET'])
def get_detailed_test_results(test_id):
    """Получить детальные результаты теста"""
    teacher = get_current_teacher(tests_bp.db)
    if not teacher:
        return jsonify({'error': 'Доступ запрещен'}), 403
    
    success, message, results = tests_bp.test_service.get_detailed_results(
        test_id, teacher['teacher_id']
    )
    
    if success:
        return jsonify(results)
    else:
        return jsonify({'error': message}), 403


@tests_bp.route('/get_student_answers/<test_id>/<student_id>', methods=['GET'])
def get_student_answers(test_id, student_id):
    """Получить ответы студента"""
    teacher = get_current_teacher(tests_bp.db)
    if not teacher:
        return jsonify({'error': 'Доступ запрещен'}), 403
    
    # Проверяем права доступа
    test_info = tests_bp.test_service.get_test_info(test_id)
    if not test_info or test_info['teacher_id'] != teacher['teacher_id']:
        return jsonify({'error': 'Доступ запрещен'}), 403
    
    # Получаем вопросы теста
    questions = tests_bp.db.get_test_questions(test_id)
    
    answers = []
    for question in questions:
        answers.append({
            'question_text': question[2],
            'option_a': question[3],
            'option_b': question[4],
            'option_c': question[5],
            'option_d': question[6],
            'correct_answer': question[7],
            'points': question[8],
            'selected_answer': question[7]  # TODO: получать реальные ответы из БД
        })
    
    return jsonify(answers)


# Сессии тестирования
@tests_bp.route('/start_test_session', methods=['POST'])
def start_test_session():
    """Начать сессию тестирования"""
    data = request.json
    student_id = data.get('student_id')
    test_id = data.get('test_id')
    
    if not student_id or not test_id:
        return jsonify({'error': 'Некорректные данные'}), 400
    
    # Проверяем существующую сессию
    existing_session = tests_bp.db.get_test_session(student_id, test_id)
    if existing_session:
        return jsonify({'session_id': existing_session[0]})
    
    session_id = tests_bp.db.start_test_session(student_id, test_id)
    return jsonify({'session_id': session_id})


@tests_bp.route('/update_test_session', methods=['POST'])
def update_test_session():
    """Обновить сессию тестирования"""
    data = request.json
    session_id = data.get('session_id')
    current_question = data.get('current_question')
    answers = data.get('answers', {})
    
    if not session_id:
        return jsonify({'error': 'ID сессии обязателен'}), 400
    
    import json
    answers_json = json.dumps(answers) if answers else None
    
    tests_bp.db.update_test_session(session_id, current_question, answers_json)
    return jsonify({'success': True})


@tests_bp.route('/complete_test_session', methods=['POST'])
def complete_test_session():
    """Завершить сессию тестирования"""
    data = request.json
    session_id = data.get('session_id')
    
    if not session_id:
        return jsonify({'error': 'ID сессии обязателен'}), 400
    
    tests_bp.db.complete_test_session(session_id)
    return jsonify({'success': True})


# AI генерация тестов
@tests_bp.route('/generate_test_ai', methods=['POST'])
def generate_test_ai():
    """Генерация теста через AI"""
    # Проверяем авторизацию
    teacher = get_current_teacher(tests_bp.db)
    if not teacher:
        return jsonify({'error': 'Доступ запрещен'}), 403
    
    data = request.json
    
    # Извлекаем параметры
    topic = data.get('topic', '').strip()
    difficulty = data.get('difficulty', 'medium')
    question_count = data.get('question_count', 10)
    instructions = data.get('instructions', '').strip()
    teacher_id = data.get('teacher_id')
    education_level = data.get('education_level', None)
    question_types = data.get('question_types', ['multiple_choice'])
    
    # Проверка прав доступа
    if teacher['teacher_id'] != int(teacher_id):
        return jsonify({'error': 'Доступ запрещен'}), 403
    
    # Генерируем тест
    success, message, test_data = tests_bp.ai_service.generate_test(
        topic, difficulty, question_count, teacher_id,
        instructions, education_level, question_types
    )
    
    if success:
        return jsonify(test_data)
    else:
        return jsonify({'error': message}), 400

