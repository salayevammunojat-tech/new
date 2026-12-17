from datetime import timedelta
from io import BytesIO
from uuid import uuid4

from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone
from PIL import Image
from rest_framework.test import APITestCase

from users.models import User

from .models import Category, Event, Ticket


class EventTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.visitor = User.objects.create_user("ali", "ali@test.uz", "x")
        self.visitor2 = User.objects.create_user("vali", "vali@test.uz", "x")
        self.organizer = User.objects.create_user("lola", "lola@test.uz", "x", role="organizer")
        self.organizer2 = User.objects.create_user("nodir", "nodir@test.uz", "x", role="organizer")
        self.category = Category.objects.create(name="Konsert")
        self.event = self.make_event("Bahor konserti", price=50000)

    def make_event(self, title, days=10, seats=100, price=0):
        return Event.objects.create(
            organizer=self.organizer, category=self.category, title=title, city="Toshkent",
            address="Navoiy 1", starts_at=timezone.now() + timedelta(days=days),
            seats=seats, price=price,
        )

    def event_data(self, **extra):
        return {
            "title": "Hakaton", "category": self.category.pk, "city": "Buxoro",
            "address": "Markaz 5", "seats": 20,
            "starts_at": (timezone.now() + timedelta(days=5)).isoformat(), **extra,
        }

    def book(self, event=None):
        return self.client.post(f"/api/events/{(event or self.event).pk}/book/")

    def test_organizer_creates_event_with_poster(self):
        self.client.force_authenticate(self.visitor)
        self.assertEqual(self.client.post("/api/events/", self.event_data()).status_code, 403)
        buffer = BytesIO()
        Image.new("RGB", (10, 10), "purple").save(buffer, "PNG")
        poster = SimpleUploadedFile("afisha.png", buffer.getvalue(), content_type="image/png")
        self.client.force_authenticate(self.organizer)
        response = self.client.post(
            "/api/events/", self.event_data(poster=poster), format="multipart"
        )
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(response.data["free_seats"], 20)
        self.assertIn("/media/posters/", response.data["poster"])

    def test_event_must_be_in_future(self):
        self.client.force_authenticate(self.organizer)
        data = self.event_data(starts_at="2020-01-01T10:00:00Z")
        self.assertEqual(self.client.post("/api/events/", data).status_code, 400)

    def test_cannot_edit_others_event(self):
        self.client.force_authenticate(self.organizer2)
        url = f"/api/events/{self.event.pk}/"
        self.assertEqual(self.client.patch(url, {"title": "X"}).status_code, 403)

    def test_filter_search_ordering(self):
        self.make_event("Eski seminar", days=-5)
        self.make_event("Robototexnika", days=2)
        url = "/api/events/"
        self.assertEqual(self.client.get(url, {"upcoming": "true"}).data["count"], 2)
        self.assertEqual(self.client.get(url, {"price_max": 1000}).data["count"], 2)
        self.assertEqual(self.client.get(url, {"search": "bahor"}).data["count"], 1)
        today = timezone.localdate()
        self.assertEqual(self.client.get(url, {"date_from": today}).data["count"], 2)
        results = self.client.get(url, {"ordering": "-price"}).data["results"]
        self.assertEqual(results[0]["title"], "Bahor konserti")

    def test_booking_and_seats(self):
        small = self.make_event("Kichik zal", seats=1)
        self.assertEqual(self.book(small).status_code, 401)
        self.client.force_authenticate(self.visitor)
        self.assertEqual(self.book(small).status_code, 201)
        self.client.force_authenticate(self.visitor2)
        self.assertEqual(self.book(small).status_code, 400)
        self.assertEqual(self.client.get(f"/api/events/{small.pk}/").data["free_seats"], 0)

    def test_ticket_limit_and_past_event(self):
        self.client.force_authenticate(self.visitor)
        codes = [self.book().status_code for _ in range(6)]
        self.assertEqual(codes, [201] * 5 + [400])
        self.assertEqual(self.book(self.make_event("Eski", days=-1)).status_code, 400)

    def test_seats_cannot_be_less_than_sold(self):
        Ticket.objects.create(event=self.event, user=self.visitor)
        Ticket.objects.create(event=self.event, user=self.visitor2)
        self.client.force_authenticate(self.organizer)
        url = f"/api/events/{self.event.pk}/"
        self.assertEqual(self.client.patch(url, {"seats": 1}).status_code, 400)
        self.assertEqual(self.client.patch(url, {"seats": 2}).data["free_seats"], 0)

    def test_tickets_are_private(self):
        ticket = Ticket.objects.create(event=self.event, user=self.visitor)
        self.client.force_authenticate(self.visitor2)
        self.assertEqual(self.client.get("/api/tickets/").data["count"], 0)
        self.assertEqual(self.client.get(f"/api/tickets/{ticket.pk}/download/").status_code, 404)
        self.client.force_authenticate(self.visitor)
        response = self.client.get(f"/api/tickets/{ticket.pk}/download/")
        self.assertIn(str(ticket.code), response.content.decode())

    def test_ticket_check_works_once(self):
        ticket = Ticket.objects.create(event=self.event, user=self.visitor)
        url, data = "/api/tickets/check/", {"code": str(ticket.code)}
        for user, code in [
            (self.visitor, 403), (self.organizer2, 403), (self.organizer, 200), (self.organizer, 400),
        ]:
            self.client.force_authenticate(user)
            self.assertEqual(self.client.post(url, data).status_code, code)
        self.assertEqual(self.client.post(url, {"code": str(uuid4())}).status_code, 404)
        self.assertEqual(self.client.post(url, {"code": "xato"}).status_code, 400)

    def test_return_ticket(self):
        ticket = Ticket.objects.create(event=self.event, user=self.visitor)
        used = Ticket.objects.create(event=self.event, user=self.visitor, used_at=timezone.now())
        self.client.force_authenticate(self.visitor)
        self.assertEqual(self.client.delete(f"/api/tickets/{ticket.pk}/").status_code, 204)
        self.assertEqual(self.client.delete(f"/api/tickets/{used.pk}/").status_code, 400)

    def test_pagination(self):
        for number in range(11):
            self.make_event(f"Tadbir {number}")
        data = self.client.get("/api/events/", {"page": 2}).data
        self.assertEqual((data["count"], len(data["results"])), (12, 2))
