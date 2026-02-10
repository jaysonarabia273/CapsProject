from django.db import models
from django.contrib.auth.models import User
from django.core.validators import EmailValidator
import re

class UserRole(models.Model):
    ROLE_CHOICES = [
        ('student', 'Student'),
        ('counselor', 'Counselor'),
        ('professor', 'Professor'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='role_info')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"


class StudentProfile(models.Model):
    VERIFICATION_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('verified', 'Verified'),
        ('rejected', 'Rejected'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
    student_number = models.CharField(max_length=20, unique=True)
    cvsu_email = models.EmailField(unique=True)
    main_email = models.EmailField(null=True, blank=True)
    full_name = models.CharField(max_length=255)
    course = models.CharField(max_length=255, null=True, blank=True)
    year_level = models.CharField(max_length=50, null=True, blank=True)
    profile_picture = models.ImageField(upload_to='student_profiles/', null=True, blank=True)
    id_verification_file = models.FileField(upload_to='student_verifications/', null=True, blank=True)
    verification_status = models.CharField(
        max_length=20, 
        choices=VERIFICATION_STATUS_CHOICES, 
        default='pending'
    )
    otp_code = models.CharField(max_length=6, null=True, blank=True)
    otp_expires_at = models.DateTimeField(null=True, blank=True)
    is_email_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.full_name} ({self.student_number})"
    
    @staticmethod
    def validate_cvsu_email(email):
        """Validate CVSU email format: bc.firstname.lastname@cvsu.edu.ph"""
        pattern = r'^bc\.[a-zA-Z]+\.[a-zA-Z]+@cvsu\.edu\.ph$'
        return re.match(pattern, email) is not None


class CounselorProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='counselor_profile')
    full_name = models.CharField(max_length=255)
    employee_id = models.CharField(max_length=50, null=True, blank=True, unique=True)
    email = models.EmailField()
    phone = models.CharField(max_length=20, null=True, blank=True)
    profile_picture = models.ImageField(upload_to='counselor_profiles/', null=True, blank=True)
    bio = models.TextField(null=True, blank=True)
    specialization = models.CharField(max_length=255, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.full_name


class ProfessorProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='professor_profile')
    full_name = models.CharField(max_length=255)
    employee_id = models.CharField(max_length=50, unique=True)
    department = models.CharField(max_length=255)
    email = models.EmailField()
    phone = models.CharField(max_length=20, null=True, blank=True)
    profile_picture = models.ImageField(upload_to='professor_profiles/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.full_name
