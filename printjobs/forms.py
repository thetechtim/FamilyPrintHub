from django import forms
from django.contrib.auth import get_user_model
from django.core.validators import URLValidator

from .models import PrintJob


class PrintJobForm(forms.ModelForm):
    model_url = forms.URLField(label="Modelllink", max_length=1000, required=False,
                               validators=[URLValidator(schemes=["http", "https"])],
                               help_text="Zum Beispiel ein Link zu MakerWorld.")
    quantity = forms.IntegerField(label="Stückzahl", min_value=1, initial=1)

    class Meta:
        model = PrintJob
        fields = ["title", "model_url", "quantity", "color", "notes"]
        widgets = {"notes": forms.Textarea(attrs={"rows": 4})}


class FilterForm(forms.Form):
    q = forms.CharField(label="Titel suchen", required=False)
    status = forms.ChoiceField(label="Status", required=False, choices=[("", "Alle Status")] + list(PrintJob.Status.choices))
    requester = forms.ModelChoiceField(label="Antragsteller", required=False, queryset=get_user_model().objects.none(), empty_label="Alle Mitglieder")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["requester"].queryset = get_user_model().objects.filter(printjobs__isnull=False).distinct().order_by("username")


class StatusForm(forms.Form):
    status = forms.ChoiceField(label="Neuer Status")

    def __init__(self, *args, job, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["status"].choices = job.available_statuses()
