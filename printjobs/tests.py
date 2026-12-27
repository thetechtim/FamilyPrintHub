from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase, override_settings
from django.urls import reverse

from accounts.roles import PRINT_MANAGER_GROUP
from .models import PrintJob


@override_settings(FAMILY_CODE="familientest", PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class FamilyWorkflowTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        cls.member = User.objects.create_user(username="anna", password="Testpasswort!42")
        cls.other = User.objects.create_user(username="ben", password="Testpasswort!42")
        cls.manager = User.objects.create_user(username="drucker", password="Testpasswort!42")
        cls.manager.groups.add(Group.objects.get(name=PRINT_MANAGER_GROUP))
        cls.admin = User.objects.create_superuser(username="admin", password="Testpasswort!42")
        cls.job = PrintJob.objects.create(title="Stifthalter", requester=cls.member, model_url="https://makerworld.com/en/models/123")
        cls.other_job = PrintJob.objects.create(title="Schale", requester=cls.other, quantity=2)

    def test_registration_with_family_code(self):
        response = self.client.post(reverse("register"), {
            "username": "neuesmitglied", "password1": "Testpasswort!42",
            "password2": "Testpasswort!42", "family_code": "familientest",
        })
        self.assertRedirects(response, reverse("printjobs:list"))
        self.assertTrue(get_user_model().objects.filter(username="neuesmitglied").exists())
        self.assertIn("_auth_user_id", self.client.session)

    def test_registration_rejects_wrong_or_missing_configuration(self):
        data = {"username": "neuesmitglied", "password1": "Testpasswort!42",
                "password2": "Testpasswort!42", "family_code": "falsch"}
        response = self.client.post(reverse("register"), data)
        self.assertIn("family_code", response.context["form"].errors)
        with override_settings(FAMILY_CODE=""):
            data["family_code"] = "familientest"
            response = self.client.post(reverse("register"), data)
        self.assertIn("family_code", response.context["form"].errors)
        self.assertFalse(get_user_model().objects.filter(username="neuesmitglied").exists())

    def test_login_and_list_visibility(self):
        self.assertEqual(self.client.get(reverse("printjobs:list")).status_code, 302)
        response = self.client.post(reverse("login"), {"username": "anna", "password": "Testpasswort!42"})
        self.assertRedirects(response, reverse("printjobs:list"))
        response = self.client.get(reverse("printjobs:list"))
        self.assertContains(response, "Stifthalter")
        self.assertContains(response, "Schale")
        self.assertContains(response, "MakerWorld öffnen")
        self.assertEqual(self.client.get(reverse("printjobs:detail", args=[self.other_job.pk])).status_code, 200)
        self.assertRedirects(self.client.post(reverse("logout")), reverse("login"))

    def test_create_with_and_without_link(self):
        self.client.force_login(self.member)
        for title, url in [("Ohne Link", ""), ("Mit Link", "https://makerworld.com/en/models/456")]:
            response = self.client.post(reverse("printjobs:create"), {
                "title": title, "model_url": url, "quantity": 3, "color": "Blau", "notes": "Für den Tisch",
            })
            job = PrintJob.objects.get(title=title)
            self.assertRedirects(response, reverse("printjobs:detail", args=[job.pk]))
            self.assertEqual(job.requester, self.member)
            self.assertEqual(job.status, PrintJob.Status.NEW)
            self.assertEqual(job.quantity, 3)

    def test_invalid_quantity_and_link(self):
        self.client.force_login(self.member)
        for quantity in [0, -1, "abc"]:
            response = self.client.post(reverse("printjobs:create"), {"title": "Test", "quantity": quantity})
            self.assertIn("quantity", response.context["form"].errors)
        response = self.client.post(reverse("printjobs:create"), {
            "title": "Test", "quantity": 1, "model_url": "ftp://example.com/model",
        })
        self.assertIn("model_url", response.context["form"].errors)

    def test_edit_and_delete_only_own_new_requests(self):
        self.client.force_login(self.member)
        own_edit = reverse("printjobs:edit", args=[self.job.pk])
        other_edit = reverse("printjobs:edit", args=[self.other_job.pk])
        self.assertEqual(self.client.get(other_edit).status_code, 403)
        response = self.client.post(own_edit, {"title": "Neuer Titel", "quantity": 2})
        self.assertEqual(response.status_code, 302)
        self.job.refresh_from_db()
        self.assertEqual(self.job.title, "Neuer Titel")
        self.job.status = PrintJob.Status.PLANNED
        self.job.save()
        self.assertEqual(self.client.get(own_edit).status_code, 403)
        self.assertEqual(self.client.post(reverse("printjobs:delete", args=[self.job.pk])).status_code, 403)
        self.assertEqual(self.client.post(reverse("printjobs:delete", args=[self.other_job.pk])).status_code, 403)
        self.job.status = PrintJob.Status.NEW
        self.job.save()
        self.assertEqual(self.client.post(reverse("printjobs:delete", args=[self.job.pk])).status_code, 302)
        self.assertFalse(PrintJob.objects.filter(pk=self.job.pk).exists())

    def test_status_permissions_and_transitions(self):
        url = reverse("printjobs:status", args=[self.job.pk])
        self.client.force_login(self.member)
        self.assertEqual(self.client.post(url, {"status": "planned"}).status_code, 403)
        self.client.force_login(self.manager)
        self.assertEqual(self.client.get(url).status_code, 405)
        self.assertEqual(self.client.post(url, {"status": "done"}).status_code, 400)
        for status in ["planned", "printing", "done", "new", "rejected", "new"]:
            self.assertEqual(self.client.post(url, {"status": status}).status_code, 302)
            self.job.refresh_from_db()
            self.assertEqual(self.job.status, status)
        self.client.force_login(self.admin)
        self.assertEqual(self.client.post(url, {"status": "planned"}).status_code, 302)

    def test_search_and_filters(self):
        self.client.force_login(self.member)
        url = reverse("printjobs:list")
        response = self.client.get(url, {"q": "stift", "status": "new", "requester": self.member.pk})
        self.assertContains(response, "Stifthalter")
        self.assertNotContains(response, "Schale")
        response = self.client.get(url, {"requester": self.other.pk})
        self.assertContains(response, "Schale")
        self.assertNotContains(response, "Stifthalter")

    def test_dashboard_counts_all_requests_when_filtered(self):
        self.client.force_login(self.member)
        response = self.client.get(reverse("printjobs:list"), {"q": "Stift"})
        metrics = {str(item["value"]): item["count"] for item in response.context["metrics"]}
        self.assertEqual(metrics[""], 2)
        self.assertEqual(metrics["new"], 2)
        self.assertEqual(metrics["printing"], 0)
        self.assertEqual(len(response.context["jobs"]), 1)

    def test_makerworld_host_detection(self):
        self.assertTrue(self.job.is_makerworld)
        self.assertFalse(self.other_job.is_makerworld)
        self.job.model_url = "https://makerworld.com.example.org/model"
        self.assertFalse(self.job.is_makerworld)
