"""
Blueprint для аутентификации и авторизации
"""
from flask import Blueprint, request, jsonify, session, redirect
from ..services import AuthService, EmailService
from ..utils.auth_helpers import set_teacher_session, get_current_teacher
from ..utils.helpers import generate_verification_code
from datetime import datetime, timedelta


auth_bp = Blueprint('auth', __name__, url_prefix='/api')


def init_auth_bp(db, mail, auth_codes_dir):
    """Инициализация сервисов для blueprint"""
    auth_bp.auth_service = AuthService(db, auth_codes_dir)
    auth_bp.email_service = EmailService(mail)
    auth_bp.db = db


@auth_bp.route('/register_teacher', methods=['POST'])
def register_teacher():
    """Регистрация преподавателя"""
    data = request.json
    name = data.get('name', '').strip()
    email = data.get('email', '').strip()
    password = data.get('password', '').strip()
    telegram_id = data.get('telegram_id')
    
    success, message, teacher_id = auth_bp.auth_service.register_teacher(
        name, email, password, telegram_id
    )
    
    if success:
        # Устанавливаем сессию
        set_teacher_session(teacher_id)
        
        return jsonify({
            'teacher_id': teacher_id,
            'name': name,
            'email': email,
            'message': message
        })
    else:
        return jsonify({'error': message}), 400


@auth_bp.route('/login_teacher', methods=['POST'])
def login_teacher():
    """Вход преподавателя"""
    data = request.json
    email = data.get('email', '').strip()
    password = data.get('password', '').strip()
    
    success, message, teacher_data = auth_bp.auth_service.login_teacher(email, password)
    
    if success:
        # Устанавливаем сессию
        set_teacher_session(teacher_data['teacher_id'])
        
        return jsonify({
            **teacher_data,
            'message': message
        })
    else:
        return jsonify({'error': message}), 401


@auth_bp.route('/telegram_login', methods=['POST'])
def telegram_login():
    """Вход через Telegram"""
    data = request.json
    telegram_id = data.get('telegram_id')
    name = data.get('name')
    
    success, message, teacher_data = auth_bp.auth_service.telegram_login(telegram_id, name)
    
    if success:
        # Устанавливаем сессию
        set_teacher_session(teacher_data['teacher_id'])
        
        return jsonify({
            **teacher_data,
            'message': message
        })
    else:
        return jsonify({'error': message}), 400


@auth_bp.route('/check_auth', methods=['GET'])
def check_auth():
    """Проверка авторизации"""
    teacher = get_current_teacher(auth_bp.db)
    if teacher:
        return jsonify({
            'authenticated': True,
            **teacher
        })
    return jsonify({'authenticated': False}), 401


@auth_bp.route('/logout', methods=['POST'])
def logout():
    """Выход"""
    from ..utils.auth_helpers import clear_session
    clear_session()
    return jsonify({'message': 'Выход выполнен успешно'})


@auth_bp.route('/verify_email_code', methods=['POST'])
def verify_email_code():
    """Проверка кода верификации email"""
    data = request.json
    code = data.get('code')
    
    if not code:
        return jsonify({'error': 'Код обязателен'}), 400
    
    # Проверяем, есть ли ожидающая регистрация
    pending = session.get('pending_registration')
    if not pending:
        return jsonify({'error': 'Сессия регистрации истекла. Попробуйте зарегистрироваться снова.'}), 400
    
    # Проверяем время жизни кода
    created_at = datetime.fromisoformat(pending['created_at'])
    if datetime.now() - created_at > timedelta(minutes=10):
        session.pop('pending_registration', None)
        return jsonify({'error': 'Код верификации истек. Попробуйте зарегистрироваться снова.'}), 400
    
    # Проверяем код
    if code != pending['verification_code']:
        return jsonify({'error': 'Неверный код верификации'}), 400
    
    # Завершаем регистрацию
    success, message, teacher_id = auth_bp.auth_service.register_teacher(
        pending['name'], pending['email'], pending['password'], pending.get('telegram_id')
    )
    
    if success:
        set_teacher_session(teacher_id)
        session.pop('pending_registration', None)
        
        return jsonify({
            'teacher_id': teacher_id,
            'name': pending['name'],
            'email': pending['email'],
            'message': 'Регистрация завершена успешно'
        })
    else:
        return jsonify({'error': message}), 500


# Auth code endpoints для Telegram бота
@auth_bp.route('/generate_auth_code', methods=['POST'])
def generate_auth_code():
    """Генерирует код авторизации для входа через Telegram бота"""
    import uuid
    
    try:
        auth_code = str(uuid.uuid4())
        
        # Очистить старые коды
        auth_bp.auth_service.cleanup_expired_codes()
        
        # Сохранить новый код
        auth_bp.auth_service.save_auth_code_file(auth_code, 'pending')
        
        return jsonify({
            'auth_code': auth_code,
            'bot_username': 'uchenichok_auth_bot',
            'expires_in': 600
        })
    except Exception as e:
        return jsonify({'error': f'Ошибка генерации кода: {str(e)}'}), 500


@auth_bp.route('/check_auth_status/<auth_code>', methods=['GET'])
def check_auth_status(auth_code):
    """Проверяет статус авторизации по коду"""
    try:
        code_data = auth_bp.auth_service.load_auth_code_file(auth_code)
        
        if not code_data:
            return jsonify({'status': 'expired'}), 404
        
        if code_data['status'] == 'completed':
            telegram_id = code_data.get('telegram_id')
            
            if telegram_id:
                # Ищем/создаем преподавателя
                success, message, teacher_data = auth_bp.auth_service.telegram_login(
                    telegram_id, code_data.get('name')
                )
                
                if success:
                    set_teacher_session(teacher_data['teacher_id'])
                    return jsonify({
                        'status': 'completed',
                        **teacher_data,
                        'authenticated': True
                    })
        
        # Проверяем не истек ли код
        created_at = datetime.fromisoformat(code_data['created_at'])
        if datetime.now() - created_at > timedelta(minutes=10):
            return jsonify({'status': 'expired'})
        
        return jsonify({'status': code_data['status']})
        
    except Exception as e:
        return jsonify({'error': f'Ошибка проверки статуса: {str(e)}'}), 500


@auth_bp.route('/complete_auth_code', methods=['POST'])
def complete_auth_code():
    """Завершает авторизацию по коду (вызывается ботом)"""
    try:
        data = request.json
        auth_code = data.get('auth_code')
        telegram_id = data.get('telegram_id')
        name = data.get('name')
        
        if not auth_code or not telegram_id:
            return jsonify({'error': 'auth_code и telegram_id обязательны'}), 400
        
        # Обновляем статус кода
        auth_bp.auth_service.save_auth_code_file(auth_code, 'completed', telegram_id, name)
        
        return jsonify({'success': True})
        
    except Exception as e:
        return jsonify({'error': f'Ошибка завершения авторизации: {str(e)}'}), 500

