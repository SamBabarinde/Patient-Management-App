from django.contrib import admin
from .models import Patient


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = [
        'patient_id', 'get_full_name', 'phone_number', 'email', 
        'assigned_admin', 'is_active', 'created_at'
    ]
    list_filter = [
        'gender', 'blood_type', 'is_active', 'assigned_admin', 
        'preferred_contact_method', 'created_at'
    ]
    search_fields = [
        'patient_id', 'first_name', 'last_name', 'phone_number', 
        'email', 'emergency_contact'
    ]
    readonly_fields = ['patient_id', 'created_at', 'updated_at']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': (
                'patient_id', 'first_name', 'last_name', 'date_of_birth', 
                'gender', 'photo'
            )
        }),
        ('Contact Information', {
            'fields': (
                'phone_number', 'email', 'address', 'emergency_contact', 
                'emergency_phone'
            )
        }),
        ('Medical Information', {
            'fields': (
                'blood_type', 'allergies', 'medical_conditions', 
                'current_medications'
            ),
            'classes': ('collapse',)
        }),
        ('Insurance Information', {
            'fields': ('insurance_provider', 'insurance_number'),
            'classes': ('collapse',)
        }),
        ('System Information', {
            'fields': (
                'assigned_admin', 'preferred_contact_method', 
                'preferred_language', 'reminder_preferences', 'is_active'
            ),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_full_name(self, obj):
        return obj.get_full_name()
    get_full_name.short_description = 'Full Name'
