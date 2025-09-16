from django.db import models


class Hospital(models.Model):
    """
    Hospital settings and information model
    """
    name = models.CharField(max_length=200, unique=True)
    address = models.TextField()
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    website = models.URLField(blank=True)
    logo = models.ImageField(upload_to='hospital_logos/', blank=True, null=True)
    
    # Reminder settings
    appointment_reminder_hours = models.IntegerField(
        default=24,
        help_text="Hours before appointment to send reminder"
    )
    medication_reminder_minutes = models.IntegerField(
        default=30,
        help_text="Minutes before medication time to send reminder"
    )
    
    # Business hours
    opening_time = models.TimeField(default='09:00')
    closing_time = models.TimeField(default='17:00')
    working_days = models.JSONField(
        default=list,
        help_text="List of working days (0=Monday, 6=Sunday)"
    )
    
    # System settings
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'hospital_hospital'
        verbose_name = 'Hospital'
        verbose_name_plural = 'Hospitals'
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        # Ensure only one active hospital
        if self.is_active:
            Hospital.objects.filter(is_active=True).update(is_active=False)
        super().save(*args, **kwargs)
