from datetime import date

from django import forms
from django.forms import ModelForm

from .models import Employee


class EmployeeForm(ModelForm):
    """
    ModelForm for creating and updating Employee records.
    Includes both built-in and custom validation as required
    by Module 3 (Form Validation).
    """

    class Meta:
        model = Employee
        fields = [
            'employee_id',
            'first_name',
            'last_name',
            'email',
            'phone',
            'department',
            'designation',
            'salary',
            'joining_date',
            'profile_image',
            'status',
        ]
        widgets = {
            'joining_date': forms.DateInput(attrs={'type': 'date'}),
            'profile_image': forms.ClearableFileInput(attrs={'accept': 'image/*'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if field_name != 'profile_image':
                existing = field.widget.attrs.get('class', '')
                field.widget.attrs['class'] = (existing + ' form-control').strip()

    # ---- Custom validation: Employee ID -------------------------------
    def clean_employee_id(self):
        employee_id = self.cleaned_data['employee_id'].strip().upper()

        if not employee_id.startswith('EMP') or not employee_id[3:].isdigit():
            raise forms.ValidationError(
                'Employee ID must be in the format EMP followed by numbers, e.g. EMP001.'
            )

        qs = Employee.objects.filter(employee_id=employee_id)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError('This Employee ID already exists.')

        return employee_id

    # ---- Custom validation: Email uniqueness ---------------------------
    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()

        qs = Employee.objects.filter(email=email)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError('An employee with this email already exists.')

        return email

    # ---- Custom validation: Phone --------------------------------------
    def clean_phone(self):
        phone = self.cleaned_data['phone'].strip()
        if not phone.isdigit() or len(phone) != 10:
            raise forms.ValidationError('Phone number must contain exactly 10 digits.')
        return phone

    # ---- Custom validation: Salary --------------------------------------
    def clean_salary(self):
        salary = self.cleaned_data['salary']
        if salary <= 0:
            raise forms.ValidationError('Salary must be greater than 0.')
        if salary < 10000:
            raise forms.ValidationError('Salary must be at least 10,000.')
        if salary > 500000:
            raise forms.ValidationError('Salary cannot exceed 500,000.')
        return salary

    # ---- Custom validation: Joining Date --------------------------------
    def clean_joining_date(self):
        joining_date = self.cleaned_data['joining_date']
        if joining_date > date.today():
            raise forms.ValidationError('Joining date cannot be in the future.')
        return joining_date


class EmployeeSearchForm(forms.Form):
    """Search & filter form used on the employee list page (Module 7)."""

    q = forms.CharField(
        required=False,
        label='Search',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Search by Employee ID, Name, or Email',
        }),
    )
    department = forms.ChoiceField(
        required=False,
        choices=[('', 'All Departments')] + Employee.DEPARTMENT_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    designation = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Designation',
        }),
    )
    status = forms.ChoiceField(
        required=False,
        choices=[('', 'All Statuses')] + Employee.STATUS_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
