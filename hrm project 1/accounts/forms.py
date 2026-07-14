import re

from django import forms
from django.contrib.auth import get_user_model, password_validation
from django.core.exceptions import ValidationError

User = get_user_model()

PASSWORD_HELP = (
    "Minimum 8 characters, including at least 1 uppercase letter, "
    "1 lowercase letter, 1 number and 1 special character."
)


def validate_strong_password(password):
    """Module 4 password rules: 8+ chars, upper, lower, digit, special char."""
    if len(password) < 8:
        raise ValidationError("Password must be at least 8 characters long.")
    if not re.search(r'[A-Z]', password):
        raise ValidationError("Password must contain at least 1 uppercase letter.")
    if not re.search(r'[a-z]', password):
        raise ValidationError("Password must contain at least 1 lowercase letter.")
    if not re.search(r'\d', password):
        raise ValidationError("Password must contain at least 1 number.")
    if not re.search(r'[^A-Za-z0-9]', password):
        raise ValidationError("Password must contain at least 1 special character.")


class RegistrationForm(forms.ModelForm):
    first_name = forms.CharField(max_length=100, required=True)
    last_name = forms.CharField(max_length=100, required=True)
    email = forms.EmailField(required=True)
    phone = forms.CharField(max_length=15, required=False)
    employee_id = forms.CharField(max_length=20, required=True, help_text="e.g. EMP001")
    password = forms.CharField(widget=forms.PasswordInput, help_text=PASSWORD_HELP)
    confirm_password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = [
            'first_name', 'last_name', 'email', 'phone',
            'employee_id', 'role', 'password', 'confirm_password',
        ]
        widgets = {
            'role': forms.Select(),
        }

    def clean_email(self):
        email = self.cleaned_data['email'].lower().strip()
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError("A user with this email already exists.")
        return email

    def clean_employee_id(self):
        emp_id = self.cleaned_data['employee_id'].upper().strip()
        if not re.match(r'^EMP\d{3,}$', emp_id):
            raise ValidationError("Employee ID must look like EMP001, EMP002, etc.")
        if User.objects.filter(employee_id__iexact=emp_id).exists():
            raise ValidationError("This Employee ID is already taken.")
        return emp_id

    def clean_password(self):
        password = self.cleaned_data.get('password')
        if password:
            validate_strong_password(password)
        return password

    def clean(self):
        cleaned = super().clean()
        password = cleaned.get('password')
        confirm_password = cleaned.get('confirm_password')
        if password and confirm_password and password != confirm_password:
            raise ValidationError("Password and Confirm Password do not match.")
        return cleaned

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data['email'].split('@')[0]
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user


class LoginForm(forms.Form):
    email = forms.EmailField(widget=forms.EmailInput(attrs={'autofocus': True}))
    password = forms.CharField(widget=forms.PasswordInput)


class ChangePasswordForm(forms.Form):
    old_password = forms.CharField(widget=forms.PasswordInput, label="Current Password")
    new_password = forms.CharField(widget=forms.PasswordInput, help_text=PASSWORD_HELP)
    confirm_new_password = forms.CharField(widget=forms.PasswordInput, label="Confirm New Password")

    def __init__(self, user=None, *args, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean_old_password(self):
        old_password = self.cleaned_data['old_password']
        if self.user and not self.user.check_password(old_password):
            raise ValidationError("Your current password is incorrect.")
        return old_password

    def clean_new_password(self):
        password = self.cleaned_data.get('new_password')
        if password:
            validate_strong_password(password)
        return password

    def clean(self):
        cleaned = super().clean()
        new_password = cleaned.get('new_password')
        confirm_new_password = cleaned.get('confirm_new_password')
        if new_password and confirm_new_password and new_password != confirm_new_password:
            raise ValidationError("New passwords do not match.")
        return cleaned


class ForgotPasswordForm(forms.Form):
    email = forms.EmailField()

    def clean_email(self):
        email = self.cleaned_data['email'].lower().strip()
        if not User.objects.filter(email__iexact=email).exists():
            # Do not reveal whether the email exists - just proceed silently.
            pass
        return email


class SetNewPasswordForm(forms.Form):
    new_password = forms.CharField(widget=forms.PasswordInput, help_text=PASSWORD_HELP)
    confirm_new_password = forms.CharField(widget=forms.PasswordInput)

    def clean_new_password(self):
        password = self.cleaned_data.get('new_password')
        if password:
            validate_strong_password(password)
        return password

    def clean(self):
        cleaned = super().clean()
        new_password = cleaned.get('new_password')
        confirm_new_password = cleaned.get('confirm_new_password')
        if new_password and confirm_new_password and new_password != confirm_new_password:
            raise ValidationError("New passwords do not match.")
        return cleaned


class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'phone', 'profile_image']
