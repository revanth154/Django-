from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand

from employees.models import Employee


class Command(BaseCommand):
    """
    Module 7: Django Groups & Permissions

    Creates the four role groups (Admin, HR, Manager, Employee) and assigns
    the appropriate model-level permissions on the Employee model to each.

    Run with:  python manage.py setup_groups
    """
    help = "Create default groups (Admin, HR, Manager, Employee) and assign Employee permissions."

    def handle(self, *args, **options):
        app_label = Employee._meta.app_label
        model_name = Employee._meta.model_name

        perms = {
            'add': Permission.objects.get(codename=f'add_{model_name}', content_type__app_label=app_label),
            'change': Permission.objects.get(codename=f'change_{model_name}', content_type__app_label=app_label),
            'delete': Permission.objects.get(codename=f'delete_{model_name}', content_type__app_label=app_label),
            'view': Permission.objects.get(codename=f'view_{model_name}', content_type__app_label=app_label),
        }

        group_permission_map = {
            'Admin': ['add', 'change', 'delete', 'view'],
            'HR': ['add', 'change', 'view'],       # HR can manage employees, but not delete
            'Manager': ['view'],                    # Manager can only view
            'Employee': [],                         # Employee has no Employee-model permissions
        }

        for group_name, perm_keys in group_permission_map.items():
            group, created = Group.objects.get_or_create(name=group_name)
            group.permissions.clear()
            group.permissions.add(*[perms[k] for k in perm_keys])
            status = "created" if created else "updated"
            self.stdout.write(self.style.SUCCESS(
                f"Group '{group_name}' {status} with permissions: {perm_keys or 'none'}"
            ))

        self.stdout.write(self.style.SUCCESS("Groups & permissions setup complete."))
