# CVSU Guidance Office - Case Tracking and Record Management System

## Project Overview

A comprehensive Django-based web application for managing student counseling sessions, evaluations, and case records at Cavite State University Bacoor Campus. The system provides role-based access for students, counselors, and professors with real-time notifications, analytics, and PDF reporting.

## Features

### Student Features
- 3-step registration process with email verification and identity verification
- Real-time session request and status tracking
- Notification system for session updates
- Profile management
- View counselor notes and recommendations

### Counselor Features
- Dashboard with integrated calendar
- Session management (approve/decline/reschedule)
- Student evaluation for discipline cases
- Integrated case management system
- Analytics and PDF report generation
- Professor report management

### System Features
- Email-based OTP verification
- Role-based access control (RBAC)
- Responsive design with CVSU color theme (Green/Blue/Yellow)
- Real-time notifications
- Comprehensive audit logging
- Data export capabilities

## Technology Stack

- **Backend**: Django 4.2
- **Database**: MySQL
- **Frontend**: Bootstrap 5, HTML5, CSS3, JavaScript
- **Email**: SMTP (configurable)
- **PDF Generation**: ReportLab
- **Authentication**: Django Auth + OTP system

## Installation & Setup

### Prerequisites
- Python 3.8+
- MySQL Server
- Git

### Step 1: Clone and Setup Environment

```bash
cd c:\Users\Arabia\OneDrive\Desktop\CapstoneAB
python -m venv venv
venv\Scripts\activate
```

### Step 2: Install Dependencies

```bash
pip install Django==4.2 PyMySQL python-dotenv python-decouple Pillow \
  django-crispy-forms crispy-bootstrap5 django-cors-headers \
  djangorestframework PyJWT reportlab xhtml2pdf django-extensions \
  mysql-connector-python
```

### Step 3: Create MySQL Database

```bash
python setup_mysql_db.py
```

### Step 4: Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 5: Create Superuser

```bash
python manage.py createsuperuser
```

### Step 6: Run Development Server

```bash
python manage.py runserver
```

Visit `http://localhost:8000` in your browser.

## Project Structure

```
CapstoneAB/
├── case_tracking_system/       # Main Django project
│   ├── settings.py            # Project settings
│   ├── urls.py                # URL routing
│   └── wsgi.py
├── accounts/                   # Authentication & User Management
│   ├── models.py              # UserRole, StudentProfile, CounselorProfile
│   ├── views.py               # Auth views
│   ├── forms.py               # Registration & Login forms
│   ├── urls.py
│   └── migrations/
├── cases/                      # Session & Case Management
│   ├── models.py              # Session, Case, StudentEvaluation
│   ├── views.py
│   └── urls.py
├── notifications/             # Notification System
│   ├── models.py              # Notification, EmailLog
│   ├── views.py
│   └── urls.py
├── analytics/                 # Reports & Analytics
│   ├── models.py              # AnalyticsReport
│   ├── views.py
│   └── urls.py
├── templates/                 # HTML Templates
│   ├── base.html              # Base template
│   ├── accounts/              # Auth templates
│   └── cases/                 # Case templates
├── static/                    # Static files
│   ├── css/style.css          # Global styles
│   └── js/main.js             # Global JavaScript
├── media/                     # Uploaded files
├── manage.py
└── setup_mysql_db.py         # Database setup script
```

## Database Models

### accounts
- **UserRole**: Tracks user role (student/counselor/professor)
- **StudentProfile**: Student information with verification status
- **CounselorProfile**: Counselor information
- **ProfessorProfile**: Professor information

### cases
- **Session**: Counseling session requests
- **Case**: Centralized case tracking (counseling/offense)
- **StudentEvaluation**: Disciplinary evaluation records
- **ProfessorReport**: Professor incident reports

### notifications
- **Notification**: In-app notifications
- **EmailLog**: Email delivery logs

### analytics
- **AnalyticsReport**: Generated analytics reports

## Configuration

### Email Setup

Create `.env` file in project root:

```
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
```

### Database Configuration

Edit `case_tracking_system/settings.py`:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'case_tracking_db',
        'USER': 'root',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

## API Endpoints

### Authentication
- `GET/POST /auth/` - Role selection
- `POST /auth/student/signup/step1/` - Student signup step 1
- `POST /auth/student/signup/step2/` - Student signup step 2
- `POST /auth/student/signup/step3/` - Student signup step 3
- `POST /auth/student/login/` - Student login
- `POST /auth/counselor/signup/` - Counselor signup
- `POST /auth/counselor/login/` - Counselor login
- `GET /auth/logout/` - Logout

### Cases
- `POST /cases/sessions/create/` - Create session request
- `GET /cases/sessions/list/` - List sessions
- `GET /cases/sessions/<id>/` - Session details
- `GET /cases/case-list/` - List cases
- `GET /cases/case/<id>/` - Case details

### Analytics
- `GET /analytics/dashboard/` - Analytics dashboard
- `POST /analytics/reports/` - Generate report

### Notifications
- `GET /notifications/list/` - Get notifications
- `POST /notifications/mark-as-read/<id>/` - Mark notification as read

## User Roles

### Student
- Register with CVSU email (bc.firstname.lastname@cvsu.edu.ph)
- Upload identity verification document
- Request counseling sessions
- Track session status and updates
- Receive notifications
- View counselor notes

### Counselor
- Approve/decline session requests
- Schedule sessions with students
- Create student evaluations (discipline cases)
- Manage and track cases
- View analytics and generate reports
- Manage professor reports

### Professor (Optional)
- Report student incidents
- View report status
- Receive feedback on actions taken

## Security Features

- Password hashing (bcrypt)
- CSRF protection on all forms
- XSS prevention
- SQL injection prevention
- OTP-based email verification
- Role-based access control
- Secure session management
- File upload validation

## Color Scheme

- **Primary Green**: #1b5e20
- **Secondary Green**: #2e7d32
- **Light Green**: #81c784
- **Primary Blue**: #0d47a1
- **Secondary Blue**: #1565c0
- **Accent Yellow**: #ffc107

## Development Guidelines

### Adding New Features

1. Create models in respective app's `models.py`
2. Generate migrations: `python manage.py makemigrations`
3. Apply migrations: `python manage.py migrate`
4. Create views in `views.py`
5. Add URLs in `urls.py`
6. Create templates
7. Test functionality

### Template Structure

All templates should:
- Extend `base.html`
- Use Bootstrap 5 classes
- Follow the color theme
- Include appropriate icons (Font Awesome)
- Be responsive

### Code Style

- Follow PEP 8 conventions
- Use meaningful variable names
- Add docstrings to functions
- Include comments for complex logic
- Keep functions under 50 lines when possible

## Testing

Run tests:
```bash
python manage.py test
```

Run specific app tests:
```bash
python manage.py test accounts
```

## Deployment

### Production Checklist

- [ ] Set `DEBUG = False` in settings.py
- [ ] Set secure `SECRET_KEY`
- [ ] Configure allowed hosts
- [ ] Set up HTTPS
- [ ] Configure email service
- [ ] Create database backups
- [ ] Set up logging
- [ ] Run security checks: `python manage.py check --deploy`

### Running on Production

```bash
gunicorn case_tracking_system.wsgi:application --bind 0.0.0.0:8000
```

## Troubleshooting

### Database Connection Issues

```bash
# Test MySQL connection
python manage.py dbshell

# Recreate database
python setup_mysql_db.py
python manage.py migrate
```

### Migration Issues

```bash
# Reset migrations (development only)
python manage.py migrate accounts zero
python manage.py migrate

# Show migration status
python manage.py showmigrations
```

### Email Not Sending

- Check credentials in .env or settings.py
- Enable "Less secure apps" for Gmail
- Use App Passwords for Gmail accounts with 2FA
- Check EMAIL_BACKEND setting

## Performance Optimization

- Use database indexes for frequently queried fields
- Implement caching for analytics data
- Optimize image uploads (resize before storing)
- Use pagination for large datasets
- Implement AJAX for real-time notifications

## Support & Maintenance

For issues or questions:
1. Check Django documentation: https://docs.djangoproject.com/
2. Review error logs
3. Check database integrity
4. Verify user permissions

## License

Internal use only - Cavite State University

## Contributing

When contributing:
1. Create feature branches
2. Write clean, documented code
3. Test thoroughly
4. Create pull requests with descriptions
5. Ensure code follows PEP 8 standards

## Future Enhancements

- SMS notifications
- Mobile app (React Native)
- Advanced analytics with AI
- Video conferencing for sessions
- Document management system
- Integration with student information system
- Multi-language support
- Dark mode
- Export to Excel

## Last Updated

February 4, 2026

## Version

1.0.0 - Initial Release
