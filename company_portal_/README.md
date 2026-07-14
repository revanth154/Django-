# Employee Profile Management Portal

A Django-based Employee CRUD portal built as the company-level assignment
covering forms, validation, generic class-based views, file uploads,
search/filter, pagination, and the messages framework.

## Features

- **Employee Registration** — `ModelForm`-based create form with full field
  set (Employee ID, Name, Email, Phone, Department, Designation, Salary,
  Joining Date, Profile Image, Status).
- **Validation**
  - Employee ID must match `EMP` + digits and be unique.
  - Email must be unique and a valid email address.
  - Phone must be exactly 10 digits.
  - Salary must be between 10,000 and 500,000.
  - Joining date cannot be in the future.
- **CRUD** — Create, List, Detail, Update, Delete, all built on Django
  generic class-based views (`CreateView`, `ListView`, `DetailView`,
  `UpdateView`, `DeleteView`).
- **File Uploads** — Profile image upload/update/delete using
  `ImageField` + Pillow, served from `MEDIA_ROOT` in development.
- **Search & Filter** — Search by Employee ID, name, or email; filter by
  department, designation, and status.
- **Pagination** — 10 employees per page.
- **Messages Framework** — Success, error, and warning notifications for
  create/update/delete actions, mapped to Bootstrap alert styles.

## Project Structure

```
company_portal/
├── company_portal/          # Project settings, root urls, wsgi/asgi
├── employees/
│   ├── forms.py             # EmployeeForm, EmployeeSearchForm
│   ├── models.py            # Employee model + validators
│   ├── views.py             # Generic class-based views
│   ├── urls.py
│   ├── admin.py
│   ├── management/commands/seed_employees.py   # optional demo data
│   ├── templates/employees/
│   │   ├── base.html
│   │   ├── list.html
│   │   ├── detail.html
│   │   ├── create.html
│   │   ├── update.html
│   │   ├── delete.html
│   │   └── delete_image.html
│   └── static/employees/css/style.css
├── media/employees/          # uploaded profile images
├── manage.py
└── requirements.txt
```

## Setup

```bash
# 1. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Apply migrations
python manage.py migrate

# 4. Create an admin user (optional, for /admin/)
python manage.py createsuperuser

# 5. (Optional) Seed sample data
python manage.py seed_employees --count 25

# 6. Run the development server
python manage.py runserver
```

Visit `http://127.0.0.1:8000/employees/` to view the portal, or
`http://127.0.0.1:8000/admin/` for the Django admin.

## URLs

| URL                                | View                    |
|-------------------------------------|-------------------------|
| `/employees/`                       | List (search/filter/paginate) |
| `/employees/create/`                | Create                  |
| `/employees/<id>/`                  | Detail                  |
| `/employees/update/<id>/`           | Update                  |
| `/employees/delete/<id>/`           | Delete (confirmation)   |
| `/employees/<id>/image/delete/`     | Remove profile image only |

## Git Workflow

```bash
git checkout development
git pull origin development
git checkout -b feature/employee-crud

git add .
git commit -m "feat: implement employee forms"
git commit -m "feat: implement CRUD operations"
git commit -m "feat: add profile image upload"
git commit -m "feat: implement search and filtering"
git commit -m "feat: add pagination support"

git push origin feature/employee-crud
# then open a Pull Request into development
```

## Notes

- `DEBUG = True` and `SECRET_KEY` in `settings.py` are for local
  development only — replace both before deploying.
- Pillow is required for `ImageField`; it's listed in `requirements.txt`.
