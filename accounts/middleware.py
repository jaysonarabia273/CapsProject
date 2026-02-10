from django.contrib.auth.models import AnonymousUser
from accounts.views import get_current_user_from_session


class SessionRoleAuthMiddleware:
    """
    Populate request.user from session role keys for all requests.
    Ensures templates and views see the correct user without relying on Django auth login.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path or ""
        preferred_role = None

        role_param = request.GET.get('role')
        if role_param in ('student', 'counselor'):
            request.session['active_role'] = role_param
            request.session.modified = True

        active_role = request.session.get('active_role')

        if path.startswith('/auth/counselor/'):
            preferred_role = 'counselor'
        elif path.startswith('/auth/student/'):
            preferred_role = 'student'
        elif active_role in ('student', 'counselor'):
            preferred_role = active_role

        if preferred_role == 'counselor' and request.session.get('counselor_is_authenticated'):
            try:
                from django.contrib.auth.models import User
                user = User.objects.get(id=request.session.get('counselor_user_id'))
                role = 'counselor'
            except Exception:
                user, role = get_current_user_from_session(request)
        elif preferred_role == 'student' and request.session.get('student_is_authenticated'):
            try:
                from django.contrib.auth.models import User
                user = User.objects.get(id=request.session.get('student_user_id'))
                role = 'student'
            except Exception:
                user, role = get_current_user_from_session(request)
        else:
            user, role = get_current_user_from_session(request)
        if user:
            request.user = user
            request.session_role = role
        else:
            request.user = AnonymousUser()
        return self.get_response(request)
