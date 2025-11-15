"""
PostgreSQL Database Manager с SQLAlchemy
"""
from sqlalchemy import create_engine, func
from sqlalchemy.orm import sessionmaker, scoped_session
from sqlalchemy.exc import IntegrityError
from contextlib import contextmanager
from typing import Optional, List, Tuple, Dict
import json

from .postgres_models import Base, Teacher, Test, Question, Student, Result, TestSession


class PostgresDatabase:
    """Менеджер для работы с PostgreSQL"""
    
    def __init__(self, database_url: str, echo: bool = False):
        """
        Args:
            database_url: postgresql://user:password@host:port/dbname
            echo: Логировать SQL запросы
        """
        self.engine = create_engine(
            database_url,
            pool_size=20,
            max_overflow=40,
            pool_pre_ping=True,
            pool_recycle=3600,
            echo=echo
        )
        
        self.SessionLocal = scoped_session(
            sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        )
    
    def init_db(self):
        """Создание всех таблиц"""
        Base.metadata.create_all(bind=self.engine)
    
    @contextmanager
    def get_session(self):
        """Context manager для сессии"""
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
    
    # ============================================================
    # TEACHERS
    # ============================================================
    
    def add_teacher(self, telegram_id: Optional[int] = None, name: str = None, 
                   email: Optional[str] = None, password_hash: Optional[str] = None) -> int:
        """Добавить преподавателя"""
        with self.get_session() as session:
            try:
                teacher = Teacher(
                    telegram_id=telegram_id,
                    name=name,
                    email=email.lower() if email else None,
                    password_hash=password_hash
                )
                session.add(teacher)
                session.flush()
                return teacher.id
            except IntegrityError as e:
                error_msg = str(e).lower()
                if 'email' in error_msg:
                    raise ValueError(f"Email '{email}' уже зарегистрирован")
                elif 'telegram_id' in error_msg:
                    raise ValueError(f"Telegram ID {telegram_id} уже зарегистрирован")
                raise ValueError("Пользователь с такими данными уже существует")
    
    def get_teacher_by_id(self, teacher_id: int) -> Optional[Tuple]:
        """Получить преподавателя по ID"""
        with self.get_session() as session:
            teacher = session.query(Teacher).filter_by(id=teacher_id).first()
            if teacher:
                return (teacher.id, teacher.telegram_id, teacher.name, teacher.email,
                       teacher.password_hash, teacher.is_active, teacher.created_at)
            return None
    
    def get_teacher_by_email(self, email: str) -> Optional[Tuple]:
        """Получить преподавателя по email"""
        with self.get_session() as session:
            teacher = session.query(Teacher).filter_by(email=email.lower()).first()
            if teacher:
                return (teacher.id, teacher.telegram_id, teacher.name, teacher.email,
                       teacher.password_hash, teacher.is_active, teacher.created_at)
            return None
    
    def get_teacher_by_telegram_id(self, telegram_id: int) -> Optional[Tuple]:
        """Получить преподавателя по Telegram ID"""
        with self.get_session() as session:
            teacher = session.query(Teacher).filter_by(telegram_id=telegram_id).first()
            if teacher:
                return (teacher.id, teacher.telegram_id, teacher.name, teacher.email,
                       teacher.password_hash, teacher.is_active, teacher.created_at)
            return None
    
    def authenticate_teacher(self, email: str, password_hash: str) -> Optional[Tuple]:
        """Аутентификация преподавателя"""
        with self.get_session() as session:
            teacher = session.query(Teacher).filter_by(
                email=email.lower(),
                password_hash=password_hash,
                is_active=True
            ).first()
            if teacher:
                return (teacher.id, teacher.telegram_id, teacher.name, teacher.email,
                       teacher.password_hash, teacher.is_active, teacher.created_at)
            return None
    
    def update_teacher_telegram_id(self, teacher_id: int, telegram_id: int) -> bool:
        """Связать преподавателя с Telegram"""
        with self.get_session() as session:
            teacher = session.query(Teacher).filter_by(id=teacher_id).first()
            if teacher:
                teacher.telegram_id = telegram_id
                return True
            return False
    
    # ============================================================
    # TESTS
    # ============================================================
    
    def create_test(self, test_id: str, password: str, title: str, teacher_id: int,
                   question_count: int, time_limit: Optional[int] = None,
                   anti_cheating: bool = False, grading_scale: Optional[str] = None) -> bool:
        """Создать тест"""
        with self.get_session() as session:
            try:
                test = Test(
                    id=test_id,
                    password=password,
                    title=title,
                    teacher_id=teacher_id,
                    question_count=question_count,
                    time_limit=time_limit,
                    anti_cheating=anti_cheating,
                    grading_scale=json.loads(grading_scale) if grading_scale else None
                )
                session.add(test)
                return True
            except IntegrityError:
                return False
    
    def get_test_with_questions(self, test_id: str) -> Optional[Tuple]:
        """Получить тест с вопросами"""
        with self.get_session() as session:
            test = session.query(Test).filter_by(id=test_id).first()
            if test:
                questions = session.query(Question).filter_by(test_id=test_id)\
                    .order_by(Question.question_order).all()
                
                test_tuple = (
                    test.id, test.password, test.title, test.teacher_id,
                    test.question_count, test.time_limit, test.anti_cheating,
                    json.dumps(test.grading_scale) if test.grading_scale else None,
                    test.created_at
                )
                
                questions_list = [
                    (q.id, q.test_id, q.question_order, q.question_text,
                     q.option_a, q.option_b, q.option_c, q.option_d,
                     q.correct_answer, q.points)
                    for q in questions
                ]
                
                return test_tuple, questions_list
            return None
    
    def get_teacher_tests(self, teacher_id: int) -> List[Tuple]:
        """Получить все тесты преподавателя"""
        with self.get_session() as session:
            tests = session.query(Test).filter_by(teacher_id=teacher_id)\
                .order_by(Test.created_at.desc()).all()
            return [
                (t.id, t.password, t.title, t.teacher_id, t.question_count,
                 t.time_limit, t.anti_cheating,
                 json.dumps(t.grading_scale) if t.grading_scale else None,
                 t.created_at)
                for t in tests
            ]
    
    # ============================================================
    # QUESTIONS
    # ============================================================
    
    def add_question(self, test_id: str, question_text: str, options: List[str],
                    correct_answer: str, points: int = 1) -> bool:
        """Добавить вопрос"""
        if len(options) != 4:
            return False
        
        with self.get_session() as session:
            try:
                # Получаем максимальный порядковый номер
                max_order = session.query(func.max(Question.question_order))\
                    .filter_by(test_id=test_id).scalar() or 0
                
                question = Question(
                    test_id=test_id,
                    question_order=max_order + 1,
                    question_text=question_text,
                    option_a=options[0],
                    option_b=options[1],
                    option_c=options[2],
                    option_d=options[3],
                    correct_answer=correct_answer,
                    points=points
                )
                session.add(question)
                return True
            except Exception as e:
                print(f"Error adding question: {e}")
                return False
    
    def get_test_questions(self, test_id: str) -> List[Tuple]:
        """Получить вопросы теста"""
        with self.get_session() as session:
            questions = session.query(Question).filter_by(test_id=test_id)\
                .order_by(Question.question_order).all()
            return [
                (q.id, q.test_id, q.question_order, q.question_text,
                 q.option_a, q.option_b, q.option_c, q.option_d,
                 q.correct_answer, q.points)
                for q in questions
            ]
    
    # ============================================================
    # STUDENTS
    # ============================================================
    
    def add_student(self, telegram_id: int, name: str, group_name: str) -> int:
        """Добавить студента"""
        with self.get_session() as session:
            # Проверяем существующего студента
            student = session.query(Student).filter_by(telegram_id=telegram_id).first()
            if student:
                # Обновляем данные
                student.name = name
                student.group_name = group_name
                session.flush()
                return student.id
            else:
                # Создаем нового
                student = Student(
                    telegram_id=telegram_id,
                    name=name,
                    group_name=group_name
                )
                session.add(student)
                session.flush()
                return student.id
    
    def get_student_by_id(self, student_id: int) -> Optional[Tuple]:
        """Получить студента по ID"""
        with self.get_session() as session:
            student = session.query(Student).filter_by(id=student_id).first()
            if student:
                return (student.id, student.telegram_id, student.name, student.group_name)
            return None
    
    def check_student_by_name_group(self, name: str, group_name: str, test_id: str) -> Optional[Tuple]:
        """Проверить, проходил ли студент тест"""
        with self.get_session() as session:
            result = session.query(Result)\
                .join(Student)\
                .filter(Student.name == name, Student.group_name == group_name, Result.test_id == test_id)\
                .first()
            if result:
                return (result.id, result.student_id, result.test_id, result.score,
                       result.total_points, result.grade, result.answers,
                       result.started_at, result.completed_at, result.time_spent)
            return None
    
    # ============================================================
    # RESULTS
    # ============================================================
    
    def save_result(self, student_id: int, test_id: str, score: int, total_points: int,
                   grade: Optional[str] = None, answers: Optional[str] = None,
                   time_spent: Optional[int] = None):
        """Сохранить результат"""
        with self.get_session() as session:
            result = Result(
                student_id=student_id,
                test_id=test_id,
                score=score,
                total_points=total_points,
                grade=grade,
                answers=json.loads(answers) if answers else None,
                time_spent=time_spent
            )
            session.add(result)
    
    def get_test_results(self, test_id: str) -> List[Tuple]:
        """Получить результаты теста"""
        with self.get_session() as session:
            results = session.query(Result, Student)\
                .join(Student)\
                .filter(Result.test_id == test_id)\
                .order_by(Result.completed_at.desc())\
                .all()
            return [
                (r.Result.id, r.Result.student_id, r.Result.test_id, r.Result.score,
                 r.Result.total_points, r.Result.grade,
                 json.dumps(r.Result.answers) if r.Result.answers else None,
                 r.Result.started_at, r.Result.completed_at, r.Result.time_spent,
                 r.Student.name, r.Student.group_name)
                for r in results
            ]
    
    def calculate_grade(self, score: int, grading_scale: Optional[str]) -> str:
        """Вычислить оценку"""
        if not grading_scale:
            if score >= 90: return "5"
            elif score >= 75: return "4"
            elif score >= 60: return "3"
            else: return "2"
        
        try:
            scale = json.loads(grading_scale)
            for grade, min_score in sorted(scale.items(), key=lambda x: x[1], reverse=True):
                if score >= min_score:
                    return grade
            return "2"
        except:
            return "Н/О"
    
    # ============================================================
    # TEST SESSIONS
    # ============================================================
    
    def start_test_session(self, student_id: int, test_id: str) -> int:
        """Начать сессию тестирования"""
        with self.get_session() as session:
            test_session = TestSession(
                student_id=student_id,
                test_id=test_id
            )
            session.add(test_session)
            session.flush()
            return test_session.id
    
    def get_test_session(self, student_id: int, test_id: str) -> Optional[Tuple]:
        """Получить сессию тестирования"""
        with self.get_session() as session:
            test_session = session.query(TestSession)\
                .filter_by(student_id=student_id, test_id=test_id, is_completed=False)\
                .first()
            if test_session:
                return (test_session.id, test_session.student_id, test_session.test_id,
                       test_session.current_question,
                       json.dumps(test_session.answers) if test_session.answers else None,
                       test_session.start_time, test_session.last_activity,
                       test_session.is_completed)
            return None
    
    def update_test_session(self, session_id: int, current_question: int, answers: Optional[str]):
        """Обновить сессию"""
        with self.get_session() as session:
            test_session = session.query(TestSession).filter_by(id=session_id).first()
            if test_session:
                test_session.current_question = current_question
                test_session.answers = json.loads(answers) if answers else None
                test_session.last_activity = datetime.utcnow()
    
    def complete_test_session(self, session_id: int):
        """Завершить сессию"""
        with self.get_session() as session:
            test_session = session.query(TestSession).filter_by(id=session_id).first()
            if test_session:
                test_session.is_completed = True
    
    # ============================================================
    # ADMIN METHODS (для совместимости)
    # ============================================================
    
    def get_all_teachers(self) -> List[Tuple]:
        """Получить всех преподавателей"""
        with self.get_session() as session:
            teachers = session.query(Teacher).all()
            return [
                (t.id, t.telegram_id, t.name, t.email, t.password_hash,
                 t.is_active, t.created_at)
                for t in teachers
            ]
    
    def get_all_tests(self) -> List[Tuple]:
        """Получить все тесты"""
        with self.get_session() as session:
            tests = session.query(Test).all()
            return [
                (t.id, t.password, t.title, t.teacher_id, t.question_count,
                 t.time_limit, t.anti_cheating,
                 json.dumps(t.grading_scale) if t.grading_scale else None,
                 t.created_at)
                for t in tests
            ]
    
    def get_all_results(self) -> List[Tuple]:
        """Получить все результаты"""
        with self.get_session() as session:
            results = session.query(Result).all()
            return [
                (r.id, r.student_id, r.test_id, r.score, r.total_points, r.grade,
                 json.dumps(r.answers) if r.answers else None,
                 r.started_at, r.completed_at, r.time_spent)
                for r in results
            ]
    
    def get_active_sessions(self) -> int:
        """Получить количество активных сессий"""
        with self.get_session() as session:
            count = session.query(TestSession).filter_by(is_completed=False).count()
            return count

