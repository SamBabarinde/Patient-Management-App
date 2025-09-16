from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AppointmentViewSet, AppointmentTimelineView, AppointmentNoteViewSet

router = DefaultRouter()
router.register(r'', AppointmentViewSet)
router.register(r'notes', AppointmentNoteViewSet)

urlpatterns = [
    path('timeline/', AppointmentTimelineView.as_view(), name='appointment-timeline'),
    path('', include(router.urls)),
]
