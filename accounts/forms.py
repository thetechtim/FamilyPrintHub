from django import forms
from django.conf import settings
from django.contrib.auth.forms import UserCreationForm


class RegistrationForm(UserCreationForm):
    family_code = forms.CharField(label="Familiencode", widget=forms.PasswordInput)

    def clean_family_code(self):
        code = self.cleaned_data["family_code"]
        if not settings.FAMILY_CODE or code != settings.FAMILY_CODE:
            raise forms.ValidationError("Der Familiencode ist ungültig oder die Registrierung ist nicht eingerichtet.")
        return code
