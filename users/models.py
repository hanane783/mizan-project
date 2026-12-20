
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    email = models.EmailField(unique=True)
    language = models.CharField(
        max_length=2,
        choices=[('ar', 'العربية'), ('fr', 'Français')],
        default='fr',
    )
    currency = models.CharField(max_length=3, default='DZD')