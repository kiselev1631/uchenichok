"""
Сервис для работы с тестами
"""
from typing import Optional, Dict, List, Tuple
from ..utils.validators import validate_test_data, validate_question_data, validate_student_data
from ..utils.helpers import generate_id, generate_password


class TestService:
    """Сервис для работы с тестами"""
    
    def __init__(self, db):
        self.db = db
    
    def create_test(self, title: str, teacher_id: int, question_count: int,
                   time_limit: Optional[int] = None, anti_cheating: bool = False,
                   grading_scale: Optional[str] = None) -> Tuple[bool, str, Optional[Dict]]:
        """
        Создание нового теста
        
        Returns:
            (success, message, test_data)
        """
        # Валидация
        valid, error_message = validate_test_data(title, question_count)
        if not valid:
            return False, error_message, None
        
        # Проверяем существование преподавателя
        teacher = self.db.get_teacher_by_id(int(teacher_id))
        if not teacher:
            return False, 'Преподаватель не найден', None
        
        # Генерация ID и пароля
        test_id = generate_id(6)
        password = generate_password(6)
        
        # Создание теста
        success = self.db.create_test(
            test_id, password, title, teacher_id, 
            question_count, time_limit, anti_cheating, grading_scale
        )
        
        if success:
            test_data = {
                'test_id': test_id,
                'password': password,
                'title': title
            }
            return True, 'Тест создан успешно', test_data
        else:
            return False, 'Ошибка создания теста', None
    
    def add_question(self, test_id: str, question_text: str, options: List[str],
                    correct_answer: str, points: int = 1) -> Tuple[bool, str]:
        """
        Добавление вопроса к тесту
        
        Returns:
            (success, message)
        """
        # Валидация
        valid, error_message = validate_question_data(question_text, options, correct_answer, points)
        if not valid:
            return False, error_message
        
        # Проверяем существование теста
        test_info = self.db.get_test_with_questions(test_id)
        if not test_info:
            return False, 'Тест не найден'
        
        # Добавляем вопрос
        success = self.db.add_question(test_id, question_text, options, correct_answer, points)
        
        if success:
            return True, 'Вопрос добавлен успешно'
        else:
            return False, 'Ошибка добавления вопроса'
    
    def get_teacher_tests(self, teacher_id: int) -> List:
        """Получить все тесты преподавателя"""
        return self.db.get_teacher_tests(teacher_id)
    
    def get_test_info(self, test_id: str) -> Optional[Dict]:
        """Получить информацию о тесте"""
        test_info = self.db.get_test_with_questions(test_id)
        if not test_info:
            return None
        
        test_data, questions = test_info
        
        return {
            'id': test_id,
            'password': test_data[1],
            'title': test_data[2],
            'teacher_id': test_data[3],
            'question_count': len(questions),
            'time_limit': test_data[5],
            'anti_cheating': test_data[6],
            'grading_scale': test_data[7],
            'created_at': test_data[8]
        }
    
    def verify_test_access(self, test_id: str, password: str) -> Tuple[bool, str]:
        """
        Проверка доступа к тесту
        
        Returns:
            (valid, error_message)
        """
        if not test_id or not password:
            return False, 'Не указан ID теста или пароль'
        
        test = self.db.get_test_with_questions(test_id)
        if not test:
            return False, 'Тест с таким ID не найден'
        
        if test[0][1] != password:  # password field
            return False, 'Неверный пароль'
        
        return True, ''
    
    def delete_test(self, test_id: str, teacher_id: int) -> Tuple[bool, str]:
        """
        Удаление теста
        
        Returns:
            (success, message)
        """
        import sqlite3
        
        # Проверяем владельца теста
        test_info = self.db.get_test_with_questions(test_id)
        if not test_info:
            return False, 'Тест не найден'
        
        if test_info[0][3] != teacher_id:  # teacher_id field
            return False, 'Доступ запрещен'
        
        # Удаляем тест и связанные данные
        try:
            with sqlite3.connect(self.db.db_path) as conn:
                cursor = conn.cursor()
                
                # Каскадное удаление
                cursor.execute("DELETE FROM results WHERE test_id = ?", (test_id,))
                cursor.execute("DELETE FROM test_sessions WHERE test_id = ?", (test_id,))
                cursor.execute("DELETE FROM questions WHERE test_id = ?", (test_id,))
                cursor.execute("DELETE FROM tests WHERE id = ?", (test_id,))
                
                conn.commit()
            
            return True, 'Тест и все связанные данные успешно удалены'
        except Exception as e:
            return False, f'Ошибка удаления теста: {str(e)}'
    
    def register_student(self, telegram_id: int, name: str, group_name: str, test_id: str) -> Tuple[bool, str, Optional[int]]:
        """
        Регистрация студента для прохождения теста
        
        Returns:
            (success, message, student_id)
        """
        # Валидация
        valid, error_message = validate_student_data(name, group_name)
        if not valid:
            return False, error_message, None
        
        if not telegram_id:
            return False, 'Telegram ID обязателен', None
        
        if not test_id:
            return False, 'ID теста обязателен', None
        
        # Проверяем, проходил ли уже студент этот тест
        existing_result = self.db.check_student_by_name_group(name.strip(), group_name.strip(), test_id)
        if existing_result:
            return False, 'Студент с таким именем и группой уже проходил этот тест', None
        
        # Регистрируем студента
        try:
            student_id = self.db.add_student(telegram_id, name.strip(), group_name.strip())
            return True, 'Регистрация успешна', student_id
        except Exception as e:
            return False, f'Ошибка регистрации: {str(e)}', None
    
    def submit_result(self, student_id: int, test_id: str, score: int, total_points: int,
                     answers: Optional[Dict] = None, time_spent: Optional[int] = None) -> Tuple[bool, str, Optional[str]]:
        """
        Сохранение результата прохождения теста
        
        Returns:
            (success, message, grade)
        """
        # Валидация
        if not student_id:
            return False, 'ID студента обязателен', None
        
        if not test_id:
            return False, 'ID теста обязателен', None
        
        if score is None or not isinstance(score, (int, float)):
            return False, 'Некорректный результат', None
        
        if not total_points or not isinstance(total_points, (int, float)) or total_points <= 0:
            return False, 'Некорректное общее количество баллов', None
        
        # Проверяем существование студента и теста
        student = self.db.get_student_by_id(int(student_id))
        if not student:
            return False, 'Студент не найден', None
        
        test_info = self.db.get_test_with_questions(test_id)
        if not test_info:
            return False, 'Тест не найден', None
        
        # Получаем шкалу оценок
        test, questions = test_info
        grading_scale = test[7]  # grading_scale
        grade = self.db.calculate_grade(int((score / total_points) * 100), grading_scale)
        
        # Сохраняем результат
        import json
        answers_json = json.dumps(answers) if answers else None
        
        try:
            self.db.save_result(student_id, test_id, score, total_points, grade, answers_json, time_spent)
            return True, 'Результат сохранен', grade
        except Exception as e:
            return False, f'Ошибка сохранения результата: {str(e)}', None
    
    def get_test_results(self, test_id: str, teacher_id: int) -> Tuple[bool, str, Optional[List]]:
        """
        Получить результаты теста
        
        Returns:
            (success, message, results)
        """
        # Проверяем, что тест принадлежит преподавателю
        test_info = self.db.get_test_with_questions(test_id)
        if not test_info or test_info[0][3] != teacher_id:
            return False, 'Доступ запрещен', None
        
        results = self.db.get_test_results(test_id)
        return True, '', results
    
    def get_detailed_results(self, test_id: str, teacher_id: int) -> Tuple[bool, str, Optional[List]]:
        """
        Получить детальные результаты теста
        
        Returns:
            (success, message, detailed_results)
        """
        # Проверяем права доступа
        success, message, results = self.get_test_results(test_id, teacher_id)
        if not success:
            return False, message, None
        
        detailed_results = []
        for result in results:
            student_info = self.db.get_student_by_id(result[1])
            if student_info:
                detailed_results.append({
                    'student_id': result[1],
                    'student_name': student_info[2],
                    'group_name': student_info[3],
                    'score': result[3],
                    'total_points': result[4],
                    'grade': result[5],
                    'completed_at': result[7]
                })
        
        return True, '', detailed_results

