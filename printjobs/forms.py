from django import forms
from django.core.validators import URLValidator

from .models import CommunityNotice, PrintJob


class CommunityNoticeForm(forms.ModelForm):
    class Meta:
        model = CommunityNotice
        fields = ["message"]
        widgets = {"message": forms.Textarea(attrs={"rows": 6})}
        help_texts = {"message": "Dieser Text erscheint für alle in der Wunschliste. Leer lassen, um ihn auszublenden."}


class PrintJobForm(forms.ModelForm):
    model_url = forms.URLField(label="Modelllink", max_length=1000, required=False,
                               validators=[URLValidator(schemes=["http", "https"])],
                               help_text="Zum Beispiel ein Link zu MakerWorld.")
    quantity = forms.IntegerField(label="Stückzahl", min_value=1, initial=1)

    class Meta:
        model = PrintJob
        fields = ["title", "model_url", "quantity", "color", "notes", "requester_label"]
        widgets = {"notes": forms.Textarea(attrs={"rows": 4})}


class FilterForm(forms.Form):
    q = forms.CharField(label="Titel suchen", required=False)
    status = forms.ChoiceField(label="Status", required=False, choices=[("", "Alle Status")] + list(PrintJob.Status.choices))
    requester = forms.CharField(label="Name suchen", required=False)


class StatusForm(forms.Form):
    status = forms.ChoiceField(label="Neuer Status")

    def __init__(self, *args, job, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["status"].choices = job.available_statuses()
