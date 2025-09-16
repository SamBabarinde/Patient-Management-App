from rest_framework import serializers
from .models import Patient, PatientDocument
from authentication.serializers import UserSerializer


class PatientSerializer(serializers.ModelSerializer):
    """Serializer for Patient model"""
    full_name = serializers.SerializerMethodField()
    age = serializers.SerializerMethodField()
    age_group = serializers.SerializerMethodField()
    contact_info = serializers.SerializerMethodField()
    contact_display = serializers.SerializerMethodField()
    assigned_admin_info = UserSerializer(source='assigned_admin', read_only=True)
    bmi = serializers.SerializerMethodField()
    bmi_category = serializers.SerializerMethodField()
    risk_level = serializers.SerializerMethodField()
    has_allergies = serializers.SerializerMethodField()
    has_medical_conditions = serializers.SerializerMethodField()
    last_appointment = serializers.SerializerMethodField()
    upcoming_appointments_count = serializers.SerializerMethodField()
    active_medications_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Patient
        fields = [
            'id', 'patient_id', 'first_name', 'last_name', 'full_name', 'age', 'age_group',
            'date_of_birth', 'gender', 'phone_number', 'email', 'address',
            'emergency_contact', 'emergency_phone', 'blood_type', 'height', 'weight',
            'bmi', 'bmi_category', 'allergies', 'has_allergies', 'medical_conditions',
            'has_medical_conditions', 'medical_history', 'family_history', 'notes',
            'current_medications', 'insurance_provider', 'insurance_number', 'photo',
            'assigned_admin', 'assigned_admin_info', 'preferred_contact_method',
            'preferred_language', 'reminder_preferences', 'risk_level',
            'last_appointment', 'upcoming_appointments_count', 'active_medications_count',
            'is_active', 'created_at', 'updated_at', 'contact_info', 'contact_display'
        ]
        read_only_fields = ['id', 'patient_id', 'created_at', 'updated_at']
    
    def get_full_name(self, obj):
        return obj.get_full_name()
    
    def get_age(self, obj):
        return obj.get_age()
    
    def get_age_group(self, obj):
        return obj.get_age_group()
    
    def get_contact_info(self, obj):
        return obj.get_contact_info()
    
    def get_contact_display(self, obj):
        return obj.get_contact_display()
    
    def get_bmi(self, obj):
        return obj.get_bmi()
    
    def get_bmi_category(self, obj):
        return obj.get_bmi_category()
    
    def get_risk_level(self, obj):
        return obj.get_risk_level()
    
    def get_has_allergies(self, obj):
        return obj.has_allergies()
    
    def get_has_medical_conditions(self, obj):
        return obj.has_medical_conditions()
    
    def get_last_appointment(self, obj):
        last_appt = obj.get_last_appointment()
        if last_appt:
            return {
                'id': last_appt.id,
                'doctor_name': last_appt.doctor_name,
                'scheduled_datetime': last_appt.scheduled_datetime,
                'status': last_appt.status
            }
        return None
    
    def get_upcoming_appointments_count(self, obj):
        return obj.get_upcoming_appointments().count()
    
    def get_active_medications_count(self, obj):
        return obj.get_active_medications().count()


class PatientDocumentSerializer(serializers.ModelSerializer):
    """Serializer for PatientDocument model"""
    patient_name = serializers.SerializerMethodField()
    uploaded_by_name = serializers.SerializerMethodField()
    file_size = serializers.SerializerMethodField()
    file_extension = serializers.SerializerMethodField()
    
    class Meta:
        model = PatientDocument
        fields = [
            'id', 'patient', 'patient_name', 'title', 'document_type',
            'file', 'file_size', 'file_extension', 'description',
            'uploaded_by', 'uploaded_by_name', 'uploaded_at', 'is_active'
        ]
        read_only_fields = ['id', 'uploaded_at']
    
    def get_patient_name(self, obj):
        return obj.patient.get_full_name()
    
    def get_uploaded_by_name(self, obj):
        if obj.uploaded_by:
            return obj.uploaded_by.get_display_name()
        return None
    
    def get_file_size(self, obj):
        return obj.get_file_size()
    
    def get_file_extension(self, obj):
        return obj.get_file_extension()


class PatientStatsSerializer(serializers.Serializer):
    """Serializer for patient statistics"""
    total_patients = serializers.IntegerField()
    active_patients = serializers.IntegerField()
    patients_by_gender = serializers.DictField()
    patients_by_age_group = serializers.DictField()
    patients_by_risk_level = serializers.DictField()
    patients_with_allergies = serializers.IntegerField()
    patients_with_medical_conditions = serializers.IntegerField()
    recent_patients = PatientSerializer(many=True)


class PatientSearchSerializer(serializers.Serializer):
    """Serializer for patient search"""
    query = serializers.CharField(max_length=100)
    search_fields = serializers.ListField(
        child=serializers.ChoiceField(choices=[
            'first_name', 'last_name', 'patient_id', 'phone_number', 'email'
        ]),
        required=False
    )
    filters = serializers.DictField(required=False)
    ordering = serializers.CharField(required=False)
    page = serializers.IntegerField(min_value=1, required=False)
    page_size = serializers.IntegerField(min_value=1, max_value=100, required=False)


class PatientCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating new patients"""
    
    class Meta:
        model = Patient
        fields = [
            'first_name', 'last_name', 'date_of_birth', 'gender',
            'phone_number', 'email', 'address', 'emergency_contact',
            'emergency_phone', 'blood_type', 'allergies', 'medical_conditions',
            'current_medications', 'insurance_provider', 'insurance_number',
            'photo', 'assigned_admin', 'preferred_contact_method',
            'preferred_language', 'reminder_preferences'
        ]
    
    def create(self, validated_data):
        # Set assigned_admin to current user if not specified
        if not validated_data.get('assigned_admin'):
            validated_data['assigned_admin'] = self.context['request'].user
        return super().create(validated_data)


class PatientListSerializer(serializers.ModelSerializer):
    """Simplified serializer for patient lists"""
    full_name = serializers.SerializerMethodField()
    age = serializers.SerializerMethodField()
    assigned_admin_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Patient
        fields = [
            'id', 'patient_id', 'full_name', 'age', 'phone_number', 'email',
            'assigned_admin_name', 'is_active', 'created_at'
        ]
    
    def get_full_name(self, obj):
        return obj.get_full_name()
    
    def get_age(self, obj):
        return obj.get_age()
    
    def get_assigned_admin_name(self, obj):
        if obj.assigned_admin:
            return obj.assigned_admin.get_full_name()
        return None
