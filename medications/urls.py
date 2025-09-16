from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import MedicationViewSet, MedicationInteractionViewSet

router = DefaultRouter()
router.register(r'', MedicationViewSet)
router.register(r'interactions', MedicationInteractionViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
