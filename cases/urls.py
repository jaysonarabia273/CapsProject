from django.urls import path
from . import views

app_name = 'cases'

urlpatterns = [
    # Session URLs - Student
    path('sessions/request/', views.request_session, name='request_session'),
    path('sessions/my/', views.my_sessions, name='my_sessions'),
    path('sessions/<int:session_id>/', views.session_detail, name='session_detail'),
    
    # Session URLs - Counselor
    path('sessions/manage/', views.manage_sessions, name='manage_sessions'),
    path('sessions/<int:session_id>/approve/', views.approve_session, name='approve_session'),
    path('sessions/<int:session_id>/update/', views.update_session, name='update_session'),
    path('api/counselor-calendar/', views.get_counselor_calendar_sessions, name='counselor_calendar_sessions'),
    path('api/student-calendar/', views.get_student_calendar_sessions, name='student_calendar_sessions'),
    
    # Case URLs
    path('cases/', views.case_list, name='case_list'),
    path('cases/<int:case_id>/', views.case_detail, name='case_detail'),
    path('cases/create/', views.create_case, name='create_case'),
    path('cases/<int:case_id>/update/', views.update_case, name='update_case'),
    
    # Evaluation URLs
    path('evaluations/', views.evaluation_list, name='evaluation_list'),
    path('evaluations/create/', views.create_evaluation, name='create_evaluation'),
    path('evaluations/<int:evaluation_id>/', views.evaluation_detail, name='evaluation_detail'),
]
