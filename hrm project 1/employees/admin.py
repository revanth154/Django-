from django.contrib import admin

from .models import Employee


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ['user', 'department', 'designation', 'date_of_joining']
    list_filter = ['department', 'designation']
    search_fields = ['user__email', 'user__employee_id', 'user__first_name', 'user__last_name']
