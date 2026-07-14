import django.core.validators
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name='Employee',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('employee_id', models.CharField(
                    help_text='Format: EMP followed by numbers, e.g. EMP001',
                    max_length=20, unique=True,
                    validators=[django.core.validators.RegexValidator(
                        message='Employee ID must start with "EMP" followed by numbers (e.g. EMP001).',
                        regex='^EMP\\d+$')],
                )),
                ('first_name', models.CharField(max_length=50)),
                ('last_name', models.CharField(max_length=50)),
                ('email', models.EmailField(max_length=254, unique=True)),
                ('phone', models.CharField(
                    max_length=10,
                    validators=[django.core.validators.RegexValidator(
                        message='Phone number must be exactly 10 digits.',
                        regex='^\\d{10}$')],
                )),
                ('department', models.CharField(choices=[
                    ('engineering', 'Engineering'), ('sales', 'Sales'),
                    ('marketing', 'Marketing'), ('hr', 'Human Resources'),
                    ('finance', 'Finance'), ('operations', 'Operations'),
                    ('support', 'Customer Support')], max_length=30)),
                ('designation', models.CharField(max_length=100)),
                ('salary', models.DecimalField(decimal_places=2, max_digits=10,
                    validators=[django.core.validators.MinValueValidator(10000),
                                django.core.validators.MaxValueValidator(500000)])),
                ('joining_date', models.DateField()),
                ('profile_image', models.ImageField(blank=True, null=True, upload_to='employees/')),
                ('status', models.CharField(choices=[
                    ('active', 'Active'), ('inactive', 'Inactive'),
                    ('on_leave', 'On Leave')], default='active', max_length=10)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={
                'ordering': ['employee_id'],
            },
        ),
    ]
