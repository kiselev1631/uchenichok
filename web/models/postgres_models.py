"""
SQLAlchemy модели для PostgreSQL
Production-ready версия
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class Teacher(Base):
    """Модель преподавателя"""
    __tablename__ = 'teachers'
    
    id = Column(Integer, primary_key=True)
    telegram_id = Column(Integer, unique=True, nullable=True, index=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=True, index=True)
    password_hash = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    tests = relationship('Test', back_populates='teacher', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Teacher {self.name}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'telegram_id': self.telegram_id,
            'name': self.name,
            'email': self.email,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Test(Base):
    """Модель теста"""
    __tablename__ = 'tests'
    
    id = Column(String(50), primary_key=True)
    password = Column(String(50), nullable=False)
    title = Column(String(500), nullable=False)
    teacher_id = Column(Integer, ForeignKey('teachers.id', ondelete='CASCADE'), nullable=False, index=True)
    question_count = Column(Integer, nullable=False)
    time_limit = Column(Integer, nullable=True)
    anti_cheating = Column(Boolean, default=False)
    grading_scale = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    teacher = relationship('Teacher', back_populates='tests')
    questions = relationship('Question', back_populates='test', cascade='all, delete-orphan')
    results = relationship('Result', back_populates='test', cascade='all, delete-orphan')
    sessions = relationship('TestSession', back_populates='test', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Test {self.title}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'password': self.password,
            'title': self.title,
            'teacher_id': self.teacher_id,
            'question_count': self.question_count,
            'time_limit': self.time_limit,
            'anti_cheating': self.anti_cheating,
            'grading_scale': self.grading_scale,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Question(Base):
    """Модель вопроса"""
    __tablename__ = 'questions'
    
    id = Column(Integer, primary_key=True)
    test_id = Column(String(50), ForeignKey('tests.id', ondelete='CASCADE'), nullable=False, index=True)
    question_order = Column(Integer, nullable=False)
    question_text = Column(Text, nullable=False)
    option_a = Column(Text, nullable=False)
    option_b = Column(Text, nullable=False)
    option_c = Column(Text, nullable=False)
    option_d = Column(Text, nullable=False)
    correct_answer = Column(String(1), nullable=False)
    points = Column(Integer, default=1)
    
    # Relationships
    test = relationship('Test', back_populates='questions')
    
    def __repr__(self):
        return f'<Question {self.id}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'test_id': self.test_id,
            'question_order': self.question_order,
            'question_text': self.question_text,
            'option_a': self.option_a,
            'option_b': self.option_b,
            'option_c': self.option_c,
            'option_d': self.option_d,
            'correct_answer': self.correct_answer,
            'points': self.points
        }


class Student(Base):
    """Модель студента"""
    __tablename__ = 'students'
    
    id = Column(Integer, primary_key=True)
    telegram_id = Column(Integer, unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    group_name = Column(String(100), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    results = relationship('Result', back_populates='student', cascade='all, delete-orphan')
    test_sessions = relationship('TestSession', back_populates='student', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Student {self.name}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'telegram_id': self.telegram_id,
            'name': self.name,
            'group_name': self.group_name,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Result(Base):
    """Модель результата"""
    __tablename__ = 'results'
    
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey('students.id', ondelete='CASCADE'), nullable=False, index=True)
    test_id = Column(String(50), ForeignKey('tests.id', ondelete='CASCADE'), nullable=False, index=True)
    score = Column(Integer, nullable=False)
    total_points = Column(Integer, nullable=False)
    grade = Column(String(10), nullable=True)
    answers = Column(JSON, nullable=True)
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, default=datetime.utcnow, index=True)
    time_spent = Column(Integer, nullable=True)
    
    # Relationships
    student = relationship('Student', back_populates='results')
    test = relationship('Test', back_populates='results')
    
    def __repr__(self):
        return f'<Result student={self.student_id} test={self.test_id}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'test_id': self.test_id,
            'score': self.score,
            'total_points': self.total_points,
            'grade': self.grade,
            'answers': self.answers,
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'time_spent': self.time_spent
        }


class TestSession(Base):
    """Модель сессии тестирования"""
    __tablename__ = 'test_sessions'
    
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey('students.id', ondelete='CASCADE'), nullable=False, index=True)
    test_id = Column(String(50), ForeignKey('tests.id', ondelete='CASCADE'), nullable=False, index=True)
    current_question = Column(Integer, default=0)
    answers = Column(JSON, nullable=True)
    start_time = Column(DateTime, default=datetime.utcnow)
    last_activity = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_completed = Column(Boolean, default=False, index=True)
    
    # Relationships
    student = relationship('Student', back_populates='test_sessions')
    test = relationship('Test', back_populates='sessions')
    
    def __repr__(self):
        return f'<TestSession {self.id}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'test_id': self.test_id,
            'current_question': self.current_question,
            'answers': self.answers,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'last_activity': self.last_activity.isoformat() if self.last_activity else None,
            'is_completed': self.is_completed
        }

