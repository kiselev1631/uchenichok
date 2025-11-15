"""
Сервис для отправки email
"""
from flask_mail import Mail, Message
from typing import Optional


class EmailService:
    """Сервис для работы с email"""
    
    def __init__(self, mail: Mail):
        self.mail = mail
    
    def send_verification_email(self, email: str, code: str) -> tuple[bool, Optional[str]]:
        """
        Отправить email с кодом верификации
        
        Returns:
            (success, error_message)
        """
        try:
            msg = Message(
                subject='Код подтверждения регистрации в УчениЧОК',
                recipients=[email],
                body=f"""
Здравствуйте!

Ваш код подтверждения для регистрации в УчениЧОК: {code}

Код действителен в течение 10 минут.

Если вы не регистрировались в УчениЧОК, просто игнорируйте это письмо.

С уважением,
Команда УчениЧОК
                """
            )
            self.mail.send(msg)
            return True, None
        except Exception as e:
            print(f"Error sending email: {e}")
            return False, str(e)
    
    def send_test_created_notification(self, email: str, test_title: str, test_id: str, password: str) -> tuple[bool, Optional[str]]:
        """
        Отправить уведомление о создании теста
        
        Returns:
            (success, error_message)
        """
        try:
            msg = Message(
                subject=f'Создан новый тест: {test_title}',
                recipients=[email],
                body=f"""
Здравствуйте!

Ваш тест "{test_title}" успешно создан.

ID теста: {test_id}
Пароль: {password}

Вы можете поделиться этими данными со студентами для прохождения теста.

С уважением,
Команда УчениЧОК
                """
            )
            self.mail.send(msg)
            return True, None
        except Exception as e:
            print(f"Error sending email: {e}")
            return False, str(e)

