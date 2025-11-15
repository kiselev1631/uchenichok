"""
Blueprint для работы со студентами
"""
from flask import Blueprint, render_template


student_bp = Blueprint('student', __name__, url_prefix='/student')


@student_bp.route('/')
def student():
    """Страница для студентов"""
    return render_template('student.html')

