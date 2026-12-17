from django.contrib import admin

from .models import Category, Event, Ticket

admin.site.register(Category)


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("title", "organizer", "city", "starts_at", "seats", "price")
    list_filter = ("category", "city")
    search_fields = ("title",)


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ("event", "user", "code", "created_at", "used_at")
    readonly_fields = ("code",)
