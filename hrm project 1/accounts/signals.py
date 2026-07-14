from django.contrib.auth.models import Group
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import User


@receiver(post_save, sender=User)
def sync_user_group_with_role(sender, instance, created, **kwargs):
    """
    Whenever a User is saved, make sure their Group membership matches
    their `role` field (e.g. role=HR -> member of the 'HR' group).
    This keeps Django's Groups & Permissions system (Module 7) in sync
    with the role-based fields used by our custom decorators (Module 6).
    """
    group, _ = Group.objects.get_or_create(name=instance.role.title() if instance.role != 'HR' else 'HR')
    # Remove from any other role groups, then add to the correct one
    role_group_names = ['Admin', 'HR', 'Manager', 'Employee']
    current_groups = instance.groups.filter(name__in=role_group_names)
    for g in current_groups:
        if g.name != group.name:
            instance.groups.remove(g)
    instance.groups.add(group)
