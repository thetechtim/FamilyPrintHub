from django.contrib.admin.forms import AdminAuthenticationForm
from django.contrib.auth import logout
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .access import family_signature, has_app_access
from .forms import FamilyCodeForm


def family_login(request):
    if has_app_access(request):
        return redirect("printjobs:list")
    form = FamilyCodeForm(request.POST if request.method == "POST" else None)
    next_url = request.POST.get("next", request.GET.get("next", ""))
    if request.method == "POST" and form.is_valid():
        if request.user.is_authenticated:
            logout(request)
        request.session.cycle_key()
        request.session["family_access"] = family_signature()
        if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()},
                                                        require_https=request.is_secure()):
            return redirect(next_url)
        return redirect("printjobs:list")
    return render(request, "accounts/family_login.html", {"form": form, "next": next_url})


class AdminLoginView(LoginView):
    authentication_form = AdminAuthenticationForm
    template_name = "accounts/admin_login.html"

    def form_valid(self, form):
        self.request.session.pop("family_access", None)
        return super().form_valid(form)


@require_POST
def sign_out(request):
    logout(request)
    return redirect("login")
