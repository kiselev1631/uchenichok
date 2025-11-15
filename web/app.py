"""
УчениЧОК - Production версия с PostgreSQL
"""
import os
from datetime import timedelta
from flask import Flask, render_template
from flask_cors import CORS
from flask_session import Session
from flask_mail import Mail

# Импорт blueprints
from routes import auth_bp, teacher_bp, student_bp, tests_bp, admin_bp
from routes.auth import init_auth_bp
from routes.teacher import init_teacher_bp
from routes.tests import init_tests_bp
from routes.admin import init_admin_bp

# Импорт PostgreSQL Database
from models.postgres_database import PostgresDatabase


def create_app():
    """Фабрика приложения Flask"""
    
    app = Flask(__name__)
    
    # ============================================================
    # КОНФИГУРАЦИЯ
    # ============================================================
    
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'CHANGE-THIS-IN-PRODUCTION')
    app.config['DEBUG'] = False
    
    # Сессии
    app.config['SESSION_TYPE'] = 'filesystem'
    app.config['SESSION_PERMANENT'] = True
    app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=24)
    app.config['SESSION_COOKIE_SECURE'] = True
    app.config['SESSION_COOKIE_HTTPONLY'] = True
    app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
    
    # Email
    app.config['MAIL_SERVER'] = os.environ.get('SMTP_SERVER', 'mail.beget.com')
    app.config['MAIL_PORT'] = int(os.environ.get('SMTP_PORT', '587'))
    app.config['MAIL_USERNAME'] = os.environ.get('SMTP_USERNAME')
    app.config['MAIL_PASSWORD'] = os.environ.get('SMTP_PASSWORD')
    app.config['MAIL_DEFAULT_SENDER'] = os.environ.get('FROM_EMAIL')
    app.config['MAIL_USE_TLS'] = True
    app.config['MAIL_USE_SSL'] = False
    
    # ============================================================
    # РАСШИРЕНИЯ
    # ============================================================
    
    CORS(app, supports_credentials=True)
    Session(app)
    mail = Mail(app)
    
    # ============================================================
    # БАЗА ДАННЫХ PostgreSQL
    # ============================================================
    
    database_url = os.environ.get('DATABASE_URL')
    if not database_url:
        raise ValueError("DATABASE_URL не найден в переменных окружения!")
    
    print(f"✅ Connecting to PostgreSQL...")
    db = PostgresDatabase(database_url, echo=False)
    
    # Создаем таблицы
    db.init_db()
    print(f"✅ Database initialized")
    
    # ============================================================
    # BLUEPRINTS
    # ============================================================
    
    auth_codes_dir = os.path.join(os.path.dirname(__file__), 'auth_codes')
    os.makedirs(auth_codes_dir, exist_ok=True)
    
    ai_api_key = os.environ.get('DEEPSEEK_API_KEY')
    
    # Инициализация
    init_auth_bp(db, mail, auth_codes_dir)
    init_teacher_bp(db)
    init_tests_bp(db, ai_api_key)
    init_admin_bp(db, None)  # db_path не нужен для PostgreSQL
    
    # Регистрация
    app.register_blueprint(auth_bp)
    app.register_blueprint(teacher_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(tests_bp)
    app.register_blueprint(admin_bp)
    
    # ============================================================
    # РОУТЫ
    # ============================================================
    
    @app.route('/')
    def index():
        return render_template('index.html')
    
    @app.route('/manifest.json')
    def manifest():
        return render_template('manifest.json'), 200, {'Content-Type': 'application/json'}
    
    @app.route('/sw.js')
    def service_worker():
        return render_template('sw.js'), 200, {'Content-Type': 'application/javascript'}
    
    @app.route('/health')
    def health():
        """Health check endpoint"""
        return {'status': 'ok'}, 200
    
    return app


# Создаем приложение
app = create_app()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
