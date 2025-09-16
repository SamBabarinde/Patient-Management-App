from rest_framework import serializers
from .models import Appointment, AppointmentNote
from patients.serializers import PatientListSerializer
from authentication.serializers import UserSerializer


class AppointmentSerializer(serializers.ModelSerializer):
    """Serializer for Appointment model"""
    patient_info = PatientListSerializer(source='patient', read_only=True)
    created_by_info = UserSerializer(source='created_by', read_only=True)
    time_remaining = serializers.SerializerMethodField()
    is_overdue = serializers.SerializerMethodField()
    is_today = serializers.SerializerMethodField()
    is_this_week = serializers.SerializerMethodField()
    duration_display = serializers.SerializerMethodField()
    status_color = serializers.SerializerMethodField()
    priority_level = serializers.SerializerMethodField()
    can_be_cancelled = serializers.SerializerMethodField()
    can_be_rescheduled = serializers.SerializerMethodField()
    appointment_summary = serializers.SerializerMethodField()
    
    class Meta:
        model = Appointment
        fields = [
            'id', 'patient', 'patient_info', 'doctor_name', 'appointment_type',
            'scheduled_datetime', 'duration', 'duration_display', 'status', 'status_color',
            'notes', 'special_instructions', 'room_number', 'cost', 'payment_status',
            'created_by', 'created_by_info', 'reminder_sent', 'reminder_sent_at',
            'confirmed_at', 'completed_at', 'cancelled_at', 'cancellation_reason',
            'time_remaining', 'is_overdue', 'is_today', 'is_this_week',
            'priority_level', 'can_be_cancelled', 'can_be_rescheduled',
            'appointment_summary', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_by', 'created_at', 'updated_at']
    
    def get_time_remaining(self, obj):
        time_remaining = obj.get_time_remaining()
        if time_remaining:
            return str(time_remaining)
        return None
    
    def get_is_overdue(self, obj):
        return obj.is_overdue()
    
    def get_is_today(self, obj):
        return obj.is_today()
    
    def get_is_this_week(self, obj):
        return obj.is_this_week()
    
    def get_duration_display(self, obj):
        return obj.get_duration_display()
    
    def get_status_color(self, obj):
        return obj.get_status_color()
    
    def get_priority_level(self, obj):
        return obj.get_priority_level()
    
    def get_can_be_cancelled(self, obj):
        return obj.can_be_cancelled()
    
    def get_can_be_rescheduled(self, obj):
        return obj.can_be_rescheduled()
    
    def get_appointment_summary(self, obj):
        return obj.get_appointment_summary()


class AppointmentCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating new appointments"""
    
    class Meta:
        model = Appointment
        fields = [
            'patient', 'doctor_name', 'appointment_type', 'scheduled_datetime',
            'duration', 'status', 'notes', 'special_instructions'
        ]
    
    def create(self, validated_data):
        validated_data['created_by'] = self.context['request'].user
        return super().create(validated_data)


class AppointmentNoteSerializer(serializers.ModelSerializer):
    """Serializer for AppointmentNote model"""
    created_by_info = UserSerializer(source='created_by', read_only=True)
    
    class Meta:
        model = AppointmentNote
        fields = [
            'id', 'appointment', 'note_type', 'title', 'content',
            'created_by', 'created_by_info', 'is_private', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_by', 'created_at', 'updated_at']
    
    def create(self, validated_data):
        validated_data['created_by'] = self.context['request'].user
        return super().create(validated_data)


class AppointmentTimelineSerializer(serializers.Serializer):
    """Serializer for appointment timeline data"""
    overdue = AppointmentSerializer(many=True)
    today = AppointmentSerializer(many=True)
    this_week = AppointmentSerializer(many=True)
    upcoming = AppointmentSerializer(many=True)
    past = AppointmentSerializer(many=True)


class AppointmentStatsSerializer(serializers.Serializer):
    """Serializer for appointment statistics"""
    total_appointments = serializers.IntegerField()
    today_appointments = serializers.IntegerField()
    overdue_appointments = serializers.IntegerField()
    appointments_by_status = serializers.DictField()
    appointments_by_type = serializers.DictField()
    appointments_by_doctor = serializers.DictField()
    revenue_today = serializers.DecimalField(max_digits=10, decimal_places=2)
    revenue_this_month = serializers.DecimalField(max_digits=10, decimal_places=2)


class AppointmentBulkActionSerializer(serializers.Serializer):
    """Serializer for bulk appointment actions"""
    appointment_ids = serializers.ListField(
        child=serializers.IntegerField(),
        min_length=1
    )
    action = serializers.ChoiceField(choices=[
        'confirm', 'cancel', 'complete', 'mark_no_show', 'send_reminder'
    ])
    reason = serializers.CharField(required=False, allow_blank=True)
