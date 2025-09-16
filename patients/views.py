from rest_framework import viewsets, permissions, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, Count
from .models import Patient, PatientDocument
from .serializers import (
    PatientSerializer, PatientCreateSerializer, PatientListSerializer,
    PatientDocumentSerializer, PatientStatsSerializer, PatientSearchSerializer
)
from authentication.permissions import CanManagePatients, CanViewAllPatients


class PatientViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing patients
    """
    queryset = Patient.objects.all()
    permission_classes = [permissions.IsAuthenticated, CanManagePatients]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['gender', 'blood_type', 'is_active', 'assigned_admin', 'risk_level']
    search_fields = ['first_name', 'last_name', 'patient_id', 'phone_number', 'email']
    ordering_fields = ['created_at', 'first_name', 'last_name', 'age']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return PatientListSerializer
        elif self.action == 'create':
            return PatientCreateSerializer
        return PatientSerializer
    
    def get_queryset(self):
        """Filter patients based on user role"""
        if self.request.user.is_manager():
            return Patient.objects.all()
        
        # Admins can only see their assigned patients
        return Patient.objects.filter(assigned_admin=self.request.user)
    
    def perform_create(self, serializer):
        """Set assigned_admin to current user if not specified"""
        if not serializer.validated_data.get('assigned_admin'):
            serializer.save(assigned_admin=self.request.user)
        else:
            serializer.save()
    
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
        """Get patient statistics"""
        queryset = self.get_queryset()
        
        stats = {
            'total_patients': queryset.count(),
            'active_patients': queryset.filter(is_active=True).count(),
            'patients_by_gender': dict(
                queryset.values('gender').annotate(count=Count('id')).values_list('gender', 'count')
            ),
            'patients_by_age_group': {
                'Minor': queryset.filter(date_of_birth__gte='2005-01-01').count(),
                'Adult': queryset.filter(
                    date_of_birth__lt='2005-01-01',
                    date_of_birth__gte='1958-01-01'
                ).count(),
                'Senior': queryset.filter(date_of_birth__lt='1958-01-01').count(),
            },
            'patients_by_risk_level': {
                'Low': queryset.filter(medical_conditions='').count(),
                'Medium': queryset.filter(
                    medical_conditions__isnull=False
                ).exclude(medical_conditions='').count(),
                'High': 0,  # This would need custom logic
            },
            'patients_with_allergies': queryset.exclude(allergies='').count(),
            'patients_with_medical_conditions': queryset.exclude(medical_conditions='').count(),
            'recent_patients': queryset.order_by('-created_at')[:5]
        }
        
        serializer = PatientStatsSerializer(stats)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def search(self, request):
        """Advanced patient search"""
        serializer = PatientSearchSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        query = serializer.validated_data['query']
        search_fields = serializer.validated_data.get('search_fields', ['first_name', 'last_name'])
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
            if hasattr(Patient, key):
                queryset = queryset.filter(**{key: value})
        
        # Apply ordering
        queryset = queryset.order_by(ordering)
        
        # Pagination
        page = serializer.validated_data.get('page', 1)
        page_size = serializer.validated_data.get('page_size', 20)
        start = (page - 1) * page_size
        end = start + page_size
        
        results = queryset[start:end]
        serializer = PatientListSerializer(results, many=True)
        
        return Response({
            'results': serializer.data,
            'total': queryset.count(),
            'page': page,
            'page_size': page_size
        })
    
    @action(detail=True, methods=['get'])
    def documents(self, request, pk=None):
        """Get patient documents"""
        patient = self.get_object()
        documents = patient.documents.filter(is_active=True)
        serializer = PatientDocumentSerializer(documents, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def upload_document(self, request, pk=None):
        """Upload document for patient"""
        patient = self.get_object()
        serializer = PatientDocumentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(patient=patient, uploaded_by=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['get'])
    def appointments(self, request, pk=None):
        """Get patient appointments"""
        patient = self.get_object()
        appointments = patient.appointments.all()
        # This would need appointment serializers
        return Response({'appointments': 'Appointment data here'})
    
    @action(detail=True, methods=['get'])
    def medications(self, request, pk=None):
        """Get patient medications"""
        patient = self.get_object()
        medications = patient.medications.all()
        # This would need medication serializers
        return Response({'medications': 'Medication data here'})


class PatientDocumentViewSet(viewsets.ModelViewSet):
    """ViewSet for managing patient documents"""
    serializer_class = PatientDocumentSerializer
    permission_classes = [permissions.IsAuthenticated, CanManagePatients]
    filterset_fields = ['document_type', 'is_active', 'patient']
    search_fields = ['title', 'description']
    ordering = ['-uploaded_at']
    
    def get_queryset(self):
        """Filter documents based on user role"""
        if self.request.user.is_manager():
            return PatientDocument.objects.all()
        
        # Admins can only see documents for their assigned patients
        return PatientDocument.objects.filter(patient__assigned_admin=self.request.user)
    
    def perform_create(self, serializer):
        """Set uploaded_by to current user"""
        serializer.save(uploaded_by=self.request.user)
