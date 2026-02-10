from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from accounts.models import StudentProfile, CounselorProfile
import re


class StudentSignupStep1Form(forms.Form):
    """Step 1: Account Creation"""
    cvsu_email = forms.EmailField(
        label='CVSU Email Address',
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'bc.firstname.lastname@cvsu.edu.ph',
            'required': True
        })
    )
    student_number = forms.CharField(
        label='Student Number',
        max_length=20,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your student number',
            'required': True
        })
    )
    password = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Create a strong password',
            'required': True
        })
    )
    confirm_password = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirm your password',
            'required': True
        })
    )

    def clean_cvsu_email(self):
        email = self.cleaned_data.get('cvsu_email')
        pattern = r'^bc\.[a-zA-Z]+\.[a-zA-Z]+@cvsu\.edu\.ph$'
        if not re.match(pattern, email):
            raise forms.ValidationError('Email must follow format: bc.firstname.lastname@cvsu.edu.ph')
        if User.objects.filter(username=email).exists():
            raise forms.ValidationError('This email is already registered.')
        return email

    def clean_student_number(self):
        student_number = self.cleaned_data.get('student_number')
        if StudentProfile.objects.filter(student_number=student_number).exists():
            raise forms.ValidationError('This student number is already registered.')
        return student_number

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password and confirm_password:
            if password != confirm_password:
                raise forms.ValidationError('Passwords do not match.')
            if len(password) < 8:
                raise forms.ValidationError('Password must be at least 8 characters long.')

        return cleaned_data


class StudentSignupStep2Form(forms.Form):
    """Step 2: Identity Verification"""
    DOCUMENT_CHOICES = [
        ('student_id', 'Physical Student ID'),
        ('certificate', 'Certificate of Registration'),
    ]

    document_type = forms.ChoiceField(
        label='Choose Document to Upload',
        choices=DOCUMENT_CHOICES,
        widget=forms.RadioSelect(attrs={
            'class': 'form-check-input'
        })
    )
    id_file = forms.FileField(
        label='Upload Document (JPG, PNG, PDF - Max 5MB)',
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': '.jpg,.jpeg,.png,.pdf'
        })
    )

    def clean_id_file(self):
        file = self.cleaned_data.get('id_file')
        if file:
            if file.size > 5 * 1024 * 1024:  # 5MB
                raise forms.ValidationError('File size must not exceed 5MB.')
            if not file.name.lower().endswith(('.jpg', '.jpeg', '.png', '.pdf')):
                raise forms.ValidationError('Only JPG, PNG, and PDF files are allowed.')
        return file


class StudentSignupStep3Form(forms.Form):
    """Step 3: Account Setup & OTP Verification"""
    full_name = forms.CharField(
        label='Full Name',
        max_length=255,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your full name',
            'required': True
        })
    )
    main_email = forms.EmailField(
        label='Main Gmail Account',
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'your.email@gmail.com',
            'required': True
        })
    )
    course = forms.CharField(
        label='Course',
        max_length=255,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your course/program'
        })
    )
    year_level = forms.CharField(
        label='Year Level',
        max_length=50,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '1st Year, 2nd Year, etc.'
        })
    )
    otp_code = forms.CharField(
        label='OTP Code',
        max_length=6,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter 6-digit code',
            'maxlength': '6',
            'pattern': '[0-9]{6}',
            'required': True
        })
    )

    def clean_otp_code(self):
        otp = self.cleaned_data.get('otp_code')
        if otp and not otp.isdigit() or len(otp) != 6:
            raise forms.ValidationError('OTP must be a 6-digit number.')
        return otp


class CounselorSignupForm(forms.Form):
    """Counselor Registration"""
    full_name = forms.CharField(
        label='Full Name',
        max_length=255,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your full name',
            'required': True
        })
    )
    email = forms.EmailField(
        label='Email Address',
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'your.email@cvsu.edu.ph',
            'required': True
        })
    )
    employee_id = forms.CharField(
        label='Employee ID (Optional)',
        max_length=50,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Employee ID'
        })
    )
    password = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Create a strong password',
            'required': True
        })
    )
    confirm_password = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirm your password',
            'required': True
        })
    )

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(username=email).exists():
            raise forms.ValidationError('This email is already registered.')
        return email

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password and confirm_password:
            if password != confirm_password:
                raise forms.ValidationError('Passwords do not match.')
            if len(password) < 8:
                raise forms.ValidationError('Password must be at least 8 characters long.')

        return cleaned_data


class LoginForm(forms.Form):
    """Login Form"""
    username = forms.CharField(
        label='Email or Username',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your email or username',
            'required': True
        })
    )
    password = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your password',
            'required': True
        })
    )
    remember_me = forms.BooleanField(
        label='Remember Me',
        required=False,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input'
        })
    )
