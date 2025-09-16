from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import PatientViewSet, PatientDocumentViewSet

router = DefaultRouter()
router.register(r'', PatientViewSet)
router.register(r'documents', PatientDocumentViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
