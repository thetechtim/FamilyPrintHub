from .access import has_app_access


def family_context(request):
    return {"app_access": has_app_access(request)}
