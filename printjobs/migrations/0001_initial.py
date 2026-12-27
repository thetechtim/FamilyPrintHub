import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(
            name="PrintJob",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=160, verbose_name="Titel")),
                ("model_url", models.URLField(blank=True, max_length=1000, verbose_name="Modelllink")),
                ("quantity", models.PositiveIntegerField(default=1, verbose_name="Stückzahl")),
                ("color", models.CharField(blank=True, max_length=100, verbose_name="Wunschfarbe")),
                ("notes", models.TextField(blank=True, verbose_name="Notiz")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Erstellt am")),
                ("status", models.CharField(choices=[("new", "Neu"), ("planned", "Geplant"), ("printing", "Im Druck"), ("done", "Fertig"), ("rejected", "Abgelehnt")], default="new", max_length=12, verbose_name="Druckstatus")),
                ("requester", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="printjobs", to=settings.AUTH_USER_MODEL, verbose_name="Antragsteller")),
            ],
            options={"verbose_name": "Druckwunsch", "verbose_name_plural": "Druckwünsche", "ordering": ["-created_at", "-pk"]},
        ),
    ]
