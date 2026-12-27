PRINT_MANAGER_GROUP = "Druckverantwortliche"


def can_manage_prints(user):
    return user.is_authenticated and (
        user.is_superuser or user.groups.filter(name=PRINT_MANAGER_GROUP).exists()
    )
