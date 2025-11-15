"""
Вспомогательные функции для аутентификации
"""
from flask import session
from typing import Optional, Dict


def get_current_teacher(db) -> Optional[Dict]:
    """
    Получить текущего авторизованного преподавателя из сессии
    
    Args:
        db: экземпляр Database
        
    Returns:
        Словарь с данными преподавателя или None
    """
    print(f"DEBUG SESSION: keys={list(session.keys())}, teacher_id={session.get('teacher_id')}")
    
    if 'teacher_id' in session:
        teacher = db.get_teacher_by_id(session['teacher_id'])
        print(f"DEBUG SESSION: teacher from DB={teacher}")
        
        if teacher:
            return {
                'teacher_id': teacher[0],
                'name': teacher[2],
                'email': teacher[3]
            }
    
    print("DEBUG SESSION: no valid session")
    return None


def set_teacher_session(teacher_id: int, permanent: bool = True) -> None:
    """
    Установить сессию для преподавателя
    
    Args:
        teacher_id: ID преподавателя
        permanent: сделать сессию постоянной
    """
    session['teacher_id'] = teacher_id
    session.permanent = permanent


def clear_session() -> None:
    """Очистить сессию"""
    session.clear()

