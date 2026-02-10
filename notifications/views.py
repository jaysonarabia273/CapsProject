from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from .models import Notification
from .utils import get_unread_count, mark_notification_read, mark_all_read
from accounts.views import session_login_required, get_current_user_from_session


@session_login_required
def notification_list(request):
    """Display all notifications for the user"""
    user, _ = get_current_user_from_session(request)
    notifications = Notification.objects.filter(user=user).order_by('-created_at')
    unread_count = get_unread_count(user)
    
    return render(request, 'notifications/notification_list.html', {
        'notifications': notifications,
        'unread_count': unread_count
    })


@session_login_required
def mark_as_read(request, notification_id):
    """Mark a notification as read"""
    if request.method == 'POST':
        if mark_notification_read(notification_id):
            return JsonResponse({'success': True})
        return JsonResponse({'success': False, 'error': 'Notification not found'})
    return JsonResponse({'success': False, 'error': 'Invalid request method'})


@session_login_required
def mark_all_as_read(request):
    """Mark all notifications as read"""
    user, _ = get_current_user_from_session(request)
    if request.method == 'POST':
        mark_all_read(user)
        return JsonResponse({'success': True})
    return JsonResponse({'success': False, 'error': 'Invalid request method'})


@session_login_required
def get_notifications(request):
    """Get notifications for dropdown (AJAX)"""
    user, _ = get_current_user_from_session(request)
    notifications = Notification.objects.filter(user=user).order_by('-created_at')[:5]
    unread_count = get_unread_count(user)
    
    notification_data = [{
        'id': n.id,
        'type': n.notification_type,
        'message': n.message,
        'is_read': n.read_status,
        'created_at': n.created_at.strftime('%Y-%m-%d %H:%M:%S')
    } for n in notifications]
    
    return JsonResponse({
        'notifications': notification_data,
        'unread_count': unread_count
    })


@session_login_required
def get_session_requests(request):
    """Get latest session request notifications for counselors (AJAX)."""
    user, role = get_current_user_from_session(request)
    if role != 'counselor':
        return JsonResponse({'notifications': [], 'unread_count': 0})

    notifications = Notification.objects.filter(
        user=user,
        notification_type='session_request',
        read_status=False
    ).order_by('-created_at')[:5]

    notification_data = [{
        'id': n.id,
        'message': n.message,
        'related_session_id': n.related_session_id,
        'created_at': n.created_at.strftime('%Y-%m-%d %H:%M:%S')
    } for n in notifications]

    return JsonResponse({
        'notifications': notification_data,
        'unread_count': notifications.count()
    })
