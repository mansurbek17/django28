import re
from django.contrib.auth.base_user import BaseUserManager, AbstractBaseUser
from django.contrib.auth.models import PermissionsMixin
from django.core.exceptions import ValidationError
from django.db import models
from django.core.validators import RegexValidator
import random
from django.utils import timezone
from datetime import timedelta   # ✅ kerakli joy
from django.core.mail import send_mail
from django.conf import settings




class BaseModel(models.Model):
    created = models.DateField(auto_now_add=True)
    updated = models.DateField(auto_now=True)

    class Meta:
        abstract = True

class CustomUserManager(BaseUserManager):
    def create_user(self, phone, email=None, password=None, **extra_fields):
        if not phone:
            raise ValueError('User kiritish shart!')
        user = self.model(phone=phone, email=email, **extra_fields)   # ✅ to‘g‘rilandi
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, username, password, email=None, **extra_fields):
        extra_fields.setdefault('is_admin', True)
        extra_fields.setdefault('is_active', True)

        if extra_fields.get('is_admin') is not True:
            raise ValueError("Sizda is_admin==True bo‘lishi kerak")
        if extra_fields.get('is_active') is not True:
            raise ValueError('Sizda is_active==True bo‘lishi kerak')

        return self.create_user(username, email, password, **extra_fields)

class User(AbstractBaseUser, PermissionsMixin):
    phone_regex = RegexValidator(
        regex=r'^\+?1?\d{9,15}$', 
        message="Telefon raqami quyidagi formatda bo‘lishi kerak: '+998XXXXXXXXX' !"
    )
    phone = models.CharField(validators=[phone_regex], max_length=13, unique=True)
    email = models.CharField(max_length=50, null=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=True)
    is_admin = models.BooleanField(default=False)
    is_teacher = models.BooleanField(default=False)
    is_student = models.BooleanField(default=False)

    objects = CustomUserManager()

    USERNAME_FIELD = 'phone'
    REQUIRED_FIELDS = ['email']

    def __str__(self):
        return self.phone

    @property
    def is_superuser(self):
        return self.is_admin

    def clean(self):
        super().clean()
        if self.phone and not re.match(r'^\+?\d{9,15}$', self.phone):
            raise ValidationError({'phone': 'Telefon raqami noto‘g‘ri formatda. Masalan: +998901234567'})


class TimePassword(models.Model):
    email = models.EmailField()
    time_password = models.CharField(max_length=5)
    is_bool = models.BooleanField(default=False)
    code_created_at = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f"{self.email} - {self.is_bool}"

    def set_reset_code(self):
        code = str(random.randint(10000, 99999))
        self.time_password = code
        self.code_created_at = timezone.now()
        self.save()
        return code

    def is_code_valid(self, code):
        if self.time_password != code:
            return False
        if not self.code_created_at:
            return False
        elapsed = timezone.now() - self.code_created_at
        return elapsed.total_seconds() <= 300


class EmailOTP(models.Model):
    email = models.EmailField(max_length=50, unique=True)
    otp = models.CharField(max_length=6, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_verified = models.BooleanField(default=False)

    def generate_otp(self):
        code = str(random.randint(100000, 999999))
        self.otp = code
        self.created_at = timezone.now()
        self.save()
        return code

    def is_valid(self):
        """OTP 5 daqiqa amal qiladi"""
        return timezone.now() < self.created_at + timedelta(minutes=5)   # ✅ to‘g‘rilandi

    def __str__(self):
        return f"{self.email} - {self.otp}"   # ✅ to‘g‘risi
    

def send_email_code(email, code):
    send_mail(
        subject="ERP tizimi - tasdiqlash kodi",
        message=f"Sizning tasdiqlash kodingiz: {code}",
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[email],
        fail_silently=False,
    )

