"""
Сервис для генерации тестов через AI (DeepSeek)
"""
import os
import sys
import json
import math
import time
import logging
import requests
from typing import Dict, List, Optional, Tuple
from ..utils.helpers import generate_id, generate_password


logger = logging.getLogger(__name__)


class AIService:
    """Сервис для генерации тестов через AI"""
    
    def __init__(self, db, api_key: Optional[str] = None):
        self.db = db
        self.api_key = api_key or os.environ.get('DEEPSEEK_API_KEY')
        self.api_url = 'https://api.deepseek.com/v1/chat/completions'
        self.batch_size = 3  # Количество вопросов в одном батче
    
    def generate_test(self, topic: str, difficulty: str, question_count: int,
                     teacher_id: int, instructions: Optional[str] = None,
                     education_level: Optional[str] = None,
                     question_types: Optional[List[str]] = None) -> Tuple[bool, str, Optional[Dict]]:
        """
        Генерация теста через AI
        
        Returns:
            (success, message, test_data)
        """
        logger.info("=== AI test generation started ===")
        sys.stderr.write("\n" + "="*80 + "\n")
        sys.stderr.write("🚀 AI GENERATION STARTED\n")
        sys.stderr.write("="*80 + "\n")
        sys.stderr.flush()
        
        # Валидация
        if not topic or not topic.strip():
            return False, 'Тема теста обязательна', None
        
        if not self.api_key:
            logger.error("DeepSeek API key not configured")
            return False, 'API ключ DeepSeek не настроен', None
        
        if question_count < 5 or question_count > 50:
            return False, 'Количество вопросов должно быть от 5 до 50', None
        
        # Проверяем существование преподавателя
        teacher = self.db.get_teacher_by_id(int(teacher_id))
        if not teacher:
            return False, 'Преподаватель не найден', None
        
        logger.info(f"Generating {question_count} questions on topic: {topic}")
        
        # Генерация вопросов батчами
        all_questions = []
        num_batches = math.ceil(question_count / self.batch_size)
        
        logger.info(f"🔄 BATCHING STRATEGY: {num_batches} batches × {self.batch_size} questions")
        sys.stderr.write(f"\n{'='*80}\n")
        sys.stderr.write(f"🔄 GENERATING {question_count} QUESTIONS IN {num_batches} BATCHES\n")
        sys.stderr.write(f"{'='*80}\n\n")
        sys.stderr.flush()
        
        for batch_num in range(num_batches):
            batch_start = batch_num * self.batch_size
            batch_count = min(self.batch_size, question_count - batch_start)
            
            logger.info(f"📦 Batch {batch_num + 1}/{num_batches}: Generating {batch_count} questions")
            sys.stderr.write(f"\n{'─'*80}\n")
            sys.stderr.write(f"📦 BATCH {batch_num + 1}/{num_batches}: {batch_count} questions\n")
            sys.stderr.write(f"{'─'*80}\n")
            sys.stderr.flush()
            
            # Генерируем батч
            success, message, batch_questions = self._generate_batch(
                topic, difficulty, batch_count, instructions, education_level, question_types
            )
            
            if success and batch_questions:
                all_questions.extend(batch_questions)
                logger.info(f"✅ Batch {batch_num + 1} completed! Total: {len(all_questions)}")
            else:
                logger.warning(f"⚠️ Batch {batch_num + 1} failed: {message}")
            
            # Задержка между батчами
            if batch_num < num_batches - 1:
                time.sleep(0.5)
        
        # Проверяем результаты
        if len(all_questions) == 0:
            logger.error("❌ No questions were generated")
            return False, 'Не удалось сгенерировать вопросы. Проверьте логи.', None
        
        # Валидация и исправление вопросов
        validated_questions = self._validate_and_fix_questions(all_questions, question_count)
        
        if len(validated_questions) == 0:
            return False, 'ИИ не смог сгенерировать корректные вопросы. Попробуйте изменить тему.', None
        
        logger.info(f"Successfully validated {len(validated_questions)} questions")
        
        # Создаем тест в базе данных
        test_id = generate_id(6)
        password = generate_password(6)
        title = self._generate_test_title(topic, difficulty)
        
        if not self.db.create_test(test_id, password, title, teacher_id, len(validated_questions)):
            return False, 'Ошибка создания теста в базе данных', None
        
        # Добавляем вопросы
        for i, question in enumerate(validated_questions):
            sys.stderr.write(f"\n💾 SAVING Question {i+1}:\n")
            sys.stderr.write(f"   question: '{question['question']}'\n")
            sys.stderr.write(f"   options: {question['options']}\n")
            sys.stderr.flush()
            
            success = self.db.add_question(
                test_id,
                question['question'],
                question['options'],
                question['correct_answer'],
                question.get('points', 1)
            )
            if not success:
                logger.error(f"Failed to add question {i+1}")
        
        logger.info(f"Test created successfully: {test_id}")
        
        test_data = {
            'test_id': test_id,
            'password': password,
            'title': title,
            'question_count': len(validated_questions)
        }
        
        sys.stderr.write(f"\n{'='*80}\n")
        sys.stderr.write(f"✅ SUCCESS! Test created: {test_id}\n")
        sys.stderr.write(f"{'='*80}\n\n")
        sys.stderr.flush()
        
        return True, 'Тест успешно создан', test_data
    
    def _generate_batch(self, topic: str, difficulty: str, batch_count: int,
                       instructions: Optional[str], education_level: Optional[str],
                       question_types: Optional[List[str]]) -> Tuple[bool, str, List[Dict]]:
        """Генерация одного батча вопросов"""
        
        prompt = self._create_prompt(topic, difficulty, batch_count, instructions, education_level, question_types)
        
        estimated_tokens = 800 + (batch_count * 400)
        max_tokens = min(estimated_tokens + 1000, 16000)
        
        logger.info(f"   Estimated tokens: {estimated_tokens}, max_tokens: {max_tokens}")
        
        # Запрос к API
        try:
            response = requests.post(
                self.api_url,
                headers={
                    'Authorization': f'Bearer {self.api_key}',
                    'Content-Type': 'application/json'
                },
                json={
                    'model': 'deepseek-chat',
                    'messages': [
                        {
                            'role': 'system',
                            'content': 'You are a test question generator. Return ONLY valid JSON. Each question must be UNIQUE.'
                        },
                        {
                            'role': 'user',
                            'content': prompt
                        }
                    ],
                    'temperature': 0.8,
                    'max_tokens': max_tokens
                },
                timeout=120
            )
            
            logger.info(f"   API response status: {response.status_code}")
            
        except requests.exceptions.RequestException as e:
            logger.error(f"   ❌ Network error: {str(e)}")
            return False, f'Network error: {str(e)}', []
        
        if not response.ok:
            logger.error(f"   ❌ API error: {response.status_code}")
            return False, f'API error: {response.status_code}', []
        
        # Парсинг ответа
        ai_response = response.json()
        
        # Логирование токенов
        if 'usage' in ai_response:
            usage = ai_response['usage']
            logger.info(f"   📊 Tokens - input: {usage.get('prompt_tokens', 0)}, "
                       f"output: {usage.get('completion_tokens', 0)}, "
                       f"total: {usage.get('total_tokens', 0)}")
        
        if 'choices' not in ai_response or not ai_response['choices']:
            logger.error("   ❌ No choices in response")
            return False, 'No choices in API response', []
        
        choice = ai_response['choices'][0]
        finish_reason = choice.get('finish_reason', 'unknown')
        logger.info(f"   🏁 Finish reason: {finish_reason}")
        
        if finish_reason == 'length':
            logger.warning("   ⚠️ Response was TRUNCATED!")
        
        response_text = choice['message']['content']
        logger.info(f"   Response length: {len(response_text)} chars")
        
        # Парсинг JSON
        response_text = self._clean_response(response_text)
        
        try:
            response_json = json.loads(response_text)
            logger.info("   ✅ JSON parsed successfully")
        except json.JSONDecodeError as e:
            logger.error(f"   ❌ JSON parse error: {e}")
            return False, f'JSON parse error: {str(e)}', []
        
        if 'questions' not in response_json:
            logger.error("   ❌ No 'questions' field")
            return False, 'No questions field in response', []
        
        batch_questions = response_json['questions']
        logger.info(f"   📥 Got {len(batch_questions)} questions")
        
        # Исправление структуры
        fixed_questions = self._fix_question_structure(batch_questions)
        logger.info(f"   🔧 Fixed structure for {len(fixed_questions)} questions")
        
        return True, 'Batch generated successfully', fixed_questions
    
    def _create_prompt(self, topic: str, difficulty: str, question_count: int,
                      instructions: Optional[str], education_level: Optional[str],
                      question_types: Optional[List[str]]) -> str:
        """Создание промпта для AI"""
        
        prompt = f"""Generate {question_count} test questions about: {topic} (difficulty: {difficulty})

{f'Requirements: {instructions}' if instructions else ''}

Return ONLY valid JSON:

{{
  "questions": [
    {{
      "question": "Full question text here",
      "options": ["Answer A", "Answer B", "Answer C", "Answer D"],
      "correct_answer": "A",
      "points": 1
    }}
  ]
}}

CRITICAL: "question" must be FULL text, NOT just a number!
Return {question_count} questions."""
        
        return prompt
    
    def _clean_response(self, response_text: str) -> str:
        """Очистка ответа от markdown"""
        response_text = response_text.strip()
        
        if '```json' in response_text:
            start_idx = response_text.find('```json') + 7
            end_idx = response_text.find('```', start_idx)
            response_text = response_text[start_idx:end_idx if end_idx != -1 else len(response_text)]
        elif '```' in response_text:
            parts = response_text.split('```')
            for part in parts:
                if '{' in part and '"questions"' in part:
                    response_text = part
                    break
        
        return response_text.strip()
    
    def _fix_question_structure(self, questions: List[Dict]) -> List[Dict]:
        """Исправление структуры вопросов"""
        fixed = []
        
        for i, q in enumerate(questions):
            try:
                question_text = str(q.get('question', '')).strip()
                options = q.get('options', [])
                
                # Если вопрос - просто число, берем из первого варианта
                if question_text.isdigit() or len(question_text) <= 3:
                    if options and len(options) > 0:
                        first_option = str(options[0]).strip()
                        
                        if len(first_option) > 20 and (
                            first_option.endswith('?') or
                            any(word in first_option.lower() for word in ['что', 'как', 'где', 'почему', 'what', 'how', 'where', 'why'])
                        ):
                            q['question'] = first_option
                            new_options = options[1:]
                            
                            while len(new_options) < 4:
                                new_options.append(f"Вариант {len(new_options) + 1}")
                            
                            q['options'] = new_options[:4]
                
                fixed.append(q)
            except Exception as e:
                logger.error(f"❌ Error fixing question {i+1}: {e}")
                fixed.append(q)
        
        return fixed
    
    def _validate_and_fix_questions(self, questions: List[Dict], expected_count: int) -> List[Dict]:
        """Валидация и исправление вопросов"""
        validated = []
        seen_questions = set()
        
        for i, q in enumerate(questions):
            try:
                question_text = str(q.get('question', '')).strip()
                options = q.get('options', [])
                correct_answer = str(q.get('correct_answer', '')).strip().upper()
                points = q.get('points', 1)
                
                # Проверка валидности вопроса
                if question_text.isdigit() or len(question_text) < 10:
                    logger.warning(f"⚠️ Question {i+1} has invalid text: '{question_text}'")
                    continue
                
                # Проверка на дубликаты
                question_normalized = question_text.lower().strip()
                if question_normalized in seen_questions:
                    logger.warning(f"⚠️ Question {i+1} is a DUPLICATE")
                    continue
                seen_questions.add(question_normalized)
                
                # Проверка вариантов ответа
                if not isinstance(options, list) or len(options) < 4:
                    logger.warning(f"⚠️ Question {i+1} has insufficient options")
                    while len(options) < 4:
                        options.append(f"Вариант {len(options) + 1}")
                
                options = options[:4]
                
                # Проверка правильного ответа
                if correct_answer not in ['A', 'B', 'C', 'D']:
                    for idx, opt in enumerate(options):
                        if str(opt).strip().lower() == correct_answer.lower():
                            correct_answer = chr(65 + idx)
                            break
                    else:
                        logger.warning(f"⚠️ Question {i+1} has invalid correct_answer, setting to A")
                        correct_answer = 'A'
                
                # Проверка баллов
                if isinstance(points, str):
                    try:
                        points = int(points)
                    except:
                        points = 1
                
                if not isinstance(points, int) or points < 1:
                    points = 1
                
                # Добавляем валидированный вопрос
                validated.append({
                    'question': question_text,
                    'options': options,
                    'correct_answer': correct_answer,
                    'points': points
                })
                
            except Exception as e:
                logger.error(f"❌ Error validating question {i+1}: {e}")
                continue
        
        logger.info(f"✅ Validation complete: {len(validated)}/{expected_count} questions passed")
        
        return validated
    
    def _generate_test_title(self, topic: str, difficulty: str) -> str:
        """Генерация заголовка теста"""
        difficulty_names = {
            'easy': 'Базовый уровень',
            'medium': 'Средний уровень',
            'hard': 'Продвинутый уровень'
        }
        
        title = f"{difficulty_names.get(difficulty, 'Тест')} по теме «{topic}»"
        return title

