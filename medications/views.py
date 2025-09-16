from rest_framework import viewsets, permissions, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, Count, Sum
from .models import Medication, MedicationInteraction
from .serializers import (
    MedicationSerializer, MedicationCreateSerializer, MedicationInteractionSerializer,
    MedicationStatsSerializer, MedicationSearchSerializer
)
from authentication.permissions import CanManagePatients, CanViewAllPatients


class MedicationViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing medications
    """
    queryset = Medication.objects.all()
    permission_classes = [permissions.IsAuthenticated, CanManagePatients]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['frequency', 'is_active', 'patient', 'prescribed_by', 'medication_type']
    search_fields = ['drug_name', 'generic_name', 'patient__first_name', 'patient__last_name']
    ordering_fields = ['created_at', 'drug_name', 'start_date', 'end_date']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        if self.action == 'create':
            return MedicationCreateSerializer
        return MedicationSerializer
    
    def get_queryset(self):
        """Filter medications based on user role"""
        if self.request.user.is_manager():
            return Medication.objects.all()
        
        # Admins can only see medications for their assigned patients
        return Medication.objects.filter(patient__assigned_admin=self.request.user)
    
    def get_permissions(self):
        """
        Instantiates and returns the list of permissions that this view requires.
        """
        if self.action in ['list', 'retrieve']:
            permission_classes = [permissions.IsAuthenticated, CanViewAllPatients]
        else:
            permission_classes = [permissions.IsAuthenticated, CanManagePatients]
        
        return [permission() for permission in permission_classes]
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """Get medication statistics"""
        queryset = self.get_queryset()
        
        stats = {
            'total_medications': queryset.count(),
            'active_medications': queryset.filter(is_active=True).count(),
            'medications_by_frequency': dict(
                queryset.values('frequency').annotate(count=Count('id')).values_list('frequency', 'count')
            ),
            'medications_by_type': dict(
                queryset.values('medication_type').annotate(count=Count('id')).values_list('medication_type', 'count')
            ),
            'expiring_soon': queryset.filter(
                end_date__lte=timezone.now().date() + timezone.timedelta(days=7)
            ).count(),
            'total_cost': queryset.aggregate(total=Sum('total_cost'))['total'] or 0,
            'interactions_count': MedicationInteraction.objects.count(),
        }
        
        serializer = MedicationStatsSerializer(stats)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def search(self, request):
        """Advanced medication search"""
        serializer = MedicationSearchSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        query = serializer.validated_data['query']
        search_fields = serializer.validated_data.get('search_fields', ['drug_name', 'generic_name'])
        filters = serializer.validated_data.get('filters', {})
        ordering = serializer.validated_data.get('ordering', '-created_at')
        
        queryset = self.get_queryset()
        
        # Apply search
        if query:
            q_objects = Q()
            for field in search_fields:
                q_objects |= Q(**{f"{field}__icontains": query})
            queryset = queryset.filter(q_objects)
        
        # Apply filters
        for key, value in filters.items():
            if hasattr(Medication, key):
                queryset = queryset.filter(**{key: value})
        
        # Apply ordering
        queryset = queryset.order_by(ordering)
        
        # Pagination
        page = serializer.validated_data.get('page', 1)
        page_size = serializer.validated_data.get('page_size', 20)
        start = (page - 1) * page_size
        end = start + page_size
        
        results = queryset[start:end]
        serializer = MedicationSerializer(results, many=True)
        
        return Response({
            'results': serializer.data,
            'total': queryset.count(),
            'page': page,
            'page_size': page_size
        })
    
    @action(detail=True, methods=['get'])
    def interactions(self, request, pk=None):
        """Get medication interactions"""
        medication = self.get_object()
        interactions = MedicationInteraction.objects.filter(
            Q(medication1=medication) | Q(medication2=medication)
        )
        serializer = MedicationInteractionSerializer(interactions, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def check_interactions(self, request, pk=None):
        """Check for drug interactions with other medications"""
        medication = self.get_object()
        other_medication_ids = request.data.get('other_medication_ids', [])
        
        interactions = []
        for other_id in other_medication_ids:
            try:
                other_med = Medication.objects.get(id=other_id)
                interaction = MedicationInteraction.objects.filter(
                    Q(medication1=medication, medication2=other_med) |
                    Q(medication1=other_med, medication2=medication)
                ).first()
                
                if interaction:
                    interactions.append(MedicationInteractionSerializer(interaction).data)
            except Medication.DoesNotExist:
                continue
        
        return Response({
            'medication': MedicationSerializer(medication).data,
            'interactions': interactions,
            'has_interactions': len(interactions) > 0
        })
    
    @action(detail=False, methods=['get'])
    def expiring_soon(self, request):
        """Get medications expiring soon"""
        days = int(request.query_params.get('days', 7))
        queryset = self.get_queryset().filter(
            end_date__lte=timezone.now().date() + timezone.timedelta(days=days),
            is_active=True
        )
        serializer = MedicationSerializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def due_for_reminder(self, request):
        """Get medications due for reminder"""
        now = timezone.now().time()
        queryset = self.get_queryset().filter(
            is_active=True,
            reminder_enabled=True,
            reminder_time__lte=now,
            start_date__lte=timezone.now().date(),
            end_date__gte=timezone.now().date()
        )
        serializer = MedicationSerializer(queryset, many=True)
        return Response(serializer.data)


class MedicationInteractionViewSet(viewsets.ModelViewSet):
    """ViewSet for managing medication interactions"""
    serializer_class = MedicationInteractionSerializer
    permission_classes = [permissions.IsAuthenticated, CanManagePatients]
    filterset_fields = ['severity', 'medication1', 'medication2']
    search_fields = ['description', 'recommendation']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """Filter interactions based on user role"""
        if self.request.user.is_manager():
            return MedicationInteraction.objects.all()
        
        # Admins can only see interactions for their assigned patients' medications
        return MedicationInteraction.objects.filter(
            Q(medication1__patient__assigned_admin=self.request.user) |
            Q(medication2__patient__assigned_admin=self.request.user)
        )
    
    def get_permissions(self):
        """Override permissions for read operations"""
        if self.action in ['list', 'retrieve']:
            permission_classes = [permissions.IsAuthenticated, CanViewAllPatients]
        else:
            permission_classes = [permissions.IsAuthenticated, CanManagePatients]
        
        return [permission() for permission in permission_classes]
