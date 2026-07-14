from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.core.validators import RegexValidator
from django.db import models
from django.utils import timezone

from .managers import CustomUserManager


class Role(models.TextChoices):
    ADMIN = 'ADMIN', 'Admin'
    HR = 'HR', 'HR'
    MANAGER = 'MANAGER', 'Manager'
    EMPLOYEE = 'EMPLOYEE', 'Employee'


employee_id_validator = RegexValidator(
    regex=r'^EMP\d{3,}$',
    message="Employee ID must look like 'EMP001', 'EMP002', etc."
)

phone_validator = RegexValidator(
    regex=r'^\+?\d{7,15}$',
    message="Enter a valid phone number (7-15 digits, optional leading +)."
)


class User(AbstractBaseUser, PermissionsMixin):
    """
    Custom User model for the HRMS.
    Login is done via EMAIL rather than username.
    """
    username = models.CharField(max_length=150, unique=True)
    email = models.EmailField(unique=True, verbose_name='email address')
    employee_id = models.CharField(
        max_length=20, unique=True, validators=[employee_id_validator]
    )
    phone = models.CharField(
        max_length=15, blank=True, null=True, validators=[phone_validator]
    )
    role = models.CharField(max_length=10, choices=Role.choices, default=Role.EMPLOYEE)
    profile_image = models.ImageField(
        upload_to='profile_images/', blank=True, null=True
    )

    first_name = models.CharField(max_length=100, blank=True)
    last_name = models.CharField(max_length=100, blank=True)
    department = models.CharField(max_length=100, blank=True)

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(default=timezone.now)

    objects = CustomUserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'employee_id']

    class Meta:
        ordering = ['-date_joined']

    def __str__(self):
        return f"{self.get_full_name()} ({self.employee_id})"

    def get_full_name(self):
        full = f"{self.first_name} {self.last_name}".strip()
        return full or self.username

    def get_short_name(self):
        return self.first_name or self.username

    @property
    def is_admin(self):
        return self.role == Role.ADMIN

    @property
    def is_hr(self):
        return self.role == Role.HR

    @property
    def is_manager(self):
        return self.role == Role.MANAGER

    @property
    def is_employee(self):
        return self.role == Role.EMPLOYEE
