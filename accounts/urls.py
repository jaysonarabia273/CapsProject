from django.urls import path
from accounts import views

app_name = 'accounts'

urlpatterns = [
    # Role Selection
    path('', views.role_selection, name='role_selection'),
    
    # Student URLs
    path('student/signup/step1/', views.student_signup_step1, name='student_signup_step1'),
    path('student/signup/step2/', views.student_signup_step2, name='student_signup_step2'),
    path('student/signup/step3/', views.student_signup_step3, name='student_signup_step3'),
    path('student/login/', views.student_login, name='student_login'),
    path('student/dashboard/', views.student_dashboard, name='student_dashboard'),
    
    # Counselor URLs
    path('counselor/signup/', views.counselor_signup, name='counselor_signup'),
    path('counselor/login/', views.counselor_login, name='counselor_login'),
    path('counselor/dashboard/', views.counselor_dashboard, name='counselor_dashboard'),
    
    # Shared URLs
    path('home/', views.home, name='home'),
    path('logout/', views.logout_view, name='logout'),
]
