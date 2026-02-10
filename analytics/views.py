from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.utils import timezone
from reportlab.pdfgen import canvas
from cases.models import Session, Case, StudentEvaluation
from accounts.models import StudentProfile

@login_required
def analytics_dashboard(request):
    return render(request, 'analytics/dashboard.html')

@login_required
def generate_report(request):
    # Generate a simple PDF report
    now = timezone.now()
    total_sessions = Session.objects.count()
    pending_sessions = Session.objects.filter(status='pending').count()
    completed_sessions = Session.objects.filter(status='finished').count()
    cancelled_sessions = Session.objects.filter(status='cancelled').count()

    total_cases = Case.objects.count()
    open_cases = Case.objects.filter(status__in=['open', 'in_progress']).count()
    resolved_cases = Case.objects.filter(status='resolved').count()

    total_evaluations = StudentEvaluation.objects.count()
    total_students = StudentProfile.objects.count()

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="analytics_report.pdf"'

    p = canvas.Canvas(response)
    y = 800
    p.setFont("Helvetica-Bold", 16)
    p.drawString(50, y, "CVSU Guidance Office - Analytics Report")
    y -= 25
    p.setFont("Helvetica", 10)
    p.drawString(50, y, f"Generated: {now.strftime('%Y-%m-%d %H:%M')}")
    y -= 30

    p.setFont("Helvetica-Bold", 12)
    p.drawString(50, y, "Session Statistics")
    y -= 18
    p.setFont("Helvetica", 10)
    p.drawString(60, y, f"Total Sessions: {total_sessions}")
    y -= 15
    p.drawString(60, y, f"Pending: {pending_sessions}")
    y -= 15
    p.drawString(60, y, f"Completed: {completed_sessions}")
    y -= 15
    p.drawString(60, y, f"Cancelled: {cancelled_sessions}")
    y -= 25

    p.setFont("Helvetica-Bold", 12)
    p.drawString(50, y, "Case Statistics")
    y -= 18
    p.setFont("Helvetica", 10)
    p.drawString(60, y, f"Total Cases: {total_cases}")
    y -= 15
    p.drawString(60, y, f"Open/In Progress: {open_cases}")
    y -= 15
    p.drawString(60, y, f"Resolved: {resolved_cases}")
    y -= 25

    p.setFont("Helvetica-Bold", 12)
    p.drawString(50, y, "Evaluations & Students")
    y -= 18
    p.setFont("Helvetica", 10)
    p.drawString(60, y, f"Total Evaluations: {total_evaluations}")
    y -= 15
    p.drawString(60, y, f"Total Students: {total_students}")

    p.showPage()
    p.save()

    return response
