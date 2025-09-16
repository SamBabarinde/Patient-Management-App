from django.contrib import admin
from .models import Appointment


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = [
        'patient', 'doctor_name', 'appointment_type', 'scheduled_datetime',
        'status', 'created_by', 'reminder_sent', 'created_at'
    ]
    list_filter = [
        'status', 'appointment_type', 'reminder_sent', 'created_by', 'created_at'
    ]
    search_fields = [
        'patient__first_name', 'patient__last_name', 'patient__patient_id',
        'doctor_name'
    ]
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-scheduled_datetime']
    
    fieldsets = (
        ('Appointment Details', {
            'fields': (
                'patient', 'doctor_name', 'appointment_type', 
                'scheduled_datetime', 'duration', 'status'
            )
        }),
        ('Additional Information', {
            'fields': ('notes', 'special_instructions'),
            'classes': ('collapse',)
        }),
        ('System Information', {
            'fields': ('created_by', 'reminder_sent', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def save_model(self, request, obj, form, change):
        if not change:  # If creating new appointment
            obj.created_by = request.user
        super().save_model(request, obj, form, change)
