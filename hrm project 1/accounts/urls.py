from django.urls import path

from . import views

app_name = 'accounts'

urlpatterns = [
    # Landing / redirect
    path('', views.redirect_dashboard, name='home'),
    path('dashboard/', views.redirect_dashboard, name='redirect_dashboard'),

    # Module 4 & 5 - Registration / Login / Logout
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Module 8 - Dashboards
    path('dashboard/admin/', views.admin_dashboard, name='admin_dashboard'),
    path('dashboard/hr/', views.hr_dashboard, name='hr_dashboard'),
    path('dashboard/manager/', views.manager_dashboard, name='manager_dashboard'),
    path('dashboard/employee/', views.employee_dashboard, name='employee_dashboard'),

    # Module 9 - Password management
    path('change-password/', views.change_password_view, name='change_password'),
    path('forgot-password/', views.forgot_password_view, name='forgot_password'),
    path('reset-password/<uidb64>/<token>/', views.reset_password_view, name='reset_password'),

    # Module 10 - Profile management
    path('profile/', views.profile_view, name='profile'),
]
