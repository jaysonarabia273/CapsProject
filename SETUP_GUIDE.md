# CVSU Guidance Office - Complete Setup & Deployment Guide

## Table of Contents
1. [Initial Setup](#initial-setup)
2. [Database Configuration](#database-configuration)
3. [Email Configuration](#email-configuration)
4. [Admin Setup](#admin-setup)
5. [Creating Test Data](#creating-test-data)
6. [Running the Application](#running-the-application)
7. [Production Deployment](#production-deployment)
8. [Troubleshooting](#troubleshooting)

---

## Initial Setup

### 1. Prerequisites
- Python 3.8+ installed
- MySQL Server installed and running
- Git (optional)
- Visual Studio Code (recommended)

### 2. Install Python Packages

```bash
# Navigate to project directory
cd c:\Users\Arabia\OneDrive\Desktop\CapstoneAB

# Create virtual environment (optional but recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

Or install manually:

```bash
pip install Django==4.2 PyMySQL python-dotenv python-decouple Pillow \
  django-crispy-forms crispy-bootstrap5 django-cors-headers \
  djangorestframework PyJWT reportlab xhtml2pdf django-extensions \
  mysql-connector-python
```

---

## Database Configuration

### 1. Create MySQL Database

Run the provided setup script:

```bash
python setup_mysql_db.py
```

This will create a database named `case_tracking_db` with UTF8MB4 encoding.

**Manual Setup (if script fails):**

```sql
-- Open MySQL command line and run:
CREATE DATABASE IF NOT EXISTS case_tracking_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 2. Configure Database Credentials

Edit `case_tracking_system/settings.py`:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'case_tracking_db',
        'USER': 'root',                    # Your MySQL username
        'PASSWORD': 'your_password',       # Your MySQL password (leave empty if no password)
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

### 3. Run Database Migrations

```bash
# Create migration files
python manage.py makemigrations

# Apply migrations to database
python manage.py migrate

# Check migration status
python manage.py showmigrations
```

---

## Email Configuration

### For Gmail

1. **Enable 2-Factor Authentication** in your Google Account
2. **Generate App Password:**
   - Go to https://myaccount.google.com/apppasswords
   - Select Mail and Windows Computer
   - Copy the generated 16-character password

3. **Create `.env` file** in project root:

```env
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-16-char-app-password
```

### For Other Email Providers

**Outlook/Hotmail:**
```env
EMAIL_HOST=smtp-mail.outlook.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@outlook.com
EMAIL_HOST_PASSWORD=your-password
```

**Development (Console Output):**
```python
# In settings.py (for testing without sending emails)
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
```

---

## Admin Setup

### 1. Create Superuser

```bash
python manage.py createsuperuser
```

Provide:
- Username: `admin`
- Email: `admin@cvsu.edu.ph`
- Password: (create a strong password)

### 2. Access Django Admin

- Start the server: `python manage.py runserver`
- Visit: http://localhost:8000/admin/
- Login with superuser credentials

### 3. Create Sample Counselor Account

In Django Admin (http://localhost:8000/admin/):

1. Go to Users → Add User
2. Create a user:
   - Username: `counselor1`
   - Email: `counselor1@cvsu.edu.ph`
   - Password: (set a password)
   - Staff status: ✓
   - Active: ✓

3. Go to Counselor Profiles → Add Counselor Profile
   - User: Select `counselor1`
   - Full Name: `Ms. Janette E. Alagar`
   - Email: `janette.alagar@cvsu.edu.ph`
   - Employee ID: `EMP001`

4. Go to User Roles → Add User Role
   - User: Select `counselor1`
   - Role: `counselor`

---

## Creating Test Data

### Create Test Student Account

1. Visit http://localhost:8000/auth/
2. Click "Student"
3. Proceed through 3-step registration:
   - Email: `bc.juan.dela.cruz@cvsu.edu.ph`
   - Student Number: `2024-001`
   - Password: `TestPassword123!`
   - Full Name: `Juan Dela Cruz`
   - Main Email: `juan.delacruz@gmail.com`

Note: The OTP will be printed to console (development mode)

### Create Test Counselor Account

1. Visit http://localhost:8000/auth/
2. Click "Counselor"
3. Register with:
   - Email: `maria.santos@cvsu.edu.ph`
   - Full Name: `Dr. Maria Santos`
   - Employee ID: `EMP002`
   - Password: `TestPassword123!`

---

## Running the Application

### Development Server

```bash
# Simple start
python manage.py runserver

# Specify host and port
python manage.py runserver 0.0.0.0:8000

# For external access (on network)
python manage.py runserver 0.0.0.0:8000
```

Access the application:
- Main page: http://localhost:8000/
- Admin panel: http://localhost:8000/admin/

### Static Files in Development

Django automatically serves static files during development. To collect them manually:

```bash
python manage.py collectstatic --noinput
```

---

## Production Deployment

### 1. Security Checklist

```python
# In settings.py, change:
DEBUG = False
ALLOWED_HOSTS = ['your-domain.com', 'www.your-domain.com']
SECRET_KEY = os.environ.get('SECRET_KEY', 'your-secret-key-here')
```

### 2. Run Security Checks

```bash
python manage.py check --deploy
```

### 3. Collect Static Files

```bash
python manage.py collectstatic --clear --noinput
```

### 4. Using Gunicorn (Production WSGI Server)

```bash
# Install gunicorn
pip install gunicorn

# Run with gunicorn
gunicorn case_tracking_system.wsgi:application --bind 0.0.0.0:8000 --workers 4
```

### 5. Using Nginx (Reverse Proxy)

Create `/etc/nginx/sites-available/cvsu-guidance`:

```nginx
upstream django_app {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name your-domain.com;

    location /static/ {
        alias /path/to/CapstoneAB/staticfiles/;
    }

    location /media/ {
        alias /path/to/CapstoneAB/media/;
    }

    location / {
        proxy_pass http://django_app;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### 6. Using Supervisor (Process Management)

Create `/etc/supervisor/conf.d/cvsu-guidance.conf`:

```ini
[program:cvsu-guidance]
directory=/path/to/CapstoneAB
command=/path/to/venv/bin/gunicorn case_tracking_system.wsgi:application --bind 127.0.0.1:8000
autostart=true
autorestart=true
user=www-data
```

Start supervisor:
```bash
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start cvsu-guidance
```

---

## Troubleshooting

### Database Connection Error

```
ERROR: 1049, "Unknown database 'case_tracking_db'"
```

**Solution:**
```bash
# Recreate database
python setup_mysql_db.py

# Reapply migrations
python manage.py migrate
```

### MySQL Authentication Failed

```
ERROR: 1045, "Access denied for user 'root'@'localhost'"
```

**Solution:**
1. Check your MySQL credentials in `settings.py`
2. Verify MySQL is running: `mysql -u root -p`
3. Reset MySQL password if needed

### Static Files Not Loading

```bash
# Collect all static files
python manage.py collectstatic --noinput

# Clear old static files
python manage.py collectstatic --clear --noinput
```

### OTP Not Sending

1. Check email configuration in `.env` or `settings.py`
2. In development, check console output for OTP
3. For Gmail: enable "Less secure apps" or use App Passwords
4. Check `EMAIL_BACKEND` setting

### Migration Errors

```bash
# Show migration status
python manage.py showmigrations

# Revert specific migration
python manage.py migrate accounts 0001

# Revert all migrations
python manage.py migrate accounts zero
```

### Port Already in Use

```bash
# Windows: Find process on port 8000
netstat -ano | findstr :8000

# Kill the process
taskkill /PID <PID> /F

# Or use a different port
python manage.py runserver 8001
```

---

## Default Admin Account

After running migrations, you can use Django's built-in user creation:

```bash
python manage.py createsuperuser
```

### Pre-configured Accounts (for testing)

If you run the management command (to be created):
- Admin: admin/admin123
- Counselor: counselor1/password123

---

## File Structure Reference

```
CapstoneAB/
├── case_tracking_system/
│   ├── __init__.py          # PyMySQL configuration
│   ├── settings.py          # Django settings
│   ├── urls.py              # Main URL configuration
│   └── wsgi.py
├── accounts/                # User authentication app
│   ├── migrations/          # Database migrations
│   ├── models.py
│   ├── views.py
│   ├── forms.py
│   ├── urls.py
│   └── admin.py
├── cases/                   # Case management app
├── notifications/           # Notification system app
├── analytics/               # Analytics & reports app
├── templates/               # HTML templates
│   ├── base.html
│   ├── sidebar.html
│   └── accounts/
├── static/                  # CSS, JS, images
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── main.js
├── media/                   # User uploads
├── manage.py
├── setup_mysql_db.py        # Database creation script
├── requirements.txt         # Python dependencies
└── README.md               # Project documentation
```

---

## Useful Django Commands

```bash
# Create migrations for app
python manage.py makemigrations accounts

# Apply all migrations
python manage.py migrate

# Create a new Django app
python manage.py startapp appname

# Open Django shell
python manage.py shell

# Run custom management command
python manage.py command_name

# Test application
python manage.py test

# Database backup (to SQL file)
python manage.py dumpdata > backup.json

# Database restore (from SQL file)
python manage.py loaddata backup.json

# Check for deployment issues
python manage.py check --deploy
```

---

## Getting Help

1. **Django Documentation:** https://docs.djangoproject.com/
2. **Python Documentation:** https://docs.python.org/
3. **MySQL Documentation:** https://dev.mysql.com/doc/
4. **Bootstrap Documentation:** https://getbootstrap.com/docs/

---

## Last Updated

February 4, 2026

## Version

1.0.0 - Production Ready
