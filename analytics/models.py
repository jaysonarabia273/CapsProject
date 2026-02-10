from django.db import models
from accounts.models import CounselorProfile


class AnalyticsReport(models.Model):
    REPORT_TYPE_CHOICES = [
        ('session', 'Session Analytics'),
        ('case', 'Case Analytics'),
        ('offense', 'Offense Analytics'),
        ('engagement', 'Student Engagement'),
        ('comprehensive', 'Comprehensive Report'),
    ]
    
    generated_by = models.ForeignKey(CounselorProfile, on_delete=models.SET_NULL, null=True, blank=True)
    report_type = models.CharField(max_length=50, choices=REPORT_TYPE_CHOICES)
    date_range_start = models.DateField()
    date_range_end = models.DateField()
    file_path = models.FileField(upload_to='analytics_reports/', null=True, blank=True)
    total_sessions = models.IntegerField(default=0)
    total_cases = models.IntegerField(default=0)
    total_offenses = models.IntegerField(default=0)
    completion_rate = models.FloatField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.get_report_type_display()} - {self.date_range_start} to {self.date_range_end}"
    
    class Meta:
        ordering = ['-created_at']
