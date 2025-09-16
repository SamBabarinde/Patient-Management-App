from django.contrib import admin
from .models import Hospital


@admin.register(Hospital)
class HospitalAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'phone', 'email', 'is_active', 'created_at'
    ]
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'address', 'phone', 'email']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'address', 'phone', 'email', 'website', 'logo')
        }),
        ('Reminder Settings', {
            'fields': ('appointment_reminder_hours', 'medication_reminder_minutes'),
            'classes': ('collapse',)
        }),
        ('Business Hours', {
            'fields': ('opening_time', 'closing_time', 'working_days'),
            'classes': ('collapse',)
        }),
        ('System Information', {
            'fields': ('is_active', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
