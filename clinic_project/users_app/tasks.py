import logging
import random
from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail
from users_app.models import SMSVerification
from users_app.services.validate_code import save_code_to_cache, CODE_TTL

logger = logging.getLogger(__name__)


@shared_task
def send_code_email(email: str, code: str) -> None:
    from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'munir4karimova@yandex.ru')
    try:
        send_mail(
            subject=f'Код подтверждения для {email}',
            message=f'Ваш код подтверждения: {code}. Код действует {CODE_TTL // 60} минут.',
            from_email=from_email,
            recipient_list=[email],
            fail_silently=False,
        )
        logger.info("Код отправлен на %s", email)
    except Exception:
        logger.exception("Ошибка отправки кода на %s", email)


def issue_verification_code(email: str) -> str:
    """Создаёт код, записывает в кэш и БД, а письмо отправляет в фоне."""
    normalized_email = email.lower().strip()
    code = f"{random.randint(1000, 9999)}"

    SMSVerification.objects.filter(email=normalized_email, is_used=False).update(is_used=True)
    SMSVerification.objects.create(email=normalized_email, code=code, is_used=False)
    save_code_to_cache(normalized_email, code, timeout=CODE_TTL)

    try:
        send_code_email.delay(normalized_email, code)
    except Exception:
        # Если брокер Celery не запущен локально, отправляем синхронно как fallback
        logger.warning("Celery недоступен, отправляю код синхронно для %s", normalized_email)
        send_code_email(normalized_email, code)

    return code