"""
Blueprint для административных функций
"""
from flask import Blueprint, jsonify, send_file
from datetime import datetime
import io
import os


admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')


def init_admin_bp(db, db_path):
    """Инициализация сервисов для blueprint"""
    admin_bp.db = db
    admin_bp.db_path = db_path


@admin_bp.route('/all_users', methods=['GET'])
def admin_all_users():
    """Получить всех пользователей - ТОЛЬКО ДЛЯ АДМИНИСТРАТОРА"""
    try:
        users = admin_bp.db.get_all_teachers()
        return jsonify(users or [])
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/all_tests', methods=['GET'])
def admin_all_tests():
    """Получить все тесты - ТОЛЬКО ДЛЯ АДМИНИСТРАТОРА"""
    try:
        tests = admin_bp.db.get_all_tests()
        return jsonify(tests or [])
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/stats', methods=['GET'])
def admin_stats():
    """Системная статистика - ТОЛЬКО ДЛЯ АДМИНИСТРАТОРА"""
    try:
        import psutil
        
        # Получаем размеры файлов
        db_size = "N/A"
        if os.path.exists(admin_bp.db_path):
            db_size = f"{os.path.getsize(admin_bp.db_path) / 1024:.1f} KB"
        
        stats = {
            'total_users': len(admin_bp.db.get_all_teachers() or []),
            'total_tests': len(admin_bp.db.get_all_tests() or []),
            'total_results': len(admin_bp.db.get_all_results() or []),
            'active_sessions': admin_bp.db.get_active_sessions() or 0,
            'db_size': db_size,
            'server_memory': f"{psutil.virtual_memory().percent}%",
            'server_cpu': f"{psutil.cpu_percent()}%"
        }
        
        return jsonify(stats)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/backup', methods=['POST'])
def admin_backup():
    """Создать резервную копию БД - ТОЛЬКО ДЛЯ АДМИНИСТРАТОРА"""
    try:
        # Читаем файл базы данных
        with open(admin_bp.db_path, 'rb') as f:
            db_content = f.read()
        
        # Возвращаем как downloadable файл
        return send_file(
            io.BytesIO(db_content),
            mimetype='application/octet-stream',
            as_attachment=True,
            download_name=f'uchenichok_backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.db'
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# Dev endpoints (только для разработки)
@admin_bp.route('/dev/system_info', methods=['GET'])
def dev_system_info():
    """Получение системной информации - ТОЛЬКО ДЛЯ РАЗРАБОТЧИКА"""
    try:
        import psutil
        import platform
        
        info = {
            'server': platform.system() + ' ' + platform.release(),
            'python_version': platform.python_version(),
            'database': 'SQLite',
            'users_count': len(admin_bp.db.get_all_teachers() or []),
            'tests_count': len(admin_bp.db.get_all_tests() or []),
            'results_count': len(admin_bp.db.get_all_results() or []),
            'memory_usage': f"{psutil.virtual_memory().percent}%",
            'cpu_usage': f"{psutil.cpu_percent()}%"
        }
        
        return jsonify(info)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/debug/check_email/<email>', methods=['GET'])
def debug_check_email(email):
    """Отладочный endpoint для проверки email"""
    try:
        import sqlite3
        with sqlite3.connect(admin_bp.db_path) as conn:
            cursor = conn.cursor()
            
            # Проверяем все записи в таблице
            cursor.execute("SELECT COUNT(*) FROM teachers")
            total_count = cursor.fetchone()[0]
            
            # Проверяем записи с этим email
            cursor.execute("SELECT * FROM teachers WHERE email = ?", (email,))
            matching = cursor.fetchall()
            
            # Проверяем все email в базе
            cursor.execute("SELECT id, email FROM teachers")
            all_emails = cursor.fetchall()
            
            return jsonify({
                'total_teachers': total_count,
                'matching_records': len(matching),
                'matching_data': matching,
                'all_emails': all_emails,
                'searched_email': email
            })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

