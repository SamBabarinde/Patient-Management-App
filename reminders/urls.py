from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ReminderViewSet, SendReminderView

router = DefaultRouter()
router.register(r'', ReminderViewSet)

urlpatterns = [
    path('send/', SendReminderView.as_view(), name='send-reminder'),
    path('', include(router.urls)),
]
