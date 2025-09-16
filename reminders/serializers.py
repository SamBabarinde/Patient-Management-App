from rest_framework import serializers
from .models import Reminder
from patients.serializers import PatientListSerializer
from appointments.serializers import AppointmentSerializer
from medications.serializers import MedicationSerializer


class ReminderSerializer(serializers.ModelSerializer):
    """Serializer for Reminder model"""
    patient_info = PatientListSerializer(source='patient', read_only=True)
    appointment_info = AppointmentSerializer(source='appointment', read_only=True)
    medication_info = MedicationSerializer(source='medication', read_only=True)
    sent_by_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Reminder
        fields = [
            'id', 'reminder_type', 'patient', 'patient_info', 'appointment',
            'appointment_info', 'medication', 'medication_info', 'message',
            'channel', 'status', 'sent_at', 'delivered_at', 'error_message',
            'sent_by', 'sent_by_name', 'created_at'
        ]
        read_only_fields = ['id', 'created_at', 'sent_at', 'delivered_at']
    
    def get_sent_by_name(self, obj):
        if obj.sent_by:
            return obj.sent_by.get_full_name()
        return None


class SendReminderSerializer(serializers.Serializer):
    """Serializer for sending reminders"""
    patient_id = serializers.IntegerField()
    reminder_type = serializers.ChoiceField(choices=Reminder.REMINDER_TYPE_CHOICES)
    appointment_id = serializers.IntegerField(required=False, allow_null=True)
    medication_id = serializers.IntegerField(required=False, allow_null=True)
    channel = serializers.ChoiceField(choices=Reminder.CHANNEL_CHOICES)
    custom_message = serializers.CharField(required=False, allow_blank=True)
    
    def validate(self, attrs):
        reminder_type = attrs.get('reminder_type')
        appointment_id = attrs.get('appointment_id')
        medication_id = attrs.get('medication_id')
        
        if reminder_type == 'appointment' and not appointment_id:
            raise serializers.ValidationError("appointment_id is required for appointment reminders")
        
        if reminder_type == 'medication' and not medication_id:
            raise serializers.ValidationError("medication_id is required for medication reminders")
        
        return attrs
