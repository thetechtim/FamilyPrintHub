from urllib.parse import urlsplit

from django.conf import settings
from django.db import models


class CommunityNotice(models.Model):
    message = models.TextField("Information für Familienmitglieder", max_length=2000, blank=True)
    updated_at = models.DateTimeField("Zuletzt geändert", auto_now=True)

    class Meta:
        verbose_name = "Familienhinweis"
        verbose_name_plural = "Familienhinweise"


class PrintJob(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "Neu"
        PLANNED = "planned", "Geplant"
        PRINTING = "printing", "Im Druck"
        DONE = "done", "Fertig"
        REJECTED = "rejected", "Abgelehnt"

    title = models.CharField("Titel", max_length=160)
    model_url = models.URLField("Modelllink", max_length=1000, blank=True)
    quantity = models.PositiveIntegerField("Stückzahl", default=1)
    color = models.CharField("Wunschfarbe", max_length=100, blank=True)
    notes = models.TextField("Notiz", blank=True)
    requester = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="printjobs",
                                  verbose_name="Antragsteller", null=True, blank=True)
    requester_label = models.CharField("Name (optional)", max_length=150, blank=True)
    created_at = models.DateTimeField("Erstellt am", auto_now_add=True)
    status = models.CharField("Druckstatus", max_length=12, choices=Status.choices, default=Status.NEW)

    class Meta:
        ordering = ["-created_at", "-pk"]
        verbose_name = "Druckwunsch"
        verbose_name_plural = "Druckwünsche"

    def __str__(self):
        return self.title

    @property
    def requester_display(self):
        return self.requester_label or (self.requester.username if self.requester_id else "Familienmitglied")

    @property
    def is_makerworld(self):
        host = (urlsplit(self.model_url).hostname or "").lower()
        return host == "makerworld.com" or host.endswith(".makerworld.com")

    def available_statuses(self):
        transitions = {
            self.Status.NEW: [self.Status.PLANNED, self.Status.REJECTED],
            self.Status.PLANNED: [self.Status.PRINTING, self.Status.REJECTED, self.Status.NEW],
            self.Status.PRINTING: [self.Status.DONE, self.Status.REJECTED, self.Status.NEW],
            self.Status.DONE: [self.Status.NEW],
            self.Status.REJECTED: [self.Status.NEW],
        }
        return [(value, self.Status(value).label) for value in transitions[self.status]]
