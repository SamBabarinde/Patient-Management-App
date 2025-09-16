from rest_framework import serializers
from .models import Hospital


class HospitalSerializer(serializers.ModelSerializer):
    """Serializer for Hospital model"""
    
    class Meta:
        model = Hospital
        fields = [
            'id', 'name', 'address', 'phone', 'email', 'website', 'logo',
            'appointment_reminder_hours', 'medication_reminder_minutes',
            'opening_time', 'closing_time', 'working_days', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
