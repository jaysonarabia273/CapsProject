from django.core.mail import send_mail
from django.conf import settings
from .models import Notification, EmailLog


def create_notification(user, notification_type, message, related_session_id=None, related_case_id=None):
    """Create an in-app notification for a user"""
    notification = Notification.objects.create(
        user=user,
        notification_type=notification_type,
        message=message,
        related_session_id=related_session_id,
        related_case_id=related_case_id
    )
    return notification


def send_email_notification(recipient, subject, message, notification_type='general'):
    """Send email notification and log it"""
    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[recipient],
            fail_silently=False,
        )
        
        # Log the email
        EmailLog.objects.create(
            recipient=recipient,
            subject=subject,
            message=message,
            email_type=notification_type,
            status='sent'
        )
        return True
    except Exception as e:
        # Log failed email
        EmailLog.objects.create(
            recipient=recipient,
            subject=subject,
            message=message,
            email_type=notification_type,
            status='failed'
        )
        print(f"Failed to send email: {str(e)}")
        return False


def get_unread_count(user):
    """Get count of unread notifications for a user"""
    return Notification.objects.filter(user=user, read_status=False).count()


def mark_notification_read(notification_id):
    """Mark a notification as read"""
    try:
        notification = Notification.objects.get(id=notification_id)
        notification.read_status = True
        notification.save()
        return True
    except Notification.DoesNotExist:
        return False


def mark_all_read(user):
    """Mark all notifications as read for a user"""
    Notification.objects.filter(user=user, read_status=False).update(read_status=True)
    return True
