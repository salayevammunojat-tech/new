from django.utils import timezone
from rest_framework import serializers

from .models import Category, Event, Ticket


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name"]


class EventSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    organizer_name = serializers.CharField(source="organizer.username", read_only=True)
    free_seats = serializers.IntegerField(read_only=True)

    class Meta:
        model = Event
        fields = [
            "id", "title", "description", "category", "category_name", "organizer_name", "city",
            "address", "starts_at", "seats", "free_seats", "price", "poster",
        ]

    def validate_starts_at(self, value):
        if value <= timezone.now():
            raise serializers.ValidationError("Tadbir vaqti kelajakda bo'lishi kerak.")
        return value

    def validate_seats(self, value):
        if self.instance and value < self.instance.tickets.count():
            raise serializers.ValidationError("Sotilgan chiptalar bundan ko'p.")
        return value


class TicketSerializer(serializers.ModelSerializer):
    event_title = serializers.CharField(source="event.title", read_only=True)
    starts_at = serializers.DateTimeField(source="event.starts_at", read_only=True)
    username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = Ticket
        fields = ["id", "event", "event_title", "starts_at", "username", "code", "created_at", "used_at"]
        read_only_fields = fields


class CheckTicketSerializer(serializers.Serializer):
    code = serializers.UUIDField(help_text="Chiptadagi kod")
