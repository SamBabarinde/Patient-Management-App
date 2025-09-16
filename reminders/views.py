from rest_framework import viewsets, generics, permissions, status
from rest_framework.response import Response
from .models import Reminder
from .serializers import ReminderSerializer, SendReminderSerializer
from .tasks import send_reminder_task
from authentication.permissions import CanSendReminders


class ReminderViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing reminders (read-only)
    """
    queryset = Reminder.objects.all()
    serializer_class = ReminderSerializer
    permission_classes = [permissions.IsAuthenticated, CanSendReminders]
    filterset_fields = ['reminder_type', 'channel', 'status', 'patient']
    search_fields = ['patient__first_name', 'patient__last_name', 'message']
    ordering = ['-created_at']


class SendReminderView(generics.GenericAPIView):
    """
    View for sending reminders
    """
    serializer_class = SendReminderSerializer
    permission_classes = [permissions.IsAuthenticated, CanSendReminders]
    
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Get the validated data
        patient_id = serializer.validated_data['patient_id']
        reminder_type = serializer.validated_data['reminder_type']
        channel = serializer.validated_data['channel']
        custom_message = serializer.validated_data.get('custom_message', '')
        
        # Create reminder record
        reminder_data = {
            'reminder_type': reminder_type,
            'patient_id': patient_id,
            'channel': channel,
            'sent_by': request.user,
        }
        
        if reminder_type == 'appointment':
            reminder_data['appointment_id'] = serializer.validated_data['appointment_id']
        elif reminder_type == 'medication':
            reminder_data['medication_id'] = serializer.validated_data['medication_id']
        
        # Create reminder object
        reminder = Reminder.objects.create(**reminder_data)
        
        # Send reminder asynchronously
        send_reminder_task.delay(reminder.id, custom_message)
        
        return Response({
            'message': 'Reminder queued for sending',
            'reminder_id': reminder.id
        }, status=status.HTTP_201_CREATED)
