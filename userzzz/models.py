from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class CustomUser(AbstractUser):
    email = models.EmailField(unique=True)
    first_name = models.CharField(max_length=200, verbose_name="Имя")
    middle_name = models.CharField(max_length=200, verbose_name="Отчество")
    last_name = models.CharField(max_length=200, verbose_name="Фамилия")
    is_active = models.BooleanField(default=True)
    can_view_profiles = models.BooleanField(
        default=True,
        verbose_name="Can view other profiles"
    )

    def __str__(self):
        return self.username


class Article(models.Model):
    title = models.CharField(max_length=200, verbose_name="Заголовок")
    content = models.TextField(verbose_name="Текст статьи")
    author = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='articles'
    )
    created_at = models.DateTimeField(default=timezone.now, verbose_name="Дата создания")
    is_published = models.BooleanField(default=False, verbose_name="Опубликовано")

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Статья"
        verbose_name_plural = "Статьи"

    def __str__(self):
        return self.title
