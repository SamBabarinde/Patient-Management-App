from rest_framework import viewsets, generics, permissions, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from django.db.models import Q, Count, Sum
from datetime import timedelta
from .models import Appointment, AppointmentNote
from .serializers import (
    AppointmentSerializer, AppointmentCreateSerializer, AppointmentTimelineSerializer,
    AppointmentNoteSerializer, AppointmentStatsSerializer, AppointmentBulkActionSerializer
)
from authentication.permissions import CanManagePatients, CanViewAllPatients


class AppointmentViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing appointments
    """
    queryset = Appointment.objects.all()
    permission_classes = [permissions.IsAuthenticated, CanManagePatients]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'appointment_type', 'patient', 'doctor_name', 'payment_status']
    search_fields = ['patient__first_name', 'patient__last_name', 'doctor_name', 'room_number']
    ordering_fields = ['scheduled_datetime', 'created_at', 'cost']
    ordering = ['-scheduled_datetime']
    
    def get_serializer_class(self):
        if self.action == 'create':
            return AppointmentCreateSerializer
        return AppointmentSerializer
    
    def get_queryset(self):
        """Filter appointments based on user role"""
        if self.request.user.is_manager():
            return Appointment.objects.all()
        
        # Admins can only see appointments for their assigned patients
        return Appointment.objects.filter(patient__assigned_admin=self.request.user)
    
    def perform_create(self, serializer):
        """Set created_by to current user"""
        serializer.save(created_by=self.request.user)
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """Get appointment statistics"""
        queryset = self.get_queryset()
        today = timezone.now().date()
        
        stats = {
            'total_appointments': queryset.count(),
            'today_appointments': queryset.filter(scheduled_datetime__date=today).count(),
            'overdue_appointments': queryset.filter(
                scheduled_datetime__lt=timezone.now(),
                status__in=['scheduled', 'confirmed']
            ).count(),
            'appointments_by_status': dict(
                queryset.values('status').annotate(count=Count('id')).values_list('status', 'count')
            ),
            'appointments_by_type': dict(
                queryset.values('appointment_type').annotate(count=Count('id')).values_list('appointment_type', 'count')
            ),
            'appointments_by_doctor': dict(
                queryset.values('doctor_name').annotate(count=Count('id')).values_list('doctor_name', 'count')
            ),
            'revenue_today': queryset.filter(
                scheduled_datetime__date=today,
                payment_status='paid'
            ).aggregate(total=Sum('cost'))['total'] or 0,
            'revenue_this_month': queryset.filter(
                scheduled_datetime__month=today.month,
                scheduled_datetime__year=today.year,
                payment_status='paid'
            ).aggregate(total=Sum('cost'))['total'] or 0,
        }
        
        serializer = AppointmentStatsSerializer(stats)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def confirm(self, request, pk=None):
        """Confirm an appointment"""
        appointment = self.get_object()
        appointment.confirm()
        return Response({'message': 'Appointment confirmed successfully'})
    
    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """Mark appointment as completed"""
        appointment = self.get_object()
        appointment.complete()
        return Response({'message': 'Appointment completed successfully'})
    
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Cancel an appointment"""
        appointment = self.get_object()
        reason = request.data.get('reason', '')
        appointment.cancel(reason)
        return Response({'message': 'Appointment cancelled successfully'})
    
    @action(detail=True, methods=['post'])
    def mark_no_show(self, request, pk=None):
        """Mark appointment as no show"""
        appointment = self.get_object()
        appointment.mark_no_show()
        return Response({'message': 'Appointment marked as no show'})
    
    @action(detail=True, methods=['get'])
    def notes(self, request, pk=None):
        """Get appointment notes"""
        appointment = self.get_object()
        notes = appointment.appointment_notes.all()
        
        # Filter private notes based on user
        if not request.user.is_manager():
            notes = notes.filter(
                Q(is_private=False) | Q(created_by=request.user)
            )
        
        serializer = AppointmentNoteSerializer(notes, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def add_note(self, request, pk=None):
        """Add note to appointment"""
        appointment = self.get_object()
        serializer = AppointmentNoteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(appointment=appointment, created_by=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=False, methods=['post'])
    def bulk_action(self, request):
        """Perform bulk actions on appointments"""
        serializer = AppointmentBulkActionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        appointment_ids = serializer.validated_data['appointment_ids']
        action = serializer.validated_data['action']
        reason = serializer.validated_data.get('reason', '')
        
        # Filter appointments based on user permissions
        appointments = self.get_queryset().filter(id__in=appointment_ids)
        
        if not appointments.exists():
            return Response(
                {'error': 'No valid appointments found'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Perform bulk action
        success_count = 0
        for appointment in appointments:
            try:
                if action == 'confirm':
                    appointment.confirm()
                elif action == 'cancel':
                    appointment.cancel(reason)
                elif action == 'complete':
                    appointment.complete()
                elif action == 'mark_no_show':
                    appointment.mark_no_show()
                elif action == 'send_reminder':
                    # This would trigger reminder sending
                    pass
                success_count += 1
            except Exception as e:
                continue
        
        return Response({
            'message': f'Bulk action completed. {success_count} appointments processed.',
            'success_count': success_count,
            'total_count': len(appointment_ids)
        })


class AppointmentTimelineView(generics.GenericAPIView):
    """
    View for getting appointment timeline data
    """
    permission_classes = [permissions.IsAuthenticated, CanViewAllPatients]
    serializer_class = AppointmentTimelineSerializer
    
    def get_queryset(self):
        """Filter appointments based on user role"""
        if self.request.user.is_manager():
            return Appointment.objects.all()
        
        # Admins can only see appointments for their assigned patients
        return Appointment.objects.filter(patient__assigned_admin=self.request.user)
    
    def get(self, request, *args, **kwargs):
        """Get appointment timeline data"""
        now = timezone.now()
        queryset = self.get_queryset()
        
        # Filter by patient if specified
        patient_id = request.query_params.get('patient_id')
        if patient_id:
            queryset = queryset.filter(patient_id=patient_id)
        
        # Categorize appointments
        timeline_data = {
            'overdue': queryset.filter(
                scheduled_datetime__lt=now,
                status__in=['scheduled', 'confirmed']
            ),
            'today': queryset.filter(
                scheduled_datetime__date=now.date(),
                status__in=['scheduled', 'confirmed']
            ),
            'this_week': queryset.filter(
                scheduled_datetime__range=[
                    now + timedelta(days=1),
                    now + timedelta(days=7)
                ],
                status__in=['scheduled', 'confirmed']
            ),
            'upcoming': queryset.filter(
                scheduled_datetime__gt=now + timedelta(days=7),
                status__in=['scheduled', 'confirmed']
            ),
            'past': queryset.filter(
                scheduled_datetime__lt=now,
                status__in=['completed', 'cancelled', 'no_show']
            )
        }
        
        # Serialize the data
        serializer = self.get_serializer(timeline_data)
        return Response(serializer.data)


class AppointmentNoteViewSet(viewsets.ModelViewSet):
    """ViewSet for managing appointment notes"""
    serializer_class = AppointmentNoteSerializer
    permission_classes = [permissions.IsAuthenticated, CanManagePatients]
    filterset_fields = ['note_type', 'is_private', 'appointment']
    search_fields = ['title', 'content']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """Filter notes based on user role and privacy"""
        if self.request.user.is_manager():
            return AppointmentNote.objects.all()
        
        # Admins can only see notes for their assigned patients
        notes = AppointmentNote.objects.filter(
            appointment__patient__assigned_admin=self.request.user
        )
        
        # Filter private notes
        return notes.filter(
            Q(is_private=False) | Q(created_by=self.request.user)
        )
    
    def perform_create(self, serializer):
        """Set created_by to current user"""
        serializer.save(created_by=self.request.user)
    
    def get_permissions(self):
        """Override permissions for read operations"""
        if self.action in ['list', 'retrieve']:
            permission_classes = [permissions.IsAuthenticated, CanViewAllPatients]
        else:
            permission_classes = [permissions.IsAuthenticated, CanManagePatients]
        
        return [permission() for permission in permission_classes]
