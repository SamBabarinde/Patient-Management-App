from rest_framework import serializers
from .models import Medication, MedicationInteraction
from patients.serializers import PatientListSerializer
from authentication.serializers import UserSerializer


class MedicationSerializer(serializers.ModelSerializer):
    """Serializer for Medication model"""
    patient_info = PatientListSerializer(source='patient', read_only=True)
    prescribed_by_info = UserSerializer(source='prescribed_by_user', read_only=True)
    is_current = serializers.SerializerMethodField()
    reminder_time_actual = serializers.SerializerMethodField()
    dosage_display = serializers.SerializerMethodField()
    frequency_display = serializers.SerializerMethodField()
    duration_days = serializers.SerializerMethodField()
    days_remaining = serializers.SerializerMethodField()
    is_about_to_expire = serializers.SerializerMethodField()
    total_cost = serializers.SerializerMethodField()
    medication_summary = serializers.SerializerMethodField()
    can_be_taken_now = serializers.SerializerMethodField()
    next_dose_time = serializers.SerializerMethodField()
    
    class Meta:
        model = Medication
        fields = [
            'id', 'patient', 'patient_info', 'drug_name', 'generic_name', 'dosage',
            'dosage_display', 'medication_type', 'frequency', 'frequency_display',
            'quantity', 'total_quantity', 'start_date', 'end_date', 'duration_days',
            'days_remaining', 'is_about_to_expire', 'instructions', 'side_effects',
            'contraindications', 'prescribed_by', 'prescribed_by_user', 'prescribed_by_info',
            'is_active', 'reminder_time', 'reminder_time_actual', 'reminder_enabled',
            'cost_per_unit', 'total_cost', 'is_current', 'can_be_taken_now',
            'next_dose_time', 'medication_summary', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_is_current(self, obj):
        return obj.is_current()
    
    def get_reminder_time_actual(self, obj):
        return obj.get_reminder_time()
    
    def get_dosage_display(self, obj):
        return obj.get_dosage_display()
    
    def get_frequency_display(self, obj):
        return obj.get_frequency_display()
    
    def get_duration_days(self, obj):
        return obj.get_duration_days()
    
    def get_days_remaining(self, obj):
        return obj.get_days_remaining()
    
    def get_is_about_to_expire(self, obj):
        return obj.is_about_to_expire()
    
    def get_total_cost(self, obj):
        return obj.get_total_cost()
    
    def get_medication_summary(self, obj):
        return obj.get_medication_summary()
    
    def get_can_be_taken_now(self, obj):
        return obj.can_be_taken_now()
    
    def get_next_dose_time(self, obj):
        next_dose = obj.get_next_dose_time()
        if next_dose:
            return next_dose.isoformat()
        return None


class MedicationCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating new medications"""
    
    class Meta:
        model = Medication
        fields = [
            'patient', 'drug_name', 'generic_name', 'dosage', 'medication_type',
            'frequency', 'quantity', 'total_quantity', 'start_date', 'end_date',
            'instructions', 'side_effects', 'contraindications', 'prescribed_by',
            'prescribed_by_user', 'is_active', 'reminder_time', 'reminder_enabled',
            'cost_per_unit', 'total_cost'
        ]
    
    def create(self, validated_data):
        # Set prescribed_by_user to current user if not specified
        if not validated_data.get('prescribed_by_user'):
            validated_data['prescribed_by_user'] = self.context['request'].user
        return super().create(validated_data)


class MedicationInteractionSerializer(serializers.ModelSerializer):
    """Serializer for MedicationInteraction model"""
    medication1_name = serializers.SerializerMethodField()
    medication2_name = serializers.SerializerMethodField()
    severity_color = serializers.SerializerMethodField()
    
    class Meta:
        model = MedicationInteraction
        fields = [
            'id', 'medication1', 'medication1_name', 'medication2', 'medication2_name',
            'severity', 'severity_color', 'description', 'recommendation', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']
    
    def get_medication1_name(self, obj):
        return obj.medication1.drug_name
    
    def get_medication2_name(self, obj):
        return obj.medication2.drug_name
    
    def get_severity_color(self, obj):
        return obj.get_severity_color()


class MedicationStatsSerializer(serializers.Serializer):
    """Serializer for medication statistics"""
    total_medications = serializers.IntegerField()
    active_medications = serializers.IntegerField()
    medications_by_frequency = serializers.DictField()
    medications_by_type = serializers.DictField()
    expiring_soon = serializers.IntegerField()
    total_cost = serializers.DecimalField(max_digits=10, decimal_places=2)
    interactions_count = serializers.IntegerField()


class MedicationSearchSerializer(serializers.Serializer):
    """Serializer for medication search"""
    query = serializers.CharField(max_length=100)
    search_fields = serializers.ListField(
        child=serializers.ChoiceField(choices=[
            'drug_name', 'generic_name', 'prescribed_by'
        ]),
        required=False
    )
    filters = serializers.DictField(required=False)
    ordering = serializers.CharField(required=False)
    page = serializers.IntegerField(min_value=1, required=False)
    page_size = serializers.IntegerField(min_value=1, max_value=100, required=False)
