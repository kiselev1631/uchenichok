"""
Сервис аутентификации и авторизации
"""
import os
import json
from datetime import datetime, timedelta
from typing import Optional, Dict, Tuple
from ..utils.helpers import generate_verification_code, hash_password, is_code_expired
from ..utils.validators import validate_email, validate_password


class AuthService:
    """Сервис для работы с аутентификацией"""
    
    def __init__(self, db, auth_codes_dir: str):
        self.db = db
        self.auth_codes_dir = auth_codes_dir
        os.makedirs(self.auth_codes_dir, exist_ok=True)
    
    def register_teacher(self, name: str, email: str, password: str, telegram_id: Optional[int] = None) -> Tuple[bool, str, Optional[int]]:
        """
        Регистрация нового преподавателя
        
        Returns:
            (success, message, teacher_id)
        """
        # Валидация
        if not name or not name.strip():
            return False, 'Имя обязательно', None
        
        valid_email, email_error = validate_email(email)
        if not valid_email:
            return False, email_error, None
        
        valid_password, password_error = validate_password(password)
        if not valid_password:
            return False, password_error, None
        
        # Нормализация email
        email = email.strip().lower()
        
        # Проверка существующего email
        try:
            existing_teacher = self.db.get_teacher_by_email(email)
            if existing_teacher:
                return False, 'Email уже зарегистрирован', None
        except Exception as e:
            return False, f'Ошибка проверки email: {str(e)}', None
        
        # Регистрация
        try:
            password_hash = hash_password(password)
            teacher_id = self.db.add_teacher(
                telegram_id=telegram_id,
                name=name.strip(),
                email=email,
                password_hash=password_hash
            )
            return True, 'Регистрация завершена успешно', teacher_id
        except ValueError as e:
            return False, str(e), None
        except Exception as e:
            return False, f'Ошибка регистрации: {str(e)}', None
    
    def login_teacher(self, email: str, password: str) -> Tuple[bool, str, Optional[Dict]]:
        """
        Вход преподавателя
        
        Returns:
            (success, message, teacher_data)
        """
        if not email or not password:
            return False, 'Email и пароль обязательны', None
        
        email = email.strip().lower()
        password_hash = hash_password(password)
        
        teacher = self.db.authenticate_teacher(email, password_hash)
        if teacher:
            teacher_data = {
                'teacher_id': teacher[0],
                'name': teacher[2],
                'email': teacher[3]
            }
            return True, 'Вход выполнен успешно', teacher_data
        else:
            return False, 'Неверный email или пароль', None
    
    def telegram_login(self, telegram_id: int, name: Optional[str] = None) -> Tuple[bool, str, Optional[Dict]]:
        """
        Вход через Telegram
        
        Returns:
            (success, message, teacher_data)
        """
        if not telegram_id:
            return False, 'Telegram ID обязателен', None
        
        try:
            # Проверяем, существует ли преподаватель
            teacher = self.db.get_teacher_by_telegram_id(int(telegram_id))
            
            if teacher:
                # Преподаватель уже зарегистрирован
                teacher_data = {
                    'teacher_id': teacher[0],
                    'name': teacher[2],
                    'email': teacher[3]
                }
                return True, 'Вход выполнен успешно', teacher_data
            else:
                # Регистрируем нового преподавателя
                if not name:
                    name = f'Пользователь Telegram {telegram_id}'
                
                teacher_id = self.db.add_teacher(
                    telegram_id=int(telegram_id),
                    name=name,
                    email=None,
                    password_hash=None
                )
                
                teacher_data = {
                    'teacher_id': teacher_id,
                    'name': name,
                    'email': None
                }
                return True, 'Регистрация через Telegram выполнена успешно', teacher_data
        except Exception as e:
            return False, f'Ошибка авторизации через Telegram: {str(e)}', None
    
    # Методы для работы с кодами авторизации
    def save_auth_code_file(self, auth_code: str, status: str = 'pending', 
                           telegram_id: Optional[int] = None, name: Optional[str] = None) -> None:
        """Сохранить код авторизации в файл"""
        code_data = {
            'status': status,
            'created_at': datetime.now().isoformat(),
            'telegram_id': telegram_id,
            'name': name
        }
        filepath = os.path.join(self.auth_codes_dir, f'{auth_code}.json')
        with open(filepath, 'w') as f:
            json.dump(code_data, f)
    
    def load_auth_code_file(self, auth_code: str) -> Optional[Dict]:
        """Загрузить код авторизации из файла"""
        filepath = os.path.join(self.auth_codes_dir, f'{auth_code}.json')
        if os.path.exists(filepath):
            try:
                with open(filepath, 'r') as f:
                    return json.load(f)
            except:
                return None
        return None
    
    def cleanup_expired_codes(self) -> None:
        """Удалить истекшие коды"""
        now = datetime.now()
        for filename in os.listdir(self.auth_codes_dir):
            if filename.endswith('.json'):
                filepath = os.path.join(self.auth_codes_dir, filename)
                try:
                    with open(filepath, 'r') as f:
                        data = json.load(f)
                    created_at = datetime.fromisoformat(data['created_at'])
                    if is_code_expired(created_at, expiry_minutes=10):
                        os.remove(filepath)
                except:
                    pass

