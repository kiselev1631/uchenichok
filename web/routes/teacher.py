"""
Blueprint для работы с преподавателями
"""
from flask import Blueprint, render_template, session, redirect
from ..utils.auth_helpers import get_current_teacher


teacher_bp = Blueprint('teacher', __name__, url_prefix='/teacher')


def init_teacher_bp(db):
    """Инициализация сервисов для blueprint"""
    teacher_bp.db = db


@teacher_bp.route('/login')
def teacher_login():
    """Страница входа преподавателя"""
    return render_template('teacher_login.html')


@teacher_bp.route('/dashboard/<int:teacher_id>')
def teacher_dashboard(teacher_id):
    """Дашборд преподавателя"""
    # Проверяем сессию
    if 'teacher_id' not in session or session['teacher_id'] != teacher_id:
        return redirect('/teacher/login')
    return render_template('teacher_dashboard.html', teacher_id=teacher_id)


@teacher_bp.route('/results/<test_id>')
def teacher_results(test_id):
    """Результаты теста"""
    # Проверяем авторизацию
    teacher = get_current_teacher(teacher_bp.db)
    if not teacher:
        return redirect('/teacher/login')
    return render_template('gradebook.html', test_id=test_id)


@teacher_bp.route('/')
def teacher():
    """Главная страница преподавателя"""
    # Проверяем сессию
    if 'teacher_id' not in session:
        return redirect('/teacher/login')
    return render_template('teacher.html')


@teacher_bp.route('/create')
def teacher_create():
    """Страница создания теста"""
    # Проверяем сессию
    if 'teacher_id' not in session:
        return redirect('/teacher/login')
    return render_template('teacher_create.html')

