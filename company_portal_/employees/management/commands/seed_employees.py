import random
from datetime import date, timedelta

from django.core.management.base import BaseCommand

from employees.models import Employee

FIRST_NAMES = ['Aarav', 'Priya', 'Rohan', 'Sneha', 'Karan', 'Isha', 'Vikram', 'Neha', 'Arjun', 'Divya']
LAST_NAMES = ['Sharma', 'Verma', 'Iyer', 'Gupta', 'Reddy', 'Nair', 'Kapoor', 'Menon', 'Singh', 'Rao']
DEPARTMENTS = [d[0] for d in Employee.DEPARTMENT_CHOICES]
DESIGNATIONS = ['Software Engineer', 'Senior Engineer', 'Team Lead', 'HR Executive',
                 'Sales Executive', 'Marketing Analyst', 'Accountant', 'Support Specialist']
STATUSES = [s[0] for s in Employee.STATUS_CHOICES]


class Command(BaseCommand):
    help = 'Seed the database with sample Employee records for local testing/demo purposes.'

    def add_arguments(self, parser):
        parser.add_argument('--count', type=int, default=25, help='Number of employees to create')

    def handle(self, *args, **options):
        count = options['count']
        created = 0

        for i in range(1, count + 1):
            employee_id = f'EMP{i:03d}'
            if Employee.objects.filter(employee_id=employee_id).exists():
                continue

            first_name = random.choice(FIRST_NAMES)
            last_name = random.choice(LAST_NAMES)
            email = f'{first_name.lower()}.{last_name.lower()}{i}@company.com'

            Employee.objects.create(
                employee_id=employee_id,
                first_name=first_name,
                last_name=last_name,
                email=email,
                phone=f'9{random.randint(100000000, 999999999)}',
                department=random.choice(DEPARTMENTS),
                designation=random.choice(DESIGNATIONS),
                salary=random.randint(15000, 120000),
                joining_date=date.today() - timedelta(days=random.randint(30, 2000)),
                status=random.choice(STATUSES),
            )
            created += 1

        self.stdout.write(self.style.SUCCESS(f'Created {created} sample employees.'))
