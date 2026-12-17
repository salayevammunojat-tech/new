from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .filters import EventFilter
from .models import Category, Event, Ticket
from .permissions import IsAdminOrReadOnly, IsOrganizerOrReadOnly
from .serializers import (
    CategorySerializer,
    CheckTicketSerializer,
    EventSerializer,
    TicketSerializer,
)

MAX_TICKETS_PER_USER = 5


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAdminOrReadOnly]
    search_fields = ["name"]


class EventViewSet(viewsets.ModelViewSet):
    queryset = Event.objects.select_related("category", "organizer").with_free_seats()
    serializer_class = EventSerializer
    permission_classes = [IsOrganizerOrReadOnly]
    filterset_class = EventFilter
    search_fields = ["title", "description", "city"]
    ordering_fields = ["starts_at", "price", "title"]

    def perform_create(self, serializer):
        self.save_event(serializer, organizer=self.request.user)

    def perform_update(self, serializer):
        self.save_event(serializer)

    def save_event(self, serializer, **extra):
        event = serializer.save(**extra)
        # Javobda bo'sh joylar soni ham chiqishi uchun tadbirni qayta o'qiymiz
        serializer.instance = self.get_queryset().get(pk=event.pk)

    @extend_schema(summary="Chipta band qilish", request=None, responses={201: TicketSerializer})
    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def book(self, request, pk=None):
        event_id = self.get_object().pk
        with transaction.atomic():
            # Tadbir qatorini qulflaymiz: oxirgi joyni ikki kishi bir vaqtda olmasin
            event = Event.objects.select_for_update().get(pk=event_id)
            if event.starts_at <= timezone.now():
                raise ValidationError({"detail": "Tadbir boshlanib bo'lgan."})
            if event.tickets.count() >= event.seats:
                raise ValidationError({"detail": "Bo'sh joy qolmagan."})
            if event.tickets.filter(user=request.user).count() >= MAX_TICKETS_PER_USER:
                raise ValidationError(
                    {"detail": f"Bitta tadbirga ko'pi bilan {MAX_TICKETS_PER_USER} ta chipta olinadi."}
                )
            ticket = Ticket.objects.create(event=event, user=request.user)
        return Response(TicketSerializer(ticket).data, status=201)


class TicketViewSet(
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    """Har kim faqat o'z chiptalarini ko'radi."""

    queryset = Ticket.objects.select_related("event", "user")
    serializer_class = TicketSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = {"event": ["exact"], "used_at": ["isnull"]}
    ordering_fields = ["created_at", "event__starts_at"]

    def get_queryset(self):
        queryset = super().get_queryset()
        if getattr(self, "swagger_fake_view", False):
            return queryset
        return queryset.filter(user=self.request.user)

    def perform_destroy(self, instance):
        if instance.used_at or instance.event.starts_at <= timezone.now():
            raise ValidationError({"detail": "Bu chiptani endi qaytarib bo'lmaydi."})
        instance.delete()

    @extend_schema(summary="Chiptani yuklab olish", responses={200: OpenApiTypes.BINARY})
    @action(detail=True, methods=["get"])
    def download(self, request, pk=None):
        ticket = self.get_object()
        starts_at = timezone.localtime(ticket.event.starts_at)
        lines = [
            "CHIPTA",
            f"Tadbir: {ticket.event.title}",
            f"Vaqti: {starts_at:%d.%m.%Y %H:%M}",
            f"Manzil: {ticket.event.city}, {ticket.event.address}",
            f"Mehmon: {ticket.user.username}",
            f"Kod: {ticket.code}",
        ]
        response = HttpResponse("\n".join(lines), content_type="text/plain; charset=utf-8")
        response["Content-Disposition"] = f'attachment; filename="chipta_{ticket.pk}.txt"'
        return response

    @extend_schema(
        summary="Kirishda chiptani tekshirish",
        request=CheckTicketSerializer,
        responses=TicketSerializer,
    )
    @action(detail=False, methods=["post"])
    def check(self, request):
        data = CheckTicketSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        ticket = get_object_or_404(
            Ticket.objects.select_related("event", "user"), code=data.validated_data["code"]
        )
        if not request.user.is_staff and ticket.event.organizer_id != request.user.id:
            raise PermissionDenied("Chiptani faqat tadbir tashkilotchisi tekshiradi.")
        # Bitta so'rovda belgilaymiz: chipta ikki eshikda bir vaqtda ishlab ketmaydi
        updated = Ticket.objects.filter(pk=ticket.pk, used_at__isnull=True).update(
            used_at=timezone.now()
        )
        if not updated:
            raise ValidationError({"detail": "Bu chipta avval ishlatilgan."})
        ticket.refresh_from_db()
        return Response(TicketSerializer(ticket).data)
