"""
Вспомогательные функции
"""
import random
import string
from datetime import datetime, timedelta


def generate_id(length: int = 6) -> str:
    """Генерация уникального ID"""
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))


def generate_password(length: int = 6) -> str:
    """Генерация пароля"""
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))


def generate_verification_code() -> str:
    """Генерировать 6-значный код верификации"""
    return ''.join(random.choices(string.digits, k=6))


def hash_password(password: str) -> str:
    """Хеширование пароля"""
    import hashlib
    return hashlib.sha256(password.encode()).hexdigest()


def is_code_expired(created_at: datetime, expiry_minutes: int = 10) -> bool:
    """Проверка истечения срока действия кода"""
    return datetime.now() - created_at > timedelta(minutes=expiry_minutes)

