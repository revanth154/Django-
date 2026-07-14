from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash, get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode

from .decorators import admin_required, hr_required, manager_required, employee_required
from .forms import (
    RegistrationForm, LoginForm, ChangePasswordForm,
    ForgotPasswordForm, SetNewPasswordForm, ProfileUpdateForm,
)
from .models import Role

User = get_user_model()


# ---------------------------------------------------------------------------
# Module 4 & 5 — Registration / Login / Logout
# ---------------------------------------------------------------------------
def register_view(request):
    if request.user.is_authenticated:
        return redirect('accounts:redirect_dashboard')

    if request.method == 'POST':
        form = RegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Account created successfully! You can now log in.")
            return redirect('accounts:login')
    else:
        form = RegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('accounts:redirect_dashboard')

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            user = authenticate(request, username=email, password=password)
            if user is not None:
                if not user.is_active:
                    messages.error(request, "Your account is inactive. Please contact the administrator.")
                else:
                    login(request, user)
                    messages.success(request, f"Welcome back, {user.get_full_name()}!")
                    return redirect('accounts:redirect_dashboard')
            else:
                messages.error(request, "Invalid email or password.")
    else:
        form = LoginForm()
    return render(request, 'accounts/login.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out successfully.")
    return redirect('accounts:login')


# ---------------------------------------------------------------------------
# Module 8 — Role based dashboard redirection
# ---------------------------------------------------------------------------
@login_required
def redirect_dashboard(request):
    role_url_map = {
        Role.ADMIN: 'accounts:admin_dashboard',
        Role.HR: 'accounts:hr_dashboard',
        Role.MANAGER: 'accounts:manager_dashboard',
        Role.EMPLOYEE: 'accounts:employee_dashboard',
    }
    return redirect(role_url_map.get(request.user.role, 'accounts:employee_dashboard'))


@admin_required
def admin_dashboard(request):
    context = {
        'total_employees': User.objects.count(),
        'total_departments': User.objects.exclude(department='').values('department').distinct().count(),
        'role_counts': {r.label: User.objects.filter(role=r).count() for r in Role},
        'active_users': User.objects.filter(is_active=True).count(),
        'inactive_users': User.objects.filter(is_active=False).count(),
    }
    return render(request, 'accounts/dashboards/admin_dashboard.html', context)


@hr_required
def hr_dashboard(request):
    context = {
        'total_employees': User.objects.filter(role=Role.EMPLOYEE).count(),
        'recent_hires': User.objects.order_by('-date_joined')[:5],
        'total_managers': User.objects.filter(role=Role.MANAGER).count(),
    }
    return render(request, 'accounts/dashboards/hr_dashboard.html', context)


@manager_required
def manager_dashboard(request):
    context = {
        'team_size': User.objects.filter(role=Role.EMPLOYEE, department=request.user.department).count()
        if request.user.department else User.objects.filter(role=Role.EMPLOYEE).count(),
    }
    return render(request, 'accounts/dashboards/manager_dashboard.html', context)


@employee_required
def employee_dashboard(request):
    return render(request, 'accounts/dashboards/employee_dashboard.html', {'employee': request.user})


# ---------------------------------------------------------------------------
# Module 9 — Password Management
# ---------------------------------------------------------------------------
@login_required
def change_password_view(request):
    if request.method == 'POST':
        form = ChangePasswordForm(user=request.user, data=request.POST)
        if form.is_valid():
            request.user.set_password(form.cleaned_data['new_password'])
            request.user.save()
            update_session_auth_hash(request, request.user)  # keep user logged in
            messages.success(request, "Your password has been changed successfully.")
            return redirect('accounts:redirect_dashboard')
    else:
        form = ChangePasswordForm(user=request.user)
    return render(request, 'accounts/change_password.html', {'form': form})


def forgot_password_view(request):
    if request.method == 'POST':
        form = ForgotPasswordForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            user = User.objects.filter(email__iexact=email).first()
            if user:
                uid = urlsafe_base64_encode(force_bytes(user.pk))
                token = default_token_generator.make_token(user)
                reset_link = request.build_absolute_uri(
                    reverse('accounts:reset_password', kwargs={'uidb64': uid, 'token': token})
                )
                send_mail(
                    subject="HRMS - Password Reset Request",
                    message=f"Hi {user.get_full_name()},\n\n"
                            f"Click the link below to reset your password:\n{reset_link}\n\n"
                            f"If you did not request this, please ignore this email.",
                    from_email=None,
                    recipient_list=[user.email],
                )
            # Always show a generic success message (don't leak which emails exist)
            messages.success(
                request,
                "If an account with that email exists, a password reset link has been sent."
            )
            return redirect('accounts:login')
    else:
        form = ForgotPasswordForm()
    return render(request, 'accounts/forgot_password.html', {'form': form})


def reset_password_view(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        if request.method == 'POST':
            form = SetNewPasswordForm(request.POST)
            if form.is_valid():
                user.set_password(form.cleaned_data['new_password'])
                user.save()
                messages.success(request, "Password reset successful. Please log in with your new password.")
                return redirect('accounts:login')
        else:
            form = SetNewPasswordForm()
        return render(request, 'accounts/reset_password.html', {'form': form, 'valid_link': True})

    messages.error(request, "This password reset link is invalid or has expired.")
    return render(request, 'accounts/reset_password.html', {'valid_link': False})


# ---------------------------------------------------------------------------
# Module 10 — User Profile Management
# ---------------------------------------------------------------------------
@login_required
def profile_view(request):
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile has been updated.")
            return redirect('accounts:profile')
    else:
        form = ProfileUpdateForm(instance=request.user)
    return render(request, 'accounts/profile.html', {'form': form})
