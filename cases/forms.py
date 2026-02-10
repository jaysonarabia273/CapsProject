from django import forms
from .models import Session, Case, StudentEvaluation, ProfessorReport
from django.core.exceptions import ValidationError
from datetime import datetime, timedelta

class SessionRequestForm(forms.ModelForm):
    """Form for students to request counseling sessions"""
    
    class Meta:
        model = Session
        fields = ['reason', 'description']
        widgets = {
            'reason': forms.Select(attrs={
                'class': 'form-select'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Please describe your concern in detail...'
            })
        }


class SessionApprovalForm(forms.ModelForm):
    """Form for counselors to approve/decline sessions"""
    
    scheduled_date = forms.DateField(
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control'
        }),
        required=False
    )
    
    scheduled_time = forms.TimeField(
        widget=forms.TimeInput(attrs={
            'type': 'time',
            'class': 'form-control'
        }),
        required=False
    )
    
    class Meta:
        model = Session
        fields = ['status', 'scheduled_date', 'scheduled_time', 'counselor_notes']
        widgets = {
            'status': forms.Select(attrs={
                'class': 'form-select'
            }),
            'counselor_notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Add notes for the student...'
            })
        }
        
    def clean(self):
        cleaned_data = super().clean()
        status = cleaned_data.get('status')
        scheduled_date = cleaned_data.get('scheduled_date')
        scheduled_time = cleaned_data.get('scheduled_time')
        
        if status == 'processing':
            if not scheduled_date or not scheduled_time:
                raise ValidationError('Scheduled date and time are required when approving a session')
                
        return cleaned_data


class SessionUpdateForm(forms.ModelForm):
    """Form for updating session status and notes"""
    
    class Meta:
        model = Session
        fields = ['status', 'counselor_notes', 'session_notes']
        widgets = {
            'status': forms.Select(attrs={
                'class': 'form-select'
            }),
            'counselor_notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
            'session_notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Summary of the session...'
            })
        }


class CaseCreateForm(forms.ModelForm):
    """Form for creating new cases"""
    
    class Meta:
        model = Case
        fields = ['student', 'case_type', 'reference_id', 'priority', 'notes']
        widgets = {
            'student': forms.Select(attrs={
                'class': 'form-select'
            }),
            'case_type': forms.Select(attrs={
                'class': 'form-select'
            }),
            'reference_id': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Reference ID (optional)'
            }),
            'priority': forms.Select(attrs={
                'class': 'form-select'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Case notes and details...'
            })
        }


class CaseUpdateForm(forms.ModelForm):
    """Form for updating case status and notes"""
    
    class Meta:
        model = Case
        fields = ['status', 'priority', 'notes', 'closed_date']
        widgets = {
            'status': forms.Select(attrs={
                'class': 'form-select'
            }),
            'priority': forms.Select(attrs={
                'class': 'form-select'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4
            }),
            'closed_date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control'
            })
        }


class StudentEvaluationForm(forms.ModelForm):
    """Form for creating student disciplinary evaluations"""
    
    evaluation_date = forms.DateField(
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control'
        })
    )
    
    class Meta:
        model = StudentEvaluation
        fields = [
            'student', 'offense_type', 'evaluation_date',
            'hearing_frequency', 'hearing_progress', 'detailed_assessment'
        ]
        widgets = {
            'student': forms.Select(attrs={
                'class': 'form-select'
            }),
            'offense_type': forms.Select(attrs={
                'class': 'form-select'
            }),
            'hearing_frequency': forms.Select(attrs={
                'class': 'form-select'
            }),
            'hearing_progress': forms.Select(attrs={
                'class': 'form-select'
            }),
            'detailed_assessment': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 6,
                'placeholder': 'Detailed assessment of the situation...'
            })
        }


class ProfessorReportForm(forms.ModelForm):
    """Form for professors to report student incidents - Placeholder for future development"""
    
    class Meta:
        model = ProfessorReport
        fields = ['student', 'status']
        widgets = {
            'student': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'})
        }

