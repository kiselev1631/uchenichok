"""
Конфигурация приложения УчениЧОК
"""
import os
from datetime import timedelta


class Config:
    """Базовая конфигурация"""
    
    # Flask
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-CHANGE-IN-PRODUCTION')
    DEBUG = False
    TESTING = False
    
    # База данных
    DATABASE_PATH = os.environ.get('DATABASE_PATH', 'src/database/tests.db')
    
    # Сессии
    SESSION_TYPE = 'filesystem'
    SESSION_PERMANENT = True
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)
    SESSION_COOKIE_SECURE = False
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # Email (Flask-Mail)
    MAIL_SERVER = os.environ.get('SMTP_SERVER', 'mail.beget.com')
    MAIL_PORT = int(os.environ.get('SMTP_PORT', '587'))
    MAIL_USERNAME = os.environ.get('SMTP_USERNAME', 'noreply@uchenichok.ru')
    MAIL_PASSWORD = os.environ.get('SMTP_PASSWORD', '')
    MAIL_DEFAULT_SENDER = os.environ.get('FROM_EMAIL', 'noreply@uchenichok.ru')
    MAIL_USE_TLS = True
    MAIL_USE_SSL = False
    
    # CORS
    CORS_ORIGINS = ["https://uchenichok.ru", "http://localhost:8000"]
    CORS_SUPPORTS_CREDENTIALS = True
    
    # AI (DeepSeek)
    DEEPSEEK_API_KEY = os.environ.get('DEEPSEEK_API_KEY', '')
    
    # Telegram Bot
    BOT_TOKEN = os.environ.get('BOT_TOKEN', '')
    
    # Server
    HOST = os.environ.get('HOST', '0.0.0.0')
    PORT = int(os.environ.get('PORT', 5000))
    
    # Webhook для бота (опционально)
    WEBHOOK_URL = os.environ.get('WEBHOOK_URL', None)
    
    # Пути
    AUTH_CODES_DIR = 'web/auth_codes'
    SESSIONS_DIR = 'web/sessions'
    LOGS_DIR = 'logs'


class DevelopmentConfig(Config):
    """Конфигурация для разработки"""
    DEBUG = True
    DATABASE_PATH = 'src/database/tests.db'
    SESSION_COOKIE_SECURE = False


class ProductionConfig(Config):
    """Конфигурация для production"""
    DEBUG = False
    SESSION_COOKIE_SECURE = True  # HTTPS only в production
    DATABASE_PATH = os.environ.get('DATABASE_PATH', '/home/uchenichok/uchenichok/src/database/tests.db')


class TestingConfig(Config):
    """Конфигурация для тестирования"""
    TESTING = True
    DATABASE_PATH = 'tests/test_database.db'
    SESSION_COOKIE_SECURE = False


# Словарь конфигураций
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}


def get_config(config_name=None):
    """
    Получить конфигурацию по имени
    
    Args:
        config_name: имя конфигурации (development, production, testing)
        
    Returns:
        Класс конфигурации
    """
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')
    
    return config.get(config_name, config['default'])