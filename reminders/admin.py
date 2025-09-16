from django.contrib import admin
from .models import Reminder


@admin.register(Reminder)
class ReminderAdmin(admin.ModelAdmin):
    list_display = [
        'reminder_type', 'patient', 'channel', 'status', 'sent_at',
        'sent_by', 'created_at'
    ]
    list_filter = [
        'reminder_type', 'channel', 'status', 'sent_by', 'created_at'
    ]
    search_fields = [
        'patient__first_name', 'patient__last_name', 'patient__patient_id',
        'message'
    ]
    readonly_fields = ['created_at', 'sent_at', 'delivered_at']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Reminder Details', {
            'fields': (
                'reminder_type', 'patient', 'appointment', 'medication',
                'message', 'channel', 'status'
            )
        }),
        ('Delivery Information', {
            'fields': ('sent_at', 'delivered_at', 'error_message'),
            'classes': ('collapse',)
        }),
        ('System Information', {
            'fields': ('sent_by', 'created_at'),
            'classes': ('collapse',)
        }),
    )
