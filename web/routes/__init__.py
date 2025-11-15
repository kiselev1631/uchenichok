"""
Flask blueprints для организации роутов приложения
"""

from .auth import auth_bp
from .teacher import teacher_bp
from .student import student_bp
from .tests import tests_bp
from .admin import admin_bp

__all__ = ['auth_bp', 'teacher_bp', 'student_bp', 'tests_bp', 'admin_bp']

