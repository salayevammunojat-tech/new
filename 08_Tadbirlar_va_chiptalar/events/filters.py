import django_filters as filters
from django.utils import timezone

from .models import Event


class EventFilter(filters.FilterSet):
    city = filters.CharFilter(field_name="city", lookup_expr="iexact")
    price_max = filters.NumberFilter(field_name="price", lookup_expr="lte")
    date_from = filters.DateFilter(field_name="starts_at", lookup_expr="date__gte")
    date_to = filters.DateFilter(field_name="starts_at", lookup_expr="date__lte")
    upcoming = filters.BooleanFilter(method="filter_upcoming", label="Hali boshlanmagan")

    class Meta:
        model = Event
        fields = ["category", "organizer"]

    def filter_upcoming(self, queryset, name, value):
        now = timezone.now()
        return queryset.filter(starts_at__gt=now) if value else queryset.filter(starts_at__lte=now)
