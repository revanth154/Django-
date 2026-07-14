from django.core.validators import RegexValidator, MinValueValidator, MaxValueValidator
from django.db import models
from django.urls import reverse


phone_validator = RegexValidator(
    regex=r'^\d{10}$',
    message='Phone number must be exactly 10 digits.'
)

employee_id_validator = RegexValidator(
    regex=r'^EMP\d+$',
    message='Employee ID must start with "EMP" followed by numbers (e.g. EMP001).'
)


class Employee(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('on_leave', 'On Leave'),
    ]

    DEPARTMENT_CHOICES = [
        ('engineering', 'Engineering'),
        ('sales', 'Sales'),
        ('marketing', 'Marketing'),
        ('hr', 'Human Resources'),
        ('finance', 'Finance'),
        ('operations', 'Operations'),
        ('support', 'Customer Support'),
    ]

    employee_id = models.CharField(
        max_length=20,
        unique=True,
        validators=[employee_id_validator],
        help_text='Format: EMP followed by numbers, e.g. EMP001',
    )
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=10, validators=[phone_validator])
    department = models.CharField(max_length=30, choices=DEPARTMENT_CHOICES)
    designation = models.CharField(max_length=100)
    salary = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(10000), MaxValueValidator(500000)],
    )
    joining_date = models.DateField()
    profile_image = models.ImageField(
        upload_to='employees/',
        blank=True,
        null=True,
    )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['employee_id']

    def __str__(self):
        return f'{self.employee_id} - {self.full_name}'

    @property
    def full_name(self):
        return f'{self.first_name} {self.last_name}'

    def get_absolute_url(self):
        return reverse('employees:employee_detail', kwargs={'pk': self.pk})
