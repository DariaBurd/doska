from celery import shared_task
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from django.contrib.auth.models import User
import logging

logger = logging.getLogger('fanpage.emails')


@shared_task
def send_newsletter(subject, message_template, context=None):
    if context is None:
        context = {}

    users = User.objects.filter(is_active=True)
    sent_count = 0

    logger.info(f"Начинаем рассылку '{subject}' для {users.count()} пользователей")

    for user in users:
        if user.email:
            try:
                context['user'] = user
                html_message = render_to_string(message_template, context)

                send_mail(
                    subject=subject,
                    message='',
                    html_message=html_message,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[user.email],
                    fail_silently=False,
                )
                sent_count += 1
                logger.debug(f"Рассылка отправлена пользователю {user.email}")

            except Exception as e:
                logger.error(f"Ошибка отправки рассылки пользователю {user.email}: {e}")

    logger.info(f"Рассылка завершена. Отправлено {sent_count} писем из {users.count()}")
    return f"Рассылка отправлена {sent_count} пользователям"