from django.db import models
from django.contrib.auth.models import User


class Notification(models.Model):
    NOTIFICATION_TYPE_CHOICES = [
        ('session_request', 'Session Request'),
        ('session_approved', 'Session Approved'),
        ('status_changed', 'Status Changed'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('rescheduled', 'Rescheduled'),
        ('notes_added', 'Notes Added'),
        ('reminder', 'Reminder'),
        ('report_submitted', 'Report Submitted'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    message = models.TextField()
    notification_type = models.CharField(max_length=50, choices=NOTIFICATION_TYPE_CHOICES)
    read_status = models.BooleanField(default=False)
    related_session_id = models.IntegerField(null=True, blank=True)
    related_case_id = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Notification for {self.user.username} - {self.get_notification_type_display()}"
    
    class Meta:
        ordering = ['-created_at']


class EmailLog(models.Model):
    recipient = models.EmailField()
    subject = models.CharField(max_length=255)
    message = models.TextField()
    email_type = models.CharField(max_length=50)  # otp, approval, status_update, etc.
    sent_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, default='sent')  # sent, failed
    
    def __str__(self):
        return f"Email to {self.recipient} - {self.email_type}"
    
    class Meta:
        ordering = ['-sent_at']
