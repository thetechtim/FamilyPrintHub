from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase


class SetupAdminTests(TestCase):
    @patch("accounts.management.commands.setup_admin.call_command")
    def test_creates_admin_when_missing(self, create_admin):
        call_command("setup_admin")
        create_admin.assert_called_once_with("createsuperuser")

    @patch("accounts.management.commands.setup_admin.call_command")
    def test_keeps_existing_active_admin(self, create_admin):
        get_user_model().objects.create_superuser(username="admin", password="Testpasswort!42")
        call_command("setup_admin")
        create_admin.assert_not_called()

    @patch("accounts.management.commands.setup_admin.call_command")
    def test_inactive_admin_does_not_block_setup(self, create_admin):
        get_user_model().objects.create_superuser(username="admin", password="Testpasswort!42", is_active=False)
        call_command("setup_admin")
        create_admin.assert_called_once_with("createsuperuser")
