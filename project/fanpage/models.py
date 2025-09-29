from django.db import models
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
import logging

logger = logging.getLogger('fanpage.emails')

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class Advertisement(models.Model):
    CATEGORIES = [
        ('Tanks', 'Танки'),
        ('Healers', 'Хилы'),
        ('DD', 'ДД'),
        ('Traders', 'Торговцы'),
        ('Guildmasters', 'Гильдмастеры'),
        ('Questgivers', 'Квестгиверы'),
        ('Blacksmiths', 'Кузнецы'),
        ('Tanners', 'Кожевники'),
        ('Potionmakers', 'Зельевары'),
        ('Spellmasters', 'Мастера заклинаний'),
    ]

    author = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    content = models.TextField()
    category = models.CharField(max_length=20, choices=CATEGORIES)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


class Response(models.Model):
    advertisement = models.ForeignKey(Advertisement, on_delete=models.CASCADE)
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    accepted = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)

        if is_new:
            self.send_notification_email()

    def send_notification_email(self):
        """Отправка уведомления автору объявления о новом отклике"""
        try:
            subject = f'Новый отклик на ваше объявление: {self.advertisement.title}'
            message = render_to_string('emails/new_response.html', {
                'advertisement': self.advertisement,
                'response': self,
                'site_url': settings.SITE_URL
            })

            send_mail(
                subject=subject,
                message='',
                html_message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[self.advertisement.author.email],
                fail_silently=False,
            )
            logger.info(f"Уведомление о новом отклике отправлено автору {self.advertisement.author.email}")
        except Exception as e:
            logger.error(f"Ошибка отправки уведомления о отклике: {e}")

    def send_acceptance_email(self):
        """Отправка уведомления автору отклика о принятии"""
        try:
            subject = f'Ваш отклик приняли! - {self.advertisement.title}'
            message = render_to_string('emails/response_accepted.html', {
                'advertisement': self.advertisement,
                'response': self,
                'site_url': settings.SITE_URL
            })

            send_mail(
                subject=subject,
                message='',
                html_message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[self.author.email],
                fail_silently=False,
            )
            logger.info(f"Уведомление о принятии отклика отправлено {self.author.email}")
        except Exception as e:
            logger.error(f"Ошибка отправки уведомления о принятии отклика: {e}")

    def __str__(self):
        return f'Отклик от {self.author.username} на {self.advertisement.title}'