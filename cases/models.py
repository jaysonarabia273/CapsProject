from django.db import models
from django.contrib.auth.models import User
from accounts.models import StudentProfile, CounselorProfile, ProfessorProfile


class Session(models.Model):
    SESSION_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('in_progress', 'In Progress'),
        ('finished', 'Finished'),
        ('cancelled', 'Cancelled'),
    ]
    
    REASON_CHOICES = [
        ('academic', 'Academic Concerns'),
        ('personal', 'Personal/Emotional Issues'),
        ('career', 'Career Guidance'),
        ('family', 'Family Problems'),
        ('peer', 'Peer Relationships'),
        ('mental_health', 'Mental Health Support'),
        ('disciplinary', 'Disciplinary/Offense Related'),
        ('other', 'Other'),
    ]
    
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='sessions')
    counselor = models.ForeignKey(CounselorProfile, on_delete=models.SET_NULL, null=True, blank=True, related_name='sessions')
    reason = models.CharField(max_length=50, choices=REASON_CHOICES)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=SESSION_STATUS_CHOICES, default='pending')
    scheduled_date = models.DateField(null=True, blank=True)
    scheduled_time = models.TimeField(null=True, blank=True)
    counselor_notes = models.TextField(null=True, blank=True)
    session_notes = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Session - {self.student.full_name} ({self.get_reason_display()})"
    
    class Meta:
        ordering = ['-created_at']


class StudentEvaluation(models.Model):
    OFFENSE_CHOICES = [
        ('disorderly', 'Disorderly Conduct'),
        ('academic_dishonesty', 'Academic Dishonesty'),
        ('dress_code', 'Violation of Dress Code'),
        ('tardiness', 'Tardiness/Absences'),
        ('disrespect', 'Disrespect to Faculty/Staff'),
        ('physical_altercation', 'Physical Altercation'),
        ('vandalism', 'Vandalism'),
        ('substance_abuse', 'Substance Abuse'),
        ('bullying', 'Bullying/Harassment'),
        ('other', 'Other'),
    ]
    
    HEARING_FREQUENCY_CHOICES = [
        (1, '1st Hearing'),
        (2, '2nd Hearing'),
        (3, '3rd Hearing'),
        (4, '4th Hearing (final)'),
    ]
    
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='evaluations')
    counselor = models.ForeignKey(CounselorProfile, on_delete=models.SET_NULL, null=True, blank=True, related_name='evaluations')
    reported_by = models.ForeignKey(ProfessorProfile, on_delete=models.SET_NULL, null=True, blank=True)
    evaluation_date = models.DateField()
    offense_type = models.CharField(max_length=50, choices=OFFENSE_CHOICES)
    hearing_frequency = models.IntegerField(choices=HEARING_FREQUENCY_CHOICES, default=1)
    hearing_progress = models.IntegerField(choices=HEARING_FREQUENCY_CHOICES, default=1)
    detailed_assessment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Evaluation - {self.student.full_name} ({self.get_offense_type_display()})"
    
    class Meta:
        ordering = ['-created_at']


class Case(models.Model):
    CASE_TYPE_CHOICES = [
        ('counseling', 'Counseling'),
        ('offense', 'Offense'),
    ]
    
    CASE_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('ongoing', 'Ongoing'),
        ('resolved', 'Resolved'),
    ]
    
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='cases')
    case_type = models.CharField(max_length=20, choices=CASE_TYPE_CHOICES)
    reference_id = models.CharField(max_length=50, null=True, blank=True)  # Links to Session or Evaluation ID
    status = models.CharField(max_length=20, choices=CASE_STATUS_CHOICES, default='pending')
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='medium')
    opened_date = models.DateField(auto_now_add=True)
    closed_date = models.DateField(null=True, blank=True)
    notes = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.get_case_type_display()} Case - {self.student.full_name}"
    
    class Meta:
        ordering = ['-created_at']


class ProfessorReport(models.Model):
    REPORT_STATUS_CHOICES = [
        ('pending', 'Pending Review'),
        ('investigation', 'Under Investigation'),
        ('hearing', 'Hearing Scheduled'),
        ('resolved', 'Resolved'),
    ]
    
    ACTION_REQUESTED_CHOICES = [
        ('counseling', 'Counseling'),
        ('disciplinary', 'Disciplinary Action'),
        ('both', 'Both'),
    ]
    
    OFFENSE_CHOICES = [
        ('disorderly', 'Disorderly Conduct'),
        ('academic_dishonesty', 'Academic Dishonesty'),
        ('dress_code', 'Violation of Dress Code'),
        ('tardiness', 'Tardiness/Absences'),
        ('disrespect', 'Disrespect to Faculty/Staff'),
        ('physical_altercation', 'Physical Altercation'),
        ('vandalism', 'Vandalism'),
        ('substance_abuse', 'Substance Abuse'),
        ('bullying', 'Bullying/Harassment'),
        ('other', 'Other'),
    ]
    
    professor = models.ForeignKey(ProfessorProfile, on_delete=models.CASCADE, related_name='reports')
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='professor_reports')
    incident_date = models.DateField()
    incident_time = models.TimeField()
    location = models.CharField(max_length=255)
    offense_type = models.CharField(max_length=50, choices=OFFENSE_CHOICES)
    description = models.TextField()
    witnesses = models.CharField(max_length=255, null=True, blank=True)
    evidence_file = models.FileField(upload_to='professor_reports/', null=True, blank=True)
    action_requested = models.CharField(max_length=20, choices=ACTION_REQUESTED_CHOICES)
    status = models.CharField(max_length=20, choices=REPORT_STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Report - {self.student.full_name} ({self.get_offense_type_display()})"
    
    class Meta:
        ordering = ['-created_at']
