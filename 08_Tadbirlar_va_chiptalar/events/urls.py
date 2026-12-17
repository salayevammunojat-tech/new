from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("events", views.EventViewSet)
router.register("tickets", views.TicketViewSet)
router.register("categories", views.CategoryViewSet)

urlpatterns = router.urls
