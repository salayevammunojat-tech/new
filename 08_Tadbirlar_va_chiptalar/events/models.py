import uuid

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Count, F
from django.utils import timezone

from config.validators import validate_file_size


class Category(models.Model):
    name = models.CharField("Nomi", max_length=100, unique=True)

    class Meta:
        verbose_name = "Tadbir turi"
        verbose_name_plural = "Tadbir turlari"
        ordering = ["name"]

    def __str__(self):
        return self.name


class EventQuerySet(models.QuerySet):
    def upcoming(self):
        return self.filter(starts_at__gt=timezone.now())

    def with_free_seats(self):
        """Har bir tadbirga bo'sh joylar sonini (free_seats) qo'shadi."""
        # Count ishlatilganda Meta.ordering hisobga olinmaydi, tartibni ochiq yozamiz
        return self.annotate(free_seats=F("seats") - Count("tickets")).order_by("starts_at", "id")


class Event(models.Model):
    organizer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="events",
        verbose_name="Tashkilotchi",
    )
    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name="events", verbose_name="Turi"
    )
    title = models.CharField("Nomi", max_length=200)
    description = models.TextField("Tavsif", blank=True)
    city = models.CharField("Shahar", max_length=100)
    address = models.CharField("Manzil", max_length=255)
    starts_at = models.DateTimeField("Boshlanishi")
    seats = models.PositiveIntegerField("Joylar soni", validators=[MinValueValidator(1)])
    price = models.PositiveIntegerField("Chipta narxi (so'm)", default=0)
    poster = models.ImageField(
        "Afisha", upload_to="posters/", blank=True, validators=[validate_file_size]
    )

    objects = EventQuerySet.as_manager()

    class Meta:
        verbose_name = "Tadbir"
        verbose_name_plural = "Tadbirlar"
        ordering = ["starts_at", "id"]

    def __str__(self):
        return self.title


class Ticket(models.Model):
    event = models.ForeignKey(
        Event, on_delete=models.CASCADE, related_name="tickets", verbose_name="Tadbir"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="tickets",
        verbose_name="Mehmon",
    )
    # UUID'ni taxmin qilib topib bo'lmaydi, shuning uchun chipta kodi sifatida xavfsiz
    code = models.UUIDField("Kod", default=uuid.uuid4, unique=True, editable=False)
    created_at = models.DateTimeField("Olingan vaqt", auto_now_add=True)
    used_at = models.DateTimeField("Kirgan vaqt", null=True, blank=True)

    class Meta:
        verbose_name = "Chipta"
        verbose_name_plural = "Chiptalar"
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.event} - {self.user}"
