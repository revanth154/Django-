from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import EmployeeForm, EmployeeSearchForm
from .models import Employee


class EmployeeListView(ListView):
    """
    Employee List page.
    Module 4 (List), Module 7 (Search & Filter), Module 8 (Pagination).
    """
    model = Employee
    template_name = 'employees/list.html'
    context_object_name = 'employees'
    paginate_by = 10  # Module 8: 10 employees per page

    def get_queryset(self):
        queryset = super().get_queryset()
        form = EmployeeSearchForm(self.request.GET or None)

        if form.is_valid():
            q = form.cleaned_data.get('q')
            department = form.cleaned_data.get('department')
            designation = form.cleaned_data.get('designation')
            status = form.cleaned_data.get('status')

            if q:
                queryset = queryset.filter(
                    Q(employee_id__icontains=q)
                    | Q(first_name__icontains=q)
                    | Q(last_name__icontains=q)
                    | Q(email__icontains=q)
                )
            if department:
                queryset = queryset.filter(department=department)
            if designation:
                queryset = queryset.filter(designation__icontains=designation)
            if status:
                queryset = queryset.filter(status=status)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_form'] = EmployeeSearchForm(self.request.GET or None)
        # Preserve query params across pagination links
        params = self.request.GET.copy()
        params.pop('page', None)
        context['querystring'] = params.urlencode()
        return context


class EmployeeDetailView(DetailView):
    """Employee Detail page (Module 4)."""
    model = Employee
    template_name = 'employees/detail.html'
    context_object_name = 'employee'


class EmployeeCreateView(SuccessMessageMixin, CreateView):
    """Create Employee (Module 4 + Module 5 Generic Views)."""
    model = Employee
    form_class = EmployeeForm
    template_name = 'employees/create.html'
    success_url = reverse_lazy('employees:employee_list')
    success_message = 'Employee "%(employee_id)s" created successfully.'

    def form_invalid(self, form):
        messages.error(self.request, 'Validation failed. Please correct the errors below.')
        return super().form_invalid(form)


class EmployeeUpdateView(SuccessMessageMixin, UpdateView):
    """Update Employee (Module 4 + Module 5 Generic Views)."""
    model = Employee
    form_class = EmployeeForm
    template_name = 'employees/update.html'
    success_message = 'Employee "%(employee_id)s" updated successfully.'

    def get_success_url(self):
        return reverse_lazy('employees:employee_detail', kwargs={'pk': self.object.pk})

    def form_invalid(self, form):
        messages.error(self.request, 'Validation failed. Please correct the errors below.')
        return super().form_invalid(form)


class EmployeeDeleteView(DeleteView):
    """Delete Employee with confirmation page (Module 4 + Module 5)."""
    model = Employee
    template_name = 'employees/delete.html'
    context_object_name = 'employee'
    success_url = reverse_lazy('employees:employee_list')

    def form_valid(self, form):
        employee_id = self.get_object().employee_id
        response = super().form_valid(form)
        messages.success(self.request, f'Employee "{employee_id}" deleted successfully.')
        return response


class EmployeeImageDeleteView(DeleteView):
    """Remove only the profile image, keep the employee record (Module 6)."""
    model = Employee
    template_name = 'employees/delete_image.html'
    context_object_name = 'employee'

    def get_success_url(self):
        return reverse_lazy('employees:employee_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        self.object = self.get_object()
        if self.object.profile_image:
            self.object.profile_image.delete(save=False)
            self.object.profile_image = None
            self.object.save()
            messages.success(self.request, 'Profile image removed successfully.')
        return_url = self.get_success_url()
        from django.shortcuts import redirect
        return redirect(return_url)
