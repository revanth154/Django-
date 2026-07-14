from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect

from .models import Role


def role_required(allowed_roles):
    """
    Decorator factory implementing Role-Based Access Control (RBAC).

    Usage:
        @role_required(['ADMIN'])
        def delete_employee(request):
            ...
    """
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def _wrapped_view(request, *args, **kwargs):
            if request.user.role not in allowed_roles:
                messages.error(request, "You do not have permission to access that page.")
                return redirect('accounts:redirect_dashboard')
            return view_func(request, *args, **kwargs)
        return _wrapped_view
    return decorator


# Convenience decorators used across the project ----------------------------
admin_required = role_required([Role.ADMIN])
hr_required = role_required([Role.ADMIN, Role.HR])
manager_required = role_required([Role.ADMIN, Role.MANAGER])
employee_required = role_required([Role.ADMIN, Role.HR, Role.MANAGER, Role.EMPLOYEE])
