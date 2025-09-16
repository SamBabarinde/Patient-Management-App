from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    UserViewSet, UserSessionViewSet, UserActivityLogViewSet,
    LoginView, LogoutView, UserProfileView
)

router = DefaultRouter()
router.register(r'users', UserViewSet)
router.register(r'sessions', UserSessionViewSet)
router.register(r'activity-logs', UserActivityLogViewSet)

urlpatterns = [
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('profile/', UserProfileView.as_view(), name='profile'),
    path('', include(router.urls)),
]
