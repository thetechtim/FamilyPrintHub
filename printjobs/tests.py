from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase, override_settings
from django.urls import reverse

from accounts.roles import PRINT_MANAGER_GROUP
from .models import CommunityNotice, PrintJob


@override_settings(FAMILY_CODE="familientest", PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class FamilyWorkflowTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        cls.member = User.objects.create_user(username="anna", password="Testpasswort!42")
        cls.other = User.objects.create_user(username="ben", password="Testpasswort!42")
        cls.manager = User.objects.create_user(username="drucker", password="Testpasswort!42", is_staff=True)
        cls.manager.groups.add(Group.objects.get(name=PRINT_MANAGER_GROUP))
        cls.admin = User.objects.create_superuser(username="admin", password="Testpasswort!42")
        cls.job = PrintJob.objects.create(title="Stifthalter", requester=cls.member, model_url="https://makerworld.com/en/models/123")
        cls.other_job = PrintJob.objects.create(title="Schale", requester=cls.other, quantity=2)

    def enter_family(self):
        response = self.client.post(reverse("login"), {"family_code": "familientest"})
        self.assertRedirects(response, reverse("printjobs:list"))

    def test_community_notice_is_editable_only_by_admin(self):
        url = reverse("printjobs:notice_edit")
        self.enter_family()
        self.assertEqual(self.client.post(url, {"message": "Hallo"}).status_code, 403)
        self.assertNotContains(self.client.get(reverse("printjobs:list")), "Information für die Familie bearbeiten")
        self.client.force_login(self.manager)
        self.assertEqual(self.client.post(url, {"message": "Hallo"}).status_code, 403)
        self.client.force_login(self.admin)
        self.assertContains(self.client.get(reverse("printjobs:list")), "Information für die Familie bearbeiten")
        self.assertRedirects(self.client.post(url, {"message": "Druckpause am Sonntag"}), reverse("printjobs:list"))
        self.assertEqual(CommunityNotice.objects.count(), 1)
        self.client.logout()
        self.enter_family()
        self.assertContains(self.client.get(reverse("printjobs:list")), "Druckpause am Sonntag")
        self.client.force_login(self.admin)
        self.client.post(url, {"message": ""})
        self.assertNotContains(self.client.get(reverse("printjobs:list")), "Druckpause am Sonntag")

    def test_family_code_opens_list_without_creating_account(self):
        self.assertEqual(self.client.get(reverse("printjobs:list")).status_code, 302)
        users_before = get_user_model().objects.count()
        self.enter_family()
        response = self.client.get(reverse("printjobs:list"))
        self.assertContains(response, "Stifthalter")
        self.assertContains(response, "Schale")
        self.assertContains(response, "MakerWorld öffnen")
        self.assertContains(response, 'href="https://makerworld.com/en/search/models"')
        self.assertEqual(get_user_model().objects.count(), users_before)
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertRedirects(self.client.post(reverse("logout")), reverse("login"))
        self.assertEqual(self.client.get(reverse("printjobs:list")).status_code, 302)

    def test_wrong_unconfigured_or_changed_code(self):
        response = self.client.post(reverse("login"), {"family_code": "falsch"})
        self.assertIn("family_code", response.context["form"].errors)
        with override_settings(FAMILY_CODE=""):
            response = self.client.post(reverse("login"), {"family_code": "familientest"})
            self.assertIn("family_code", response.context["form"].errors)
        self.enter_family()
        with override_settings(FAMILY_CODE="neu"):
            self.assertEqual(self.client.get(reverse("printjobs:list")).status_code, 302)

    def test_login_returns_to_requested_page(self):
        detail = reverse("printjobs:detail", args=[self.job.pk])
        response = self.client.post(reverse("login"), {"family_code": "familientest", "next": detail})
        self.assertRedirects(response, detail)
        self.client.post(reverse("logout"))
        response = self.client.post(reverse("login"), {"family_code": "familientest", "next": "https://example.org/"})
        self.assertRedirects(response, reverse("printjobs:list"))

    def test_admin_login_and_legacy_member(self):
        self.assertEqual(self.client.post(reverse("admin_login"), {
            "username": "anna", "password": "Testpasswort!42",
        }).status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)
        self.client.force_login(self.member)
        self.assertEqual(self.client.get(reverse("printjobs:list")).status_code, 302)
        self.enter_family()
        self.assertNotIn("_auth_user_id", self.client.session)
        response = self.client.post(reverse("admin_login"), {"username": "admin", "password": "Testpasswort!42"})
        self.assertRedirects(response, reverse("printjobs:list"))
        self.assertIn("_auth_user_id", self.client.session)
        self.assertEqual(self.client.get(reverse("admin:index")).status_code, 200)

    def test_create_with_optional_name_and_link(self):
        self.enter_family()
        for title, url, name in [("Ohne Link", "", ""), ("Mit Link", "https://makerworld.com/en/models/456", "Anna")]:
            response = self.client.post(reverse("printjobs:create"), {
                "title": title, "model_url": url, "quantity": 3, "color": "Blau",
                "notes": "Für den Tisch", "requester_label": name,
            })
            job = PrintJob.objects.get(title=title)
            self.assertRedirects(response, reverse("printjobs:detail", args=[job.pk]))
            self.assertIsNone(job.requester)
            self.assertEqual(job.requester_display, name or "Familienmitglied")
            self.assertEqual(job.status, PrintJob.Status.NEW)

    def test_invalid_quantity_and_link(self):
        self.enter_family()
        for quantity in [0, -1, "abc"]:
            response = self.client.post(reverse("printjobs:create"), {"title": "Test", "quantity": quantity})
            self.assertIn("quantity", response.context["form"].errors)
        response = self.client.post(reverse("printjobs:create"), {
            "title": "Test", "quantity": 1, "model_url": "ftp://example.com/model",
        })
        self.assertIn("model_url", response.context["form"].errors)

    def test_family_can_edit_new_requests_but_not_status(self):
        self.enter_family()
        edit = reverse("printjobs:edit", args=[self.other_job.pk])
        self.assertEqual(self.client.post(edit, {"title": "Neue Schale", "quantity": 2}).status_code, 302)
        self.other_job.refresh_from_db()
        self.assertEqual(self.other_job.title, "Neue Schale")
        status = reverse("printjobs:status", args=[self.other_job.pk])
        self.assertEqual(self.client.post(status, {"status": "planned"}).status_code, 403)
        self.other_job.status = PrintJob.Status.PLANNED
        self.other_job.save()
        self.assertEqual(self.client.get(edit).status_code, 403)
        self.assertEqual(self.client.post(reverse("printjobs:delete", args=[self.other_job.pk])).status_code, 403)
        self.assertEqual(self.client.post(reverse("printjobs:delete", args=[self.job.pk])).status_code, 302)

    def test_only_admin_can_change_status(self):
        url = reverse("printjobs:status", args=[self.job.pk])
        self.client.force_login(self.manager)
        self.assertEqual(self.client.get(url).status_code, 405)
        detail = self.client.get(reverse("printjobs:detail", args=[self.job.pk]))
        self.assertNotContains(detail, "Status speichern")
        self.assertEqual(self.client.post(url, {"status": "planned"}).status_code, 403)
        self.job.refresh_from_db()
        self.assertEqual(self.job.status, PrintJob.Status.NEW)
        self.client.force_login(self.admin)
        self.assertEqual(self.client.post(url, {"status": "done"}).status_code, 400)
        for status in ["planned", "printing", "done", "new", "rejected", "new"]:
            self.assertEqual(self.client.post(url, {"status": status}).status_code, 302)
            self.job.refresh_from_db()
            self.assertEqual(self.job.status, status)
        self.assertEqual(self.client.post(url, {"status": "planned"}).status_code, 302)

    def test_search_filters_and_dashboard_counts(self):
        self.enter_family()
        response = self.client.get(reverse("printjobs:list"), {"q": "stift", "status": "new", "requester": "anna"})
        self.assertContains(response, "Stifthalter")
        self.assertNotContains(response, "Schale")
        metrics = {str(item["value"]): item["count"] for item in response.context["metrics"]}
        self.assertEqual(metrics[""], 2)
        self.assertEqual(metrics["new"], 2)
        response = self.client.get(reverse("printjobs:list"), {"requester": "ben"})
        self.assertContains(response, "Schale")
        self.assertNotContains(response, "Stifthalter")

    def test_makerworld_host_detection(self):
        self.assertTrue(self.job.is_makerworld)
        self.job.model_url = "https://makerworld.com.example.org/model"
        self.assertFalse(self.job.is_makerworld)
