from django.urls import path
from analytics import views

urlpatterns = [
    path('dashboard/', views.analytics_dashboard, name='analytics_dashboard'),
    path('reports/', views.generate_report, name='generate_report'),
]
