from django import forms
from django.conf import settings
from django.utils.crypto import constant_time_compare


class FamilyCodeForm(forms.Form):
    family_code = forms.CharField(label="Familiencode", widget=forms.PasswordInput(
        attrs={"autocomplete": "current-password", "autofocus": True}
    ))

    def clean_family_code(self):
        code = self.cleaned_data["family_code"]
        if not settings.FAMILY_CODE or not constant_time_compare(code, settings.FAMILY_CODE):
            raise forms.ValidationError("Der Familiencode ist ungültig.")
        return code
