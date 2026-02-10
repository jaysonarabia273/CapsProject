from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count
from django.core.paginator import Paginator
from datetime import datetime, timedelta
from .models import Session, Case, StudentEvaluation, ProfessorReport
from .forms import (
    SessionRequestForm, SessionApprovalForm, SessionUpdateForm,
    CaseCreateForm, CaseUpdateForm, StudentEvaluationForm, ProfessorReportForm
)
from accounts.models import StudentProfile, CounselorProfile
from accounts.views import get_current_user_from_session, session_login_required
from notifications.models import Notification
from notifications.utils import create_notification, send_email_notification


@session_login_required
def request_session(request):
    """Student can request a counseling session"""
    user = request.session_user
    role = request.session_role

    if role != 'student':
        messages.error(request, 'Only students can request sessions.')
        return redirect('accounts:student_login')

    try:
        student_profile = user.student_profile
    except Exception:
        messages.error(request, 'Student profile not found.')
        return redirect('accounts:student_login')
    
    if request.method == 'POST':
        form = SessionRequestForm(request.POST)
        if form.is_valid():
            session = form.save(commit=False)
            session.student = student_profile
            session.status = 'pending'
            session.save()
            
            # Create notification for all counselors
            counselors = CounselorProfile.objects.all()
            for counselor in counselors:
                create_notification(
                    user=counselor.user,
                    notification_type='session_request',
                    message=f'{student_profile.user.get_full_name()} has requested a counseling session.',
                    related_session_id=session.id
                )
                send_email_notification(
                    recipient=counselor.user.email,
                    subject='New Session Request',
                    message=f'{student_profile.user.get_full_name()} has requested a counseling session for {session.reason}.',
                    notification_type='session_request'
                )
            
            messages.success(request, 'Your session request has been submitted successfully!')
            return redirect('cases:my_sessions')
    else:
        form = SessionRequestForm()
    
    return render(request, 'cases/request_session.html', {'form': form})


@session_login_required
def my_sessions(request):
    """Student views their sessions"""
    try:
        student_profile = request.user.student_profile
    except:
        messages.error(request, 'Only students can view this page.')
        return redirect('accounts:home')
    
    sessions = Session.objects.filter(student=student_profile).order_by('-created_at')
    
    # Filter by status
    status_filter = request.GET.get('status')
    if status_filter:
        sessions = sessions.filter(status=status_filter)
    
    paginator = Paginator(sessions, 10)
    page_number = request.GET.get('page')
    sessions_page = paginator.get_page(page_number)
    
    context = {
        'sessions': sessions_page,
        'status_filter': status_filter
    }
    return render(request, 'cases/my_sessions.html', context)


@session_login_required
def session_detail(request, session_id):
    """View session details"""
    session = get_object_or_404(Session, id=session_id)
    
    # Check permissions
    try:
        student_profile = request.user.student_profile
        if session.student != student_profile:
            messages.error(request, 'You do not have permission to view this session.')
            return redirect('cases:my_sessions')
    except:
        try:
            counselor_profile = request.user.counselor_profile
        except:
            messages.error(request, 'You do not have permission to view this session.')
            return redirect('accounts:home')
    
    return render(request, 'cases/session_detail.html', {'session': session})


@session_login_required
def manage_sessions(request):
    """Counselor manages all sessions"""
    try:
        counselor_profile = request.user.counselor_profile
    except:
        messages.error(request, 'Only counselors can access this page.')
        return redirect('accounts:home')
    
    sessions = Session.objects.all().order_by('-created_at')
    
    # Filter options
    status_filter = request.GET.get('status')
    if status_filter:
        sessions = sessions.filter(status=status_filter)
    
    assigned_filter = request.GET.get('assigned')
    if assigned_filter == 'me':
        sessions = sessions.filter(counselor=counselor_profile)
    elif assigned_filter == 'unassigned':
        sessions = sessions.filter(counselor__isnull=True)
    
    paginator = Paginator(sessions, 15)
    page_number = request.GET.get('page')
    sessions_page = paginator.get_page(page_number)
    
    context = {
        'sessions': sessions_page,
        'status_filter': status_filter,
        'assigned_filter': assigned_filter
    }
    return render(request, 'cases/manage_sessions.html', context)


@session_login_required
def approve_session(request, session_id):
    """Counselor approves or declines a session"""
    try:
        counselor_profile = request.user.counselor_profile
    except:
        messages.error(request, 'Only counselors can approve sessions.')
        return redirect('accounts:home')
    
    session = get_object_or_404(Session, id=session_id)
    
    if request.method == 'POST':
        form = SessionApprovalForm(request.POST, instance=session)
        if form.is_valid():
            session = form.save(commit=False)
            session.counselor = counselor_profile
            session.save()
            
            # Create notification for student
            counselor_name = counselor_profile.user.first_name or counselor_profile.user.get_full_name() or 'Janette'
            if session.status == 'processing':
                message = f'Your session has been accepted by {counselor_name}.'
                notif_type = 'session_approved'
            elif session.status == 'cancelled':
                message = 'Your session request has been declined.'
                notif_type = 'session_declined'
            else:
                message = f'Your session status has been updated to {session.get_status_display()}.'
                notif_type = 'session_updated'
            
            create_notification(
                user=session.student.user,
                notification_type=notif_type,
                message=message,
                related_session_id=session.id
            )
            
            send_email_notification(
                recipient=session.student.user.email,
                subject='Session Update',
                message=message,
                notification_type=notif_type
            )
            
            messages.success(request, 'Session has been updated successfully!')
            return redirect('cases:manage_sessions')
    else:
        form = SessionApprovalForm(instance=session)
    
    return render(request, 'cases/approve_session.html', {'form': form, 'session': session})


@session_login_required
def get_counselor_calendar_sessions(request):
    """Return approved counselor sessions for calendar (AJAX)."""
    user, role = get_current_user_from_session(request)
    if role != 'counselor':
        return JsonResponse({'dates': []})

    try:
        counselor_profile = user.counselor_profile
    except Exception:
        return JsonResponse({'dates': []})

    sessions = Session.objects.filter(
        counselor=counselor_profile,
        scheduled_date__isnull=False
    ).exclude(status='cancelled').order_by('-scheduled_date')

    date_list = [s.scheduled_date.strftime('%Y-%m-%d') for s in sessions]
    return JsonResponse({'dates': date_list})


@session_login_required
def get_student_calendar_sessions(request):
    """Return approved student sessions for calendar (AJAX)."""
    user, role = get_current_user_from_session(request)
    if role != 'student':
        return JsonResponse({'dates': []})

    try:
        student_profile = user.student_profile
    except Exception:
        return JsonResponse({'dates': []})

    sessions = Session.objects.filter(
        student=student_profile,
        scheduled_date__isnull=False
    ).exclude(status='cancelled').order_by('-scheduled_date')

    date_list = [s.scheduled_date.strftime('%Y-%m-%d') for s in sessions]
    return JsonResponse({'dates': date_list})


@session_login_required
def update_session(request, session_id):
    """Update session status and notes"""
    try:
        counselor_profile = request.user.counselor_profile
    except:
        messages.error(request, 'Only counselors can update sessions.')
        return redirect('accounts:home')
    
    session = get_object_or_404(Session, id=session_id)
    
    if request.method == 'POST':
        form = SessionUpdateForm(request.POST, instance=session)
        if form.is_valid():
            form.save()
            
            # Notify student
            create_notification(
                user=session.student.user,
                notification_type='session_updated',
                message=f'Your session has been updated to {session.get_status_display()}.',
                related_session_id=session.id
            )
            
            messages.success(request, 'Session updated successfully!')
            return redirect('cases:session_detail', session_id=session.id)
    else:
        form = SessionUpdateForm(instance=session)
    
    return render(request, 'cases/update_session.html', {'form': form, 'session': session})


# Case Management Views
@session_login_required
def case_list(request):
    """List all cases (counselor only)"""
    try:
        counselor_profile = request.user.counselor_profile
    except:
        messages.error(request, 'Only counselors can access this page.')
        return redirect('accounts:home')
    
    cases = Case.objects.all().order_by('-created_at')
    
    # Filters
    case_type = request.GET.get('case_type')
    if case_type:
        cases = cases.filter(case_type=case_type)
    
    status = request.GET.get('status')
    if status:
        cases = cases.filter(status=status)
    
    priority = request.GET.get('priority')
    if priority:
        cases = cases.filter(priority=priority)
    
    paginator = Paginator(cases, 15)
    page_number = request.GET.get('page')
    cases_page = paginator.get_page(page_number)
    
    context = {
        'cases': cases_page,
        'case_type': case_type,
        'status': status,
        'priority': priority
    }
    return render(request, 'cases/case_list.html', context)


@session_login_required
def case_detail(request, case_id):
    """View case details"""
    try:
        counselor_profile = request.user.counselor_profile
    except:
        messages.error(request, 'Only counselors can access this page.')
        return redirect('accounts:home')
    
    case = get_object_or_404(Case, id=case_id)
    return render(request, 'cases/case_detail.html', {'case': case})


@session_login_required
def create_case(request):
    """Create a new case"""
    try:
        counselor_profile = request.user.counselor_profile
    except:
        messages.error(request, 'Only counselors can create cases.')
        return redirect('accounts:home')
    
    if request.method == 'POST':
        form = CaseCreateForm(request.POST)
        if form.is_valid():
            case = form.save(commit=False)
            case.save()
            
            # Notify student
            create_notification(
                user=case.student.user,
                notification_type='case_created',
                message=f'A new {case.get_case_type_display()} case has been created for you.',
                related_case_id=case.id
            )
            
            messages.success(request, 'Case created successfully!')
            return redirect('cases:case_detail', case_id=case.id)
    else:
        form = CaseCreateForm()
    
    return render(request, 'cases/create_case.html', {'form': form})


@session_login_required
def update_case(request, case_id):
    """Update a case"""
    try:
        counselor_profile = request.user.counselor_profile
    except:
        messages.error(request, 'Only counselors can update cases.')
        return redirect('accounts:home')
    
    case = get_object_or_404(Case, id=case_id)
    
    if request.method == 'POST':
        form = CaseUpdateForm(request.POST, instance=case)
        if form.is_valid():
            form.save()
            
            # Notify student
            create_notification(
                user=case.student.user,
                notification_type='case_updated',
                message=f'Your {case.get_case_type_display()} case has been updated.',
                related_case_id=case.id
            )
            
            messages.success(request, 'Case updated successfully!')
            return redirect('cases:case_detail', case_id=case.id)
    else:
        form = CaseUpdateForm(instance=case)
    
    return render(request, 'cases/update_case.html', {'form': form, 'case': case})


# Student Evaluation Views
@session_login_required
def evaluation_list(request):
    """List all student evaluations"""
    try:
        counselor_profile = request.user.counselor_profile
    except:
        messages.error(request, 'Only counselors can access this page.')
        return redirect('accounts:home')
    
    evaluations = StudentEvaluation.objects.all().order_by('-created_at')
    
    paginator = Paginator(evaluations, 15)
    page_number = request.GET.get('page')
    evaluations_page = paginator.get_page(page_number)
    
    return render(request, 'cases/evaluation_list.html', {'evaluations': evaluations_page})


@session_login_required
def create_evaluation(request):
    """Create a student evaluation"""
    try:
        counselor_profile = request.user.counselor_profile
    except:
        messages.error(request, 'Only counselors can create evaluations.')
        return redirect('accounts:home')
    
    if request.method == 'POST':
        form = StudentEvaluationForm(request.POST)
        if form.is_valid():
            evaluation = form.save(commit=False)
            evaluation.counselor = counselor_profile
            evaluation.save()
            
            # Notify student
            create_notification(
                user=evaluation.student.user,
                notification_type='evaluation_created',
                message='A disciplinary evaluation has been created for you.'
            )
            
            messages.success(request, 'Evaluation created successfully!')
            return redirect('cases:evaluation_list')
    else:
        form = StudentEvaluationForm()
    
    return render(request, 'cases/create_evaluation.html', {'form': form})


@session_login_required
def evaluation_detail(request, evaluation_id):
    """View evaluation details"""
    try:
        counselor_profile = request.user.counselor_profile
    except:
        messages.error(request, 'Only counselors can access this page.')
        return redirect('accounts:home')
    
    evaluation = get_object_or_404(StudentEvaluation, id=evaluation_id)
    return render(request, 'cases/evaluation_detail.html', {'evaluation': evaluation})
