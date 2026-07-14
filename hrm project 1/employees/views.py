from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404

from accounts.decorators import hr_required, admin_required
from .forms import EmployeeForm
from .models import Employee


@hr_required
def employee_list(request):
    """HR/Admin: 'Can View Employee' permission area (Module 7)."""
    employees = Employee.objects.select_related('user').all()
    return render(request, 'employees/employee_list.html', {'employees': employees})


@hr_required
def employee_create(request):
    """HR/Admin: 'Can Add Employee' permission area."""
    if not request.user.has_perm('employees.add_employee') and not request.user.is_superuser:
        messages.error(request, "You don't have permission to add employees.")
        return redirect('employees:employee_list')

    if request.method == 'POST':
        form = EmployeeForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Employee profile created.")
            return redirect('employees:employee_list')
    else:
        form = EmployeeForm()
    return render(request, 'employees/employee_form.html', {'form': form, 'title': 'Add Employee'})


@hr_required
def employee_update(request, pk):
    """HR/Admin: 'Can Change Employee' permission area."""
    employee = get_object_or_404(Employee, pk=pk)
    if not request.user.has_perm('employees.change_employee') and not request.user.is_superuser:
        messages.error(request, "You don't have permission to edit employees.")
        return redirect('employees:employee_list')

    if request.method == 'POST':
        form = EmployeeForm(request.POST, instance=employee)
        if form.is_valid():
            form.save()
            messages.success(request, "Employee profile updated.")
            return redirect('employees:employee_list')
    else:
        form = EmployeeForm(instance=employee)
    return render(request, 'employees/employee_form.html', {'form': form, 'title': 'Edit Employee'})


@admin_required
def employee_delete(request, pk):
    """Admin only: 'Can Delete Employee' permission area."""
    employee = get_object_or_404(Employee, pk=pk)
    if request.method == 'POST':
        employee.delete()
        messages.success(request, "Employee profile deleted.")
        return redirect('employees:employee_list')
    return render(request, 'employees/employee_confirm_delete.html', {'employee': employee})


@login_required
def my_profile(request):
    """Any authenticated user: view only their own employee profile."""
    employee = Employee.objects.filter(user=request.user).first()
    return render(request, 'employees/my_profile.html', {'employee': employee})
