from django.contrib import admin
from .models import Medication


@admin.register(Medication)
class MedicationAdmin(admin.ModelAdmin):
    list_display = [
        'drug_name', 'patient', 'dosage', 'frequency', 'is_active',
        'start_date', 'end_date', 'prescribed_by', 'created_at'
    ]
    list_filter = [
        'frequency', 'is_active', 'prescribed_by', 'created_at'
    ]
    search_fields = [
        'drug_name', 'patient__first_name', 'patient__last_name',
        'patient__patient_id', 'prescribed_by'
    ]
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Medication Details', {
            'fields': (
                'patient', 'drug_name', 'dosage', 'frequency', 
                'start_date', 'end_date', 'is_active'
            )
        }),
        ('Instructions & Prescription', {
            'fields': ('instructions', 'prescribed_by'),
            'classes': ('collapse',)
        }),
        ('Reminder Settings', {
            'fields': ('reminder_time',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
