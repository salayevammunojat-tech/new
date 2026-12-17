import uuid

import django.core.validators
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models

import config.validators


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="Category",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=100, unique=True, verbose_name="Nomi")),
            ],
            options={"verbose_name": "Tadbir turi", "verbose_name_plural": "Tadbir turlari", "ordering": ["name"]},
        ),
        migrations.CreateModel(
            name="Event",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=200, verbose_name="Nomi")),
                ("description", models.TextField(blank=True, verbose_name="Tavsif")),
                ("city", models.CharField(max_length=100, verbose_name="Shahar")),
                ("address", models.CharField(max_length=255, verbose_name="Manzil")),
                ("starts_at", models.DateTimeField(verbose_name="Boshlanishi")),
                ("seats", models.PositiveIntegerField(validators=[django.core.validators.MinValueValidator(1)], verbose_name="Joylar soni")),
                ("price", models.PositiveIntegerField(default=0, verbose_name="Chipta narxi (so'm)")),
                ("poster", models.ImageField(blank=True, upload_to="posters/", validators=[config.validators.validate_file_size], verbose_name="Afisha")),
                ("category", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="events", to="events.category", verbose_name="Turi")),
                ("organizer", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="events", to=settings.AUTH_USER_MODEL, verbose_name="Tashkilotchi")),
            ],
            options={"verbose_name": "Tadbir", "verbose_name_plural": "Tadbirlar", "ordering": ["starts_at", "id"]},
        ),
        migrations.CreateModel(
            name="Ticket",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("code", models.UUIDField(default=uuid.uuid4, editable=False, unique=True, verbose_name="Kod")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Olingan vaqt")),
                ("used_at", models.DateTimeField(blank=True, null=True, verbose_name="Kirgan vaqt")),
                ("event", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="tickets", to="events.event", verbose_name="Tadbir")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="tickets", to=settings.AUTH_USER_MODEL, verbose_name="Mehmon")),
            ],
            options={"verbose_name": "Chipta", "verbose_name_plural": "Chiptalar", "ordering": ["-created_at", "-id"]},
        ),
    ]
