"""
Валидаторы для проверки входных данных
"""
import re


def validate_email(email: str) -> tuple[bool, str]:
    """
    Валидация email адреса
    
    Returns:
        (is_valid, error_message)
    """
    if not email:
        return False, 'Email обязателен'
    
    email = email.strip().lower()
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    
    if not re.match(email_pattern, email):
        return False, 'Некорректный формат email'
    
    return True, ''


def validate_password(password: str) -> tuple[bool, str]:
    """
    Валидация пароля
    
    Returns:
        (is_valid, error_message)
    """
    if not password:
        return False, 'Пароль обязателен'
    
    if len(password) < 6:
        return False, 'Пароль должен содержать минимум 6 символов'
    
    return True, ''


def validate_test_data(title: str, question_count: int) -> tuple[bool, str]:
    """
    Валидация данных теста
    
    Returns:
        (is_valid, error_message)
    """
    if not title or not title.strip():
        return False, 'Название теста обязательно'
    
    if not question_count or question_count < 1 or question_count > 50:
        return False, 'Количество вопросов должно быть от 1 до 50'
    
    return True, ''


def validate_question_data(question_text: str, options: list, correct_answer: str, points: int) -> tuple[bool, str]:
    """
    Валидация данных вопроса
    
    Returns:
        (is_valid, error_message)
    """
    if not question_text or not question_text.strip():
        return False, 'Текст вопроса обязателен'
    
    if len(options) != 4:
        return False, 'Должно быть ровно 4 варианта ответа'
    
    if not all(options):
        return False, 'Все варианты ответа должны быть заполнены'
    
    if correct_answer not in ['A', 'B', 'C', 'D']:
        return False, 'Правильный ответ должен быть A, B, C или D'
    
    if not isinstance(points, int) or points < 1 or points > 10:
        return False, 'Баллы должны быть от 1 до 10'
    
    return True, ''


def validate_student_data(name: str, group_name: str) -> tuple[bool, str]:
    """
    Валидация данных студента
    
    Returns:
        (is_valid, error_message)
    """
    if not name or not name.strip():
        return False, 'ФИО обязательно'
    
    if not group_name or not group_name.strip():
        return False, 'Группа обязательна'
    
    return True, ''

