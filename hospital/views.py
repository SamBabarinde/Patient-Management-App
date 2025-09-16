from rest_framework import viewsets, permissions
from .models import Hospital
from .serializers import HospitalSerializer
from authentication.permissions import IsManagerOrReadOnly


class HospitalViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing hospital settings
    """
    queryset = Hospital.objects.all()
    serializer_class = HospitalSerializer
    permission_classes = [permissions.IsAuthenticated, IsManagerOrReadOnly]
    
    def get_queryset(self):
        """Return only active hospital"""
        return Hospital.objects.filter(is_active=True)
