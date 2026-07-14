from django.urls import path

from . import views

app_name = 'employees'

urlpatterns = [
    path('', views.EmployeeListView.as_view(), name='employee_list'),
    path('create/', views.EmployeeCreateView.as_view(), name='employee_create'),
    path('<int:pk>/', views.EmployeeDetailView.as_view(), name='employee_detail'),
    path('update/<int:pk>/', views.EmployeeUpdateView.as_view(), name='employee_update'),
    path('delete/<int:pk>/', views.EmployeeDeleteView.as_view(), name='employee_delete'),
    path('<int:pk>/image/delete/', views.EmployeeImageDeleteView.as_view(), name='employee_image_delete'),
]
