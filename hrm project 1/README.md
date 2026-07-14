# HRMS – Django Authentication, RBAC & Employee Management

A Django project implementing everything in the course outline:

- **Module 1** – Authentication vs Authorization concepts (see below)
- **Module 2** – Django's built-in auth (User model, sessions, hashing, permissions, groups)
- **Module 3** – Custom `User` model (email-based login, `employee_id`, `phone`, `role`, `profile_image`)
- **Module 4** – Registration with validation (unique email, `EMPxxx` employee ID, strong password rules)
- **Module 5** – Login / Logout
- **Module 6** – Role-Based Access Control via `@admin_required`, `@hr_required`, `@manager_required`, `@employee_required` decorators
- **Module 7** – Django Groups & Permissions, auto-synced to `role` via a signal, with a `setup_groups` management command
- **Module 8** – Role-based dashboards (Admin / HR / Manager / Employee) with redirection after login
- **Module 9** – Change password, forgot password (email token), reset password
- **Module 10** – Profile management (photo, phone, personal details, password)

## Project layout

```
hrms_project/
├── manage.py
├── requirements.txt
├── hrms_project/        # project settings, urls
├── accounts/             # custom User model, auth, RBAC, dashboards, password mgmt, profile
│   ├── models.py          # User model + Role choices
│   ├── managers.py        # CustomUserManager (email-based)
│   ├── forms.py            # Registration / Login / Password forms + validators
│   ├── decorators.py       # role_required + admin/hr/manager/employee_required
│   ├── signals.py          # keeps auth Groups in sync with user.role
│   ├── views.py            # register, login, logout, dashboards, password mgmt, profile
│   ├── urls.py
│   ├── admin.py
│   ├── management/commands/setup_groups.py   # Module 7: creates Groups + Permissions
│   └── templates/accounts/...
└── employees/             # Employee profile model + CRUD (department, salary, etc.)
    ├── models.py
    ├── forms.py, views.py, urls.py, admin.py
    └── templates/employees/...
```

## Setup

```bash
python -m venv venv
source venv/bin/activate        # venv\Scripts\activate on Windows
pip install -r requirements.txt

python manage.py makemigrations
python manage.py migrate

# Module 7: create the Admin/HR/Manager/Employee groups + Employee model permissions
python manage.py setup_groups

# Create a superuser (role defaults to ADMIN)
python manage.py createsuperuser

python manage.py runserver
```

Visit **http://127.0.0.1:8000/accounts/register/** to create accounts, or
**http://127.0.0.1:8000/admin/** to manage everything via Django admin.

## Key URLs

| URL | Purpose |
|---|---|
| `/accounts/register/` | Registration |
| `/accounts/login/` | Login |
| `/accounts/logout/` | Logout |
| `/accounts/dashboard/` | Redirects to the correct role dashboard |
| `/accounts/dashboard/admin/` | Admin dashboard (ADMIN only) |
| `/accounts/dashboard/hr/` | HR dashboard (ADMIN, HR) |
| `/accounts/dashboard/manager/` | Manager dashboard (ADMIN, MANAGER) |
| `/accounts/dashboard/employee/` | Employee dashboard (any authenticated role) |
| `/accounts/change-password/` | Change password |
| `/accounts/forgot-password/` | Request password reset email |
| `/accounts/reset-password/<uidb64>/<token>/` | Set a new password from the emailed link |
| `/accounts/profile/` | Update profile photo / phone / name |
| `/employees/` | Employee list (ADMIN, HR) |
| `/employees/add/` `/employees/<id>/edit/` `/employees/<id>/delete/` | Employee CRUD, permission-checked |

## Notes

- **Authentication** = "who are you?" (login/logout/password check).
  **Authorization** = "what are you allowed to do?" (role checks, e.g. only HR can manage employees).
- Passwords must be 8+ characters with at least one uppercase, one lowercase, one digit and one
  special character (enforced in `accounts/forms.py::validate_strong_password`).
- Employee IDs must match `EMP\d{3,}` (e.g. `EMP001`).
- In development, password-reset emails are printed to the console (`EMAIL_BACKEND` = console
  backend in `settings.py`). Swap in an SMTP backend for production.
- Every time a `User.role` changes, a signal keeps the user's Django `Group` membership
  (Admin/HR/Manager/Employee) in sync, so `has_perm()` checks and `@role_required` decorators
  both work off the same source of truth.
- This project was written and syntax-verified in this environment, but **has not been run
  against a live Django server** here (no network access to install packages). Please run
  `python manage.py check` after `pip install -r requirements.txt` to catch anything
  environment-specific before deploying.
