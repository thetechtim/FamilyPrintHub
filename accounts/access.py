from functools import wraps

from django.conf import settings
from django.contrib.auth.views import redirect_to_login
from django.urls import reverse
from django.utils.crypto import constant_time_compare, salted_hmac


def family_signature():
    return salted_hmac("familyprint.family-access", settings.FAMILY_CODE).hexdigest()


def has_family_access(request):
    signature = request.session.get("family_access", "")
    return bool(settings.FAMILY_CODE and signature and constant_time_compare(signature, family_signature()))


def has_app_access(request):
    return (request.user.is_authenticated and request.user.is_staff) or has_family_access(request)


def family_access_required(view):
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        if not has_app_access(request):
            return redirect_to_login(request.get_full_path(), login_url=reverse("login"))
        return view(request, *args, **kwargs)
    return wrapped
