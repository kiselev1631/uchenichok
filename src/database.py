import sqlite3
import os
from typing import List, Tuple, Optional

class Database:
    def __init__(self, db_path: str = "database/tests.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.init_db()

    def init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            # Таблица преподавателей
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS teachers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    telegram_id INTEGER UNIQUE,
                    name TEXT NOT NULL,
                    email TEXT UNIQUE,
                    password_hash TEXT,
                    is_active BOOLEAN DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            # Таблица тестов
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS tests (
                    id TEXT PRIMARY KEY,
                    password TEXT NOT NULL,
                    title TEXT NOT NULL,
                    teacher_id INTEGER NOT NULL,
                    question_count INTEGER NOT NULL,
                    time_limit INTEGER, -- в минутах, NULL если без ограничения
                    anti_cheating BOOLEAN DEFAULT 0,
                    grading_scale TEXT, -- JSON с градацией оценок
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (teacher_id) REFERENCES teachers (id)
                )
            ''')
            # Таблица вопросов
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS questions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    test_id TEXT NOT NULL,
                    question_order INTEGER NOT NULL,
                    question_text TEXT NOT NULL,
                    option_a TEXT NOT NULL,
                    option_b TEXT NOT NULL,
                    option_c TEXT NOT NULL,
                    option_d TEXT NOT NULL,
                    correct_answer TEXT NOT NULL,
                    points INTEGER DEFAULT 1,
                    FOREIGN KEY (test_id) REFERENCES tests (id)
                )
            ''')
            # Таблица студентов
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS students (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    telegram_id INTEGER UNIQUE NOT NULL,
                    name TEXT NOT NULL,
                    group_name TEXT NOT NULL
                )
            ''')
            # Таблица результатов
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id INTEGER NOT NULL,
                    test_id TEXT NOT NULL,
                    score INTEGER NOT NULL,
                    total_points INTEGER NOT NULL,
                    grade TEXT, -- оценка по шкале преподавателя
                    answers TEXT, -- JSON с ответами студента
                    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    time_spent INTEGER, -- время в секундах
                    FOREIGN KEY (student_id) REFERENCES students (id),
                    FOREIGN KEY (test_id) REFERENCES tests (id)
                )
            ''')
            # Таблица активных сессий тестирования
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS test_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id INTEGER NOT NULL,
                    test_id TEXT NOT NULL,
                    current_question INTEGER DEFAULT 0,
                    answers TEXT, -- JSON с текущими ответами
                    start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    is_completed BOOLEAN DEFAULT 0,
                    FOREIGN KEY (student_id) REFERENCES students (id),
                    FOREIGN KEY (test_id) REFERENCES tests (id)
                )
            ''')
            conn.commit()

    def add_teacher(self, telegram_id: int = None, name: str = None, email: str = None, password_hash: str = None) -> int:
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                print(f"DEBUG DB: Adding teacher - name: {name}, email: '{email}', telegram_id: {telegram_id}")
                cursor.execute(
                    "INSERT INTO teachers (telegram_id, name, email, password_hash) VALUES (?, ?, ?, ?)",
                    (telegram_id, name, email, password_hash)
                )
                conn.commit()
                teacher_id = cursor.lastrowid
                print(f"DEBUG DB: Teacher added successfully with ID: {teacher_id}")
                return teacher_id
        except sqlite3.IntegrityError as e:
            print(f"DEBUG DB: IntegrityError when adding teacher: {e}")
            # Проверяем, какое поле вызвало ошибку
            error_msg = str(e).lower()
            if 'email' in error_msg:
                raise ValueError(f"Email '{email}' уже зарегистрирован")
            elif 'telegram_id' in error_msg:
                raise ValueError(f"Telegram ID {telegram_id} уже зарегистрирован")
            else:
                raise ValueError(f"Пользователь с такими данными уже существует: {e}")
        except Exception as e:
            print(f"DEBUG DB: Unexpected error when adding teacher: {e}")
            raise

    def update_teacher_telegram_id(self, teacher_id: int, telegram_id: int) -> bool:
        """Связывает существующего преподавателя с Telegram аккаунтом"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE teachers SET telegram_id = ? WHERE id = ?",
                (telegram_id, teacher_id)
            )
            conn.commit()
            return cursor.rowcount > 0

    def get_teacher_by_telegram_id(self, telegram_id: int) -> Optional[Tuple]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM teachers WHERE telegram_id = ?", (telegram_id,))
            return cursor.fetchone()

    def get_teacher_by_email(self, email: str) -> Optional[Tuple]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            print(f"DEBUG DB: Searching for email: '{email}', type: {type(email)}")
            cursor.execute("SELECT * FROM teachers WHERE email = ?", (email,))
            result = cursor.fetchone()
            print(f"DEBUG DB: Query result: {result}")
            return result

    def authenticate_teacher(self, email: str, password_hash: str) -> Optional[Tuple]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM teachers WHERE email = ? AND password_hash = ? AND is_active = 1", (email, password_hash))
            return cursor.fetchone()

    def get_teacher_tests(self, teacher_id: int) -> List[Tuple]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM tests WHERE teacher_id = ?", (teacher_id,))
            return cursor.fetchall()

    def get_teacher_by_id(self, teacher_id: int) -> Optional[Tuple]:
        """Получить преподавателя по ID"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM teachers WHERE id = ?", (teacher_id,))
            return cursor.fetchone()

    def create_test(self, test_id: str, password: str, title: str, teacher_id: int, question_count: int,
                   time_limit: int = None, anti_cheating: bool = False, grading_scale: str = None) -> bool:
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO tests (id, password, title, teacher_id, question_count, time_limit, anti_cheating, grading_scale) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    (test_id, password, title, teacher_id, question_count, time_limit, anti_cheating, grading_scale)
                )
                conn.commit()
                return True
        except sqlite3.IntegrityError:
            return False

    def get_test_with_questions(self, test_id: str) -> Optional[Tuple]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM tests WHERE id = ?", (test_id,))
            test = cursor.fetchone()
            if test:
                cursor.execute("SELECT * FROM questions WHERE test_id = ? ORDER BY question_order", (test_id,))
                questions = cursor.fetchall()
                return test, questions
            return None

    def add_question(self, test_id: str, question_text: str, options: List[str], correct_answer: str, points: int = 1) -> bool:
        if len(options) != 4:
            return False
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO questions (test_id, question_order, question_text, option_a, option_b, option_c, option_d, correct_answer, points) VALUES (?, (SELECT COALESCE(MAX(question_order), 0) + 1 FROM questions WHERE test_id = ?), ?, ?, ?, ?, ?, ?, ?)",
                    (test_id, test_id, question_text, options[0], options[1], options[2], options[3], correct_answer, points)
                )
                conn.commit()
                return True
        except Exception as e:
            print(f"Error adding question: {e}")
            return False

    def get_test_questions(self, test_id: str) -> List[Tuple]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM questions WHERE test_id = ?", (test_id,))
            return cursor.fetchall()

    def verify_test_access(self, test_id: str, password: str) -> bool:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM tests WHERE id = ? AND password = ?", (test_id, password))
            return cursor.fetchone() is not None

    def add_student(self, telegram_id: int, name: str, group_name: str) -> int:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT OR REPLACE INTO students (telegram_id, name, group_name) VALUES (?, ?, ?)",
                (telegram_id, name, group_name)
            )
            conn.commit()
            return cursor.lastrowid

    def save_result(self, student_id: int, test_id: str, score: int, total_points: int, grade: str = None, answers: str = None, time_spent: int = None):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO results (student_id, test_id, score, total_points, grade, answers, time_spent) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (student_id, test_id, score, total_points, grade, answers, time_spent)
            )
            conn.commit()

    def get_student_results(self, student_id: int) -> List[Tuple]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM results WHERE student_id = ?", (student_id,))
            return cursor.fetchall()

    def get_student_by_id(self, student_id: int) -> Optional[Tuple]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM students WHERE id = ?", (student_id,))
            return cursor.fetchone()

    def get_test_results(self, test_id: str) -> List[Tuple]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT r.*, s.name, s.group_name
                FROM results r
                JOIN students s ON r.student_id = s.id
                WHERE r.test_id = ?
                ORDER BY r.completed_at DESC
            """, (test_id,))
            return cursor.fetchall()

    def check_student_test_result(self, student_id: int, test_id: str) -> Optional[Tuple]:
        """Проверяет, проходил ли студент уже этот тест"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM results WHERE student_id = ? AND test_id = ?",
                (student_id, test_id)
            )
            return cursor.fetchone()

    def check_student_by_name_group(self, name: str, group_name: str, test_id: str) -> Optional[Tuple]:
        """Проверяет, проходил ли уже студент с таким именем и группой этот тест"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT r.* FROM results r
                JOIN students s ON r.student_id = s.id
                WHERE s.name = ? AND s.group_name = ? AND r.test_id = ?
            """, (name, group_name, test_id))
            return cursor.fetchone()

    def calculate_grade(self, score: int, grading_scale: str) -> str:
        """Вычисляет оценку по шкале преподавателя"""
        if not grading_scale:
            # Стандартная шкала
            if score >= 90: return "5"
            elif score >= 75: return "4"
            elif score >= 60: return "3"
            else: return "2"

        try:
            import json
            scale = json.loads(grading_scale)
            for grade, min_score in scale.items():
                if score >= min_score:
                    return grade
            return "2"  # Минимальная оценка
        except:
            return "Н/О"

    # Методы для работы с сессиями тестирования
    def start_test_session(self, student_id: int, test_id: str) -> int:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO test_sessions (student_id, test_id) VALUES (?, ?)",
                (student_id, test_id)
            )
            conn.commit()
            return cursor.lastrowid

    def update_test_session(self, session_id: int, current_question: int, answers: str):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE test_sessions SET current_question = ?, answers = ?, last_activity = CURRENT_TIMESTAMP WHERE id = ?",
                (current_question, answers, session_id)
            )
            conn.commit()

    def get_test_session(self, student_id: int, test_id: str) -> Optional[Tuple]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM test_sessions WHERE student_id = ? AND test_id = ? AND is_completed = 0",
                (student_id, test_id)
            )
            return cursor.fetchone()

    def complete_test_session(self, session_id: int):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE test_sessions SET is_completed = 1 WHERE id = ?",
                (session_id,)
            )
            conn.commit()