from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from config.demo import demo_user
from events.models import Category, Event, Ticket

EVENTS = [
    ("Milliy musiqa kechasi", "Konsert", "Toshkent", "Navoiy ko'chasi, 10-uy", 30, 200, 60000),
    ("Dasturchilar uchrashuvi", "Seminar", "Toshkent", "Amir Temur ko'chasi, 4-uy", 45, 80, 0),
    ("Maktab o'quvchilari hakatoni", "Musobaqa", "Samarqand", "Registon ko'chasi, 2-uy", 60, 50, 0),
    ("Kitob ko'rgazmasi", "Ko'rgazma", "Buxoro", "Mustaqillik ko'chasi, 7-uy", 75, 300, 10000),
    ("Shaxmat turniri", "Musobaqa", "Farg'ona", "Marg'iloniy ko'chasi, 15-uy", 90, 64, 20000),
    ("Teatr: yangi spektakl", "Teatr", "Toshkent", "Teatr maydoni, 1-uy", 120, 400, 45000),
]


class Command(BaseCommand):
    help = "Namunaviy tadbirlar va foydalanuvchilarni yaratadi"

    def handle(self, *args, **options):
        organizer = demo_user("tashkilotchi", "organizer")
        visitor = demo_user("mehmon", "visitor")
        for title, category, city, address, days, seats, price in EVENTS:
            event, created = Event.objects.get_or_create(
                title=title,
                defaults={
                    "organizer": organizer,
                    "category": Category.objects.get_or_create(name=category)[0],
                    "description": f"{city} shahrida o'tkaziladigan tadbir.",
                    "city": city,
                    "address": address,
                    "starts_at": timezone.now() + timedelta(days=days),
                    "seats": seats,
                    "price": price,
                },
            )
            if created and price == 0:
                Ticket.objects.create(event=event, user=visitor)
        self.stdout.write(self.style.SUCCESS("Namunaviy ma'lumotlar tayyor."))
