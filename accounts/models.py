from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone


class CustomUserManager(BaseUserManager):
    """Менеджер для создания пользователей и суперпользователей."""

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Email обязателен для создания пользователя')
        
        # Нормализуем email (приводим домен к нижнему регистру)
        email = self.normalize_email(email)
        
        # По умолчанию email не подтвержден
        extra_fields.setdefault('is_email_verified', False)
        
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_email_verified', True)  # Суперюзеру подтверждение не нужно

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Суперпользователь должен иметь is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Суперпользователь должен иметь is_superuser=True.')

        return self.create_user(email, password, **extra_fields)


class CustomUser(AbstractBaseUser, PermissionsMixin):
    """Кастомная модель пользователя с email в качестве логина."""
    
    email = models.EmailField('Email', unique=True)
    phone = models.CharField('Номер телефона', max_length=20, blank=True)
    address = models.TextField('Адрес доставки', blank=True)
    
    # Флаг подтверждения email
    is_email_verified = models.BooleanField('Email подтвержден', default=False)
    
    # Стандартные флаги Django
    is_active = models.BooleanField('Активен', default=True)
    is_staff = models.BooleanField('Статус персонала', default=False)
    date_joined = models.DateTimeField('Дата регистрации', default=timezone.now)

    objects = CustomUserManager()

    # Указываем, что логином будет email
    USERNAME_FIELD = 'email'
    # Поля, которые будут запрашиваться при createsuperuser (помимо email и пароля)
    REQUIRED_FIELDS = []

    def __str__(self):
        return self.email