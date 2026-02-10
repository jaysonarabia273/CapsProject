from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta
import random
import string
from accounts.models import StudentProfile, CounselorProfile, UserRole, ProfessorProfile
from accounts.forms import (
    StudentSignupStep1Form, StudentSignupStep2Form, StudentSignupStep3Form,
    CounselorSignupForm, LoginForm
)
from django.core.mail import send_mail
from django.conf import settings
from notifications.utils import create_notification, send_email_notification


def generate_otp():
    """Generate a 6-digit OTP"""
    return ''.join(random.choices(string.digits, k=6))


def send_otp_email(email, otp):
    """Send OTP to email"""
    subject = 'CVSU Guidance Office - Email Verification Code'
    message = f"""
    Hello,
    
    Your OTP verification code is: {otp}
    
    This code will expire in 10 minutes. Please do not share this code with anyone.
    
    If you did not request this code, please ignore this email.
    
    Best regards,
    CVSU Guidance Office
    """
    try:
        send_mail(
            subject,
            message,
            settings.EMAIL_HOST_USER,
            [email],
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        return False


def custom_login(request, user, role):
    """
    Custom login using ONLY role-specific session keys.
    No Django login() call - prevents session conflicts.
    Allows student and counselor to be logged in simultaneously.
    """
    request.session[f'{role}_user_id'] = user.id
    request.session[f'{role}_username'] = user.username
    request.session[f'{role}_email'] = user.email
    request.session[f'{role}_first_name'] = user.first_name
    request.session[f'{role}_is_authenticated'] = True
    request.session.modified = True


def get_current_user_from_session(request):
    """
    Get the currently authenticated user based on session role keys.
    Returns (user, role) tuple, or (None, None) if not authenticated.
    Checks student first, then counselor.
    """
    # Check student session
    if request.session.get('student_is_authenticated') and request.session.get('student_user_id'):
        try:
            user = User.objects.get(id=request.session['student_user_id'])
            return user, 'student'
        except User.DoesNotExist:
            pass
    
    # Check counselor session
    if request.session.get('counselor_is_authenticated') and request.session.get('counselor_user_id'):
        try:
            user = User.objects.get(id=request.session['counselor_user_id'])
            return user, 'counselor'
        except User.DoesNotExist:
            pass
    
    return None, None


def session_login_required(view_func):
    """
    Decorator that checks session-based authentication instead of Django's login_required.
    Allows views to work with independent student/counselor sessions.
    """
    from functools import wraps
    
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        user, role = get_current_user_from_session(request)
        if not user:
            from django.urls import reverse
            return redirect('accounts:role_selection')
        
        # Add user and role to request for use in the view
        request.session_user = user
        request.session_role = role
        # Mirror Django's request.user for downstream compatibility
        request.user = user
        
        return view_func(request, *args, **kwargs)
    
    return wrapper


def role_selection(request):
    """Role selection page before login/signup"""
    if request.user.is_authenticated:
        return redirect('accounts:home')
    return render(request, 'accounts/role_selection.html')


# ==================== STUDENT VIEWS ====================

def student_signup_step1(request):
    """Step 1: Student Account Creation"""
    if request.method == 'POST':
        form = StudentSignupStep1Form(request.POST)
        if form.is_valid():
            # Store data in session for next steps
            request.session['signup_data'] = {
                'cvsu_email': form.cleaned_data['cvsu_email'],
                'student_number': form.cleaned_data['student_number'],
                'password': form.cleaned_data['password'],
            }
            messages.success(request, 'Step 1 completed! Please verify your identity.')
            return redirect('accounts:student_signup_step2')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = StudentSignupStep1Form()

    return render(request, 'accounts/student_signup_step1.html', {'form': form})


def student_signup_step2(request):
    """Step 2: Student Identity Verification"""
    if 'signup_data' not in request.session:
        messages.warning(request, 'Please complete Step 1 first.')
        return redirect('accounts:student_signup_step1')

    if request.method == 'POST':
        form = StudentSignupStep2Form(request.POST, request.FILES)
        if form.is_valid():
            request.session['signup_data']['document_type'] = form.cleaned_data['document_type']
            request.session['signup_data']['id_file'] = 'received'  # File will be handled in step 3
            request.session.modified = True
            messages.success(request, 'Identity document uploaded! Now complete your profile.')
            return redirect('accounts:student_signup_step3')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{error}")
    else:
        form = StudentSignupStep2Form()

    return render(request, 'accounts/student_signup_step2.html', {'form': form})


def student_signup_step3(request):
    """Step 3: Main Account Setup & OTP Verification"""
    if 'signup_data' not in request.session:
        messages.warning(request, 'Please complete Step 1 first.')
        return redirect('accounts:student_signup_step1')

    signup_data = request.session.get('signup_data', {})

    if request.method == 'POST':
        form = StudentSignupStep3Form(request.POST)
        if form.is_valid():
            # Verify OTP
            # TEMPORARY: allow a fixed OTP in DEBUG to unblock testing.
            # Remove this block once verification is confirmed working.
            temp_otp = '000000'
            if settings.DEBUG and form.cleaned_data['otp_code'] == temp_otp:
                pass
            else:
                otp_from_session = request.session.get('otp_code')
                if not otp_from_session:
                    messages.error(request, 'OTP not found. Please request a new one.')
                    return redirect('accounts:student_signup_step3')

                # Check OTP expiry
                otp_expires = request.session.get('otp_expires')
                if otp_expires and timezone.now().timestamp() > float(otp_expires):
                    messages.error(request, 'OTP has expired. Please request a new one.')
                    return redirect('accounts:student_signup_step3')

                if form.cleaned_data['otp_code'] != otp_from_session:
                    messages.error(request, 'Invalid OTP. Please try again.')
                    return render(request, 'accounts/student_signup_step3.html', {'form': form})

            # Create user and student profile
            try:
                # Create Django user
                user = User.objects.create_user(
                    username=signup_data['cvsu_email'],
                    email=form.cleaned_data['main_email'],
                    password=signup_data['password'],
                    first_name=form.cleaned_data['full_name'].split()[0] if form.cleaned_data['full_name'] else '',
                    last_name=' '.join(form.cleaned_data['full_name'].split()[1:]) if len(form.cleaned_data['full_name'].split()) > 1 else '',
                )

                # Create student profile
                StudentProfile.objects.create(
                    user=user,
                    student_number=signup_data['student_number'],
                    cvsu_email=signup_data['cvsu_email'],
                    main_email=form.cleaned_data['main_email'],
                    full_name=form.cleaned_data['full_name'],
                    course=form.cleaned_data.get('course', ''),
                    year_level=form.cleaned_data.get('year_level', ''),
                    is_email_verified=True,
                    verification_status='pending',  # Pending counselor verification
                )

                # Create user role
                UserRole.objects.create(user=user, role='student')

                # Clear session data
                del request.session['signup_data']
                if 'otp_code' in request.session:
                    del request.session['otp_code']
                if 'otp_expires' in request.session:
                    del request.session['otp_expires']

                messages.success(request, 'Account created successfully! Please wait for identity verification.')
                return redirect('accounts:student_login')

            except Exception as e:
                messages.error(request, f'Error creating account: {str(e)}')
                return render(request, 'accounts/student_signup_step3.html', {'form': form})

    else:
        form = StudentSignupStep3Form()
        # Send OTP if not already sent
        if 'otp_code' not in request.session:
            otp = generate_otp()
            main_email = signup_data.get('main_email', '')
            
            if send_otp_email(signup_data['cvsu_email'], otp):
                request.session['otp_code'] = otp
                # OTP expires in 10 minutes
                request.session['otp_expires'] = str((timezone.now() + timedelta(minutes=10)).timestamp())
                messages.info(request, f'OTP sent to {signup_data["cvsu_email"]}')
            else:
                messages.warning(request, 'Could not send OTP. Please try again.')

    return render(request, 'accounts/student_signup_step3.html', {'form': form, 'email': signup_data.get('cvsu_email', '')})


def student_login(request):
    """Student Login"""
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']

            # Try authenticating with email or username
            user = authenticate(request, username=username, password=password)
            if not user:
                # Try with email
                try:
                    user_obj = User.objects.get(email=username)
                    user = authenticate(request, username=user_obj.username, password=password)
                except User.DoesNotExist:
                    user = None

            if user:
                # Check if user is a student
                try:
                    if user.role_info.role == 'student':
                        custom_login(request, user, 'student')
                        messages.success(request, f'Welcome, {user.first_name}!')
                        return redirect('accounts:student_dashboard')
                    else:
                        messages.error(request, 'This account is not a student account.')
                except UserRole.DoesNotExist:
                    messages.error(request, 'User role not found.')
            else:
                messages.error(request, 'Invalid email/username or password.')
    else:
        form = LoginForm()

    return render(request, 'accounts/student_login.html', {'form': form})


# ==================== COUNSELOR VIEWS ====================

def counselor_signup(request):
    """Counselor Registration"""
    if request.method == 'POST':
        form = CounselorSignupForm(request.POST)
        if form.is_valid():
            try:
                # Create Django user
                user = User.objects.create_user(
                    username=form.cleaned_data['email'],
                    email=form.cleaned_data['email'],
                    password=form.cleaned_data['password'],
                    first_name=form.cleaned_data['full_name'].split()[0] if form.cleaned_data['full_name'] else '',
                    last_name=' '.join(form.cleaned_data['full_name'].split()[1:]) if len(form.cleaned_data['full_name'].split()) > 1 else '',
                )

                # Create counselor profile
                CounselorProfile.objects.create(
                    user=user,
                    full_name=form.cleaned_data['full_name'],
                    email=form.cleaned_data['email'],
                    employee_id=form.cleaned_data.get('employee_id', ''),
                )

                # Create user role
                UserRole.objects.create(user=user, role='counselor')

                # Send welcome email
                send_otp_email(form.cleaned_data['email'], 'Welcome to CVSU Guidance Office')

                messages.success(request, 'Account created successfully! Please login.')
                return redirect('accounts:counselor_login')

            except Exception as e:
                messages.error(request, f'Error creating account: {str(e)}')

    else:
        form = CounselorSignupForm()

    return render(request, 'accounts/counselor_signup.html', {'form': form})


def counselor_login(request):
    """Counselor Login"""
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']

            user = authenticate(request, username=username, password=password)
            if not user:
                try:
                    user_obj = User.objects.get(email=username)
                    user = authenticate(request, username=user_obj.username, password=password)
                except User.DoesNotExist:
                    user = None

            if user:
                try:
                    if user.role_info.role == 'counselor':
                        custom_login(request, user, 'counselor')
                        messages.success(request, f'Welcome, {user.first_name}!')
                        return redirect('accounts:counselor_dashboard')
                    else:
                        messages.error(request, 'This account is not a counselor account.')
                except UserRole.DoesNotExist:
                    messages.error(request, 'User role not found.')
            else:
                messages.error(request, 'Invalid email/username or password.')
    else:
        form = LoginForm()

    return render(request, 'accounts/counselor_login.html', {'form': form})


# ==================== SHARED VIEWS ====================

@login_required(login_url='accounts:role_selection')
def home(request):
    """Home/Dashboard routing"""
    try:
        role = request.user.role_info.role
        if role == 'student':
            return redirect('accounts:student_dashboard')
        elif role == 'counselor':
            return redirect('accounts:counselor_dashboard')
        elif role == 'professor':
            return redirect('accounts:professor_dashboard')
    except UserRole.DoesNotExist:
        messages.warning(request, 'User role not found.')
    
    return redirect('accounts:role_selection')


@login_required(login_url='accounts:role_selection')
def logout_view(request):
    """Logout user"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('accounts:role_selection')


def student_dashboard(request):
    """Student Dashboard - Authentication via session keys only"""
    # Check if student is logged in via session
    if not request.session.get('student_is_authenticated'):
        return redirect('accounts:student_login')
    
    student_user_id = request.session.get('student_user_id')
    if not student_user_id:
        return redirect('accounts:student_login')
    
    try:
        user = User.objects.get(id=student_user_id)
        student_profile = user.student_profile
    except (User.DoesNotExist, AttributeError):
        request.session['student_is_authenticated'] = False
        request.session.modified = True
        return redirect('accounts:student_login')
    
    from cases.models import Session
    from notifications.models import Notification
    
    # Get session statistics
    total_sessions = Session.objects.filter(student=student_profile).count()
    pending_sessions = Session.objects.filter(student=student_profile, status='pending').count()
    completed_sessions = Session.objects.filter(student=student_profile, status='finished').count()
    recent_sessions = Session.objects.filter(student=student_profile).order_by('-created_at')[:5]
    approved_calendar_sessions = Session.objects.filter(
        student=student_profile,
        scheduled_date__isnull=False
    ).exclude(status='cancelled').order_by('-scheduled_date')
    
    # Get notifications
    unread_notifications = Notification.objects.filter(user=user, read_status=False).count()
    latest_approval_notification = Notification.objects.filter(
        user=user,
        read_status=False,
        notification_type='session_approved'
    ).order_by('-created_at').first()
    
    context = {
        'total_sessions': total_sessions,
        'pending_sessions': pending_sessions,
        'completed_sessions': completed_sessions,
        'recent_sessions': recent_sessions,
        'approved_calendar_sessions': approved_calendar_sessions,
        'unread_notifications': unread_notifications,
        'latest_approval_notification': latest_approval_notification,
        'user': user,
    }
    return render(request, 'accounts/student_dashboard.html', context)


@session_login_required
def counselor_dashboard(request):
    """Counselor Dashboard - Authentication via session keys only"""
    # Check if counselor is logged in via session
    if not request.session.get('counselor_is_authenticated'):
        return redirect('accounts:counselor_login')
    
    counselor_user_id = request.session.get('counselor_user_id')
    if not counselor_user_id:
        return redirect('accounts:counselor_login')
    
    try:
        user = User.objects.get(id=counselor_user_id)
        counselor_profile = user.counselor_profile
    except (User.DoesNotExist, AttributeError):
        request.session['counselor_is_authenticated'] = False
        request.session.modified = True
        return redirect('accounts:counselor_login')
    
    from cases.models import Session, Case
    from accounts.models import StudentProfile
    from notifications.models import Notification
    
    # Get statistics
    total_students = StudentProfile.objects.count()
    pending_requests = Session.objects.filter(status='pending').count()
    active_cases = Case.objects.filter(status__in=['open', 'in_progress']).count()
    completed_sessions = Session.objects.filter(counselor=counselor_profile, status='finished').count()
    pending_sessions = Session.objects.filter(status='pending').order_by('-created_at')[:5]
    approved_calendar_sessions = Session.objects.filter(
        counselor=counselor_profile,
        scheduled_date__isnull=False
    ).exclude(status='cancelled').order_by('-scheduled_date')
    unread_notifications = Notification.objects.filter(user=user, read_status=False).count()
    
    context = {
        'total_students': total_students,
        'pending_requests': pending_requests,
        'active_cases': active_cases,
        'completed_sessions': completed_sessions,
        'pending_sessions': pending_sessions,
        'approved_calendar_sessions': approved_calendar_sessions,
        'unread_notifications': unread_notifications,
        'user': user,
    }
    return render(request, 'accounts/counselor_dashboard.html', context)
