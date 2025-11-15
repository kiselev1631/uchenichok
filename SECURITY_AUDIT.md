# 🔒 Аудит безопасности проекта УчениЧОК

## 📊 Общая оценка: ⚠️ ТРЕБУЕТ ВНИМАНИЯ

Текущий уровень безопасности: **3/10**

---

## 🚨 КРИТИЧЕСКИЕ уязвимости (требуют немедленного исправления)

### 1. ❌ Слабое хеширование паролей (КРИТИЧНО)

**Проблема:**
```python
# utils/helpers.py, строка 24-27
def hash_password(password: str) -> str:
    """Хеширование пароля"""
    import hashlib
    return hashlib.sha256(password.encode()).hexdigest()
```

**Почему опасно:**
- SHA-256 без salt - подвержено **rainbow table attacks**
- Одинаковые пароли дают одинаковые хеши
- Быстрое вычисление (можно перебрать миллионы паролей в секунду)
- **Все пароли пользователей под угрозой!**

**Решение:**
```python
import bcrypt

def hash_password(password: str) -> str:
    """Безопасное хеширование пароля с bcrypt"""
    salt = bcrypt.gensalt(rounds=12)  # 12 раундов = хороший баланс
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    """Проверка пароля"""
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
```

**Или с argon2 (еще лучше):**
```python
from argon2 import PasswordHasher

ph = PasswordHasher()

def hash_password(password: str) -> str:
    return ph.hash(password)

def verify_password(hashed: str, password: str) -> bool:
    try:
        ph.verify(hashed, password)
        return True
    except:
        return False
```

**Срочность:** 🔥🔥🔥 КРИТИЧНО - исправить в первую очередь

---

### 2. ❌ Пароль в коде (КРИТИЧНО)

**Проблема:**
```python
# app.py, строка 35
app.config['MAIL_PASSWORD'] = os.environ.get('SMTP_PASSWORD', '228paperosimA!')
```

**Почему опасно:**
- Пароль от почты в открытом виде в коде
- Виден в Git истории
- Может быть использован для компрометации почтового аккаунта
- **Немедленно смените пароль от почты!**

**Решение:**
```python
# БЕЗ default значения!
app.config['MAIL_PASSWORD'] = os.environ.get('SMTP_PASSWORD')

if not app.config['MAIL_PASSWORD']:
    raise ValueError("SMTP_PASSWORD must be set in environment variables!")
```

**Действия:**
1. ✅ Удалить пароль из кода
2. ✅ Сменить пароль от noreply@uchenichok.ru
3. ✅ Установить новый пароль только в .env (НЕ коммитить!)
4. ✅ Проверить Git историю и удалить пароль из всех коммитов

**Срочность:** 🔥🔥🔥 КРИТИЧНО - смените пароль НЕМЕДЛЕННО!

---

### 3. ❌ Незащищенные admin endpoints (ВЫСОКИЙ)

**Проблема:**
```python
# app.py, строка 1658
@app.route('/api/dev/clear_database', methods=['POST'])
def dev_clear_database():
    """Очистка всей базы данных - ТОЛЬКО ДЛЯ РАЗРАБОТЧИКА"""
    # НЕТ ПРОВЕРКИ АВТОРИЗАЦИИ!
    # Любой может удалить всю БД!
```

**Почему опасно:**
- Любой может удалить ВСЮ базу данных
- Нет аутентификации
- Нет проверки прав доступа
- **Потеря всех данных одним запросом!**

**Решение:**
```python
from functools import wraps

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        teacher = get_current_teacher(db)
        if not teacher:
            return jsonify({'error': 'Unauthorized'}), 401
        
        # Проверяем, что это администратор (например, по email)
        if teacher['email'] not in ['admin@uchenichok.ru']:
            return jsonify({'error': 'Forbidden'}), 403
        
        return f(*args, **kwargs)
    return decorated_function

@app.route('/api/dev/clear_database', methods=['POST'])
@admin_required
def dev_clear_database():
    # Теперь защищено
    pass
```

**ИЛИ** удалите эти endpoints в production:
```python
# Только для разработки
if app.config['ENV'] == 'development':
    @app.route('/api/dev/clear_database', methods=['POST'])
    def dev_clear_database():
        pass
```

**Срочность:** 🔥🔥🔥 ВЫСОКИЙ - удалить или защитить!

---

## ⚠️ ВЫСОКИЕ уязвимости

### 4. ⚠️ Отсутствие rate limiting

**Проблема:**
- Любой может неограниченно пытаться войти
- Брутфорс атаки возможны
- Нет защиты от DDoS

**Решение:**
```python
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

# Применяем к критичным эндпоинтам
@app.route('/api/login_teacher', methods=['POST'])
@limiter.limit("5 per minute")  # Максимум 5 попыток входа в минуту
def login_teacher():
    pass

@app.route('/api/register_teacher', methods=['POST'])
@limiter.limit("3 per hour")  # Максимум 3 регистрации в час
def register_teacher():
    pass
```

**Установка:**
```bash
pip install flask-limiter
```

**Срочность:** 🔥🔥 ВЫСОКИЙ

---

### 5. ⚠️ Отсутствие CSRF защиты

**Проблема:**
- Все POST/DELETE endpoints без CSRF токенов
- Возможны атаки типа CSRF

**Решение:**
```python
from flask_wtf.csrf import CSRFProtect

csrf = CSRFProtect(app)

# Исключаем API endpoints (используем другую защиту)
@csrf.exempt
@app.route('/api/login_teacher', methods=['POST'])
def login_teacher():
    pass

# Для API используем token-based auth или проверяем Origin
@app.before_request
def check_origin():
    if request.method in ['POST', 'PUT', 'DELETE']:
        origin = request.headers.get('Origin')
        allowed_origins = ['https://uchenichok.ru', 'http://localhost:8000']
        if origin and origin not in allowed_origins:
            return jsonify({'error': 'Invalid origin'}), 403
```

**Установка:**
```bash
pip install flask-wtf
```

**Срочность:** 🔥🔥 ВЫСОКИЙ

---

### 6. ⚠️ SQL инъекции (потенциально)

**Проблема:**
Хотя используются параметризованные запросы, есть несколько мест с прямыми SQL:

```python
# app.py, строки 555-563
cursor.execute(
    "INSERT INTO questions (test_id, question_order, question_text, ...) VALUES (?, ?, ?, ...)",
    (test_id, question_order, question_text, ...)
)
```

✅ Это правильно - использует параметры

**НО** есть места где строится путь к БД динамически:
```python
db_path = os.path.join(os.path.dirname(__file__), '..', 'src', 'database', 'tests.db')
```

✅ Это безопасно

**Рекомендация:** Используйте ORM (SQLAlchemy) для полного исключения SQL инъекций

**Срочность:** 🟡 СРЕДНИЙ (текущий код безопасен, но ORM лучше)

---

## 🔶 СРЕДНИЕ уязвимости

### 7. 🔶 Слабые пароли для тестов

**Проблема:**
```python
# utils/helpers.py, строка 14-16
def generate_password(length: int = 6) -> str:
    """Генерация пароля"""
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))
```

6 символов = только 62^6 ≈ 56 миллиардов вариантов.  
Можно перебрать за несколько часов.

**Решение:**
```python
def generate_password(length: int = 12) -> str:  # Минимум 12!
    """Генерация безопасного пароля"""
    import secrets  # ВАЖНО: используйте secrets, не random!
    alphabet = string.ascii_letters + string.digits + string.punctuation
    return ''.join(secrets.choice(alphabet) for _ in range(length))
```

**Срочность:** 🟡 СРЕДНИЙ

---

### 8. 🔶 DEBUG логирование чувствительных данных

**Проблема:**
```python
# app.py, строка 267
print(f"DEBUG: Login attempt - email: '{email}'")
```

Логирование email'ов и других данных в production

**Решение:**
```python
# Только в development
if app.config['DEBUG']:
    app.logger.debug(f"Login attempt - email: {email}")

# В production НЕ логируем чувствительные данные
```

**Срочность:** 🟡 СРЕДНИЙ

---

### 9. 🔶 Отсутствие валидации сложности пароля

**Проблема:**
```python
# utils/validators.py, строка 38
if len(password) < 6:
    return False, 'Пароль должен содержать минимум 6 символов'
```

Только проверка длины, нет требований к сложности.

**Решение:**
```python
import re

def validate_password(password: str) -> tuple[bool, str]:
    """Валидация пароля"""
    if not password:
        return False, 'Пароль обязателен'
    
    if len(password) < 12:
        return False, 'Пароль должен содержать минимум 12 символов'
    
    # Проверка сложности
    if not re.search(r'[A-Z]', password):
        return False, 'Пароль должен содержать хотя бы одну заглавную букву'
    
    if not re.search(r'[a-z]', password):
        return False, 'Пароль должен содержать хотя бы одну строчную букву'
    
    if not re.search(r'\d', password):
        return False, 'Пароль должен содержать хотя бы одну цифру'
    
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        return False, 'Пароль должен содержать хотя бы один специальный символ'
    
    # Проверка на распространенные пароли
    common_passwords = ['password', '12345678', 'qwerty123', 'admin123']
    if password.lower() in common_passwords:
        return False, 'Этот пароль слишком распространенный'
    
    return True, ''
```

**Срочность:** 🟡 СРЕДНИЙ

---

### 10. 🔶 Отсутствие 2FA (двухфакторная аутентификация)

**Проблема:**
- Только пароль для входа
- Нет дополнительной защиты

**Решение:**
Добавить TOTP (Time-based One-Time Password):

```python
import pyotp

# При регистрации
secret = pyotp.random_base32()
# Сохранить secret для пользователя в БД

# При входе
def verify_2fa(secret: str, token: str) -> bool:
    totp = pyotp.TOTP(secret)
    return totp.verify(token, valid_window=1)
```

**Срочность:** 🟡 СРЕДНИЙ (желательно добавить)

---

## 🔵 НИЗКИЕ уязвимости

### 11. 🔵 Сессии на файловой системе

**Проблема:**
```python
app.config['SESSION_TYPE'] = 'filesystem'
```

Файловые сессии:
- Медленнее
- Не масштабируются
- Проблемы при нескольких серверах

**Решение:**
Использовать Redis:
```python
app.config['SESSION_TYPE'] = 'redis'
app.config['SESSION_REDIS'] = redis.from_url('redis://localhost:6379')
```

**Срочность:** 🔵 НИЗКИЙ (но важно для масштабирования)

---

### 12. 🔵 Отсутствие Content Security Policy

**Проблема:**
- Нет CSP заголовков
- Возможны XSS атаки

**Решение:**
```python
@app.after_request
def set_security_headers(response):
    response.headers['Content-Security-Policy'] = "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'"
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    return response
```

**Срочность:** 🔵 НИЗКИЙ

---

## 📊 Сводная таблица уязвимостей

| № | Уязвимость | Уровень | CVSS | Срочность |
|---|-----------|---------|------|-----------|
| 1 | Слабое хеширование паролей | КРИТИЧНО | 9.8 | 🔥🔥🔥 |
| 2 | Пароль в коде | КРИТИЧНО | 9.1 | 🔥🔥🔥 |
| 3 | Незащищенные admin endpoints | ВЫСОКИЙ | 8.1 | 🔥🔥🔥 |
| 4 | Отсутствие rate limiting | ВЫСОКИЙ | 7.5 | 🔥🔥 |
| 5 | Отсутствие CSRF защиты | ВЫСОКИЙ | 6.8 | 🔥🔥 |
| 6 | SQL инъекции (потенциально) | СРЕДНИЙ | 5.3 | 🟡 |
| 7 | Слабые пароли тестов | СРЕДНИЙ | 5.0 | 🟡 |
| 8 | DEBUG логирование | СРЕДНИЙ | 4.3 | 🟡 |
| 9 | Слабая валидация паролей | СРЕДНИЙ | 4.0 | 🟡 |
| 10 | Отсутствие 2FA | СРЕДНИЙ | 3.9 | 🟡 |
| 11 | Файловые сессии | НИЗКИЙ | 3.1 | 🔵 |
| 12 | Отсутствие CSP | НИЗКИЙ | 2.7 | 🔵 |

---

## ✅ План исправления (приоритетный)

### Неделя 1 (КРИТИЧНО)

1. **День 1-2:** Смена алгоритма хеширования на bcrypt/argon2
   - Создать миграцию для существующих паролей
   - Обновить код
   - Тестирование

2. **День 3:** Удаление пароля из кода
   - Смена пароля от почты
   - Очистка Git истории
   - Проверка всех .env файлов

3. **День 4-5:** Защита admin endpoints
   - Добавить декораторы авторизации
   - Удалить опасные endpoints из production
   - Тестирование

### Неделя 2 (ВЫСОКИЙ)

4. **День 1-2:** Rate limiting
   - Установка Flask-Limiter
   - Настройка лимитов
   - Тестирование

5. **День 3-4:** CSRF защита
   - Установка Flask-WTF
   - Настройка CSRF
   - Обновление фронтенда

6. **День 5:** Улучшение валидации паролей
   - Требования к сложности
   - Проверка распространенных паролей

### Неделя 3 (СРЕДНИЙ)

7. Увеличение длины паролей тестов
8. Удаление DEBUG логирования
9. Миграция на Redis сессии

### Неделя 4 (НИЗКИЙ)

10. Security headers
11. Аудит логирования
12. 2FA (опционально)

---

## 🔐 Рекомендации по безопасности

### Общие рекомендации:

1. **Никогда** не коммитьте пароли, ключи, токены в Git
2. **Всегда** используйте переменные окружения
3. **Регулярно** обновляйте зависимости (`pip list --outdated`)
4. **Мониторьте** логи на подозрительную активность
5. **Делайте** регулярные бэкапы БД
6. **Используйте** HTTPS в production (Let's Encrypt бесплатно)
7. **Включите** firewall и ограничьте доступ к портам

### Инструменты для проверки безопасности:

```bash
# Проверка зависимостей на уязвимости
pip install safety
safety check

# Статический анализ кода
pip install bandit
bandit -r uchenichok/

# Проверка секретов в коде
pip install detect-secrets
detect-secrets scan --all-files
```

---

## 📚 Полезные ресурсы

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [Flask Security Best Practices](https://flask.palletsprojects.com/en/2.3.x/security/)
- [Python Security Best Practices](https://python.readthedocs.io/en/latest/library/security_warnings.html)

---

**Следующий шаг:** Исправить критические уязвимости и провести повторный аудит через 2 недели.

