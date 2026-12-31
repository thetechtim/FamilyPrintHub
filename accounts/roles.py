PRINT_MANAGER_GROUP = "Druckverantwortliche"


def can_manage_prints(user):
    return user.is_authenticated and (
        user.is_superuser or user.groups.filter(name=PRINT_MANAGER_GROUP).exists()
    )


def can_change_print_status(user):
    return user.is_authenticated and user.is_active and user.is_superuser
