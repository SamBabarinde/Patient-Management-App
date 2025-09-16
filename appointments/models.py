from django.db import models
from django.contrib.auth import get_user_model
from patients.models import Patient

User = get_user_model()


class Appointment(models.Model):
    """
    Appointment model for scheduling patient visits
    """
    STATUS_CHOICES = [
        ('scheduled', 'Scheduled'),
        ('confirmed', 'Confirmed'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('no_show', 'No Show'),
    ]
    
    APPOINTMENT_TYPE_CHOICES = [
        ('consultation', 'Consultation'),
        ('follow_up', 'Follow-up'),
        ('checkup', 'Checkup'),
        ('emergency', 'Emergency'),
        ('surgery', 'Surgery'),
        ('other', 'Other'),
    ]
    
    patient = models.ForeignKey(
        Patient, 
        on_delete=models.CASCADE,
        related_name='appointments'
    )
    doctor_name = models.CharField(max_length=100)
    appointment_type = models.CharField(
        max_length=50, 
        choices=APPOINTMENT_TYPE_CHOICES,
        default='consultation'
    )
    scheduled_datetime = models.DateTimeField()
    duration = models.IntegerField(
        default=30,
        help_text="Duration in minutes"
    )
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        default='scheduled'
    )
    notes = models.TextField(
        blank=True,
        help_text="Additional notes about the appointment"
    )
    special_instructions = models.TextField(
        blank=True,
        help_text="Special instructions for the patient"
    )
    created_by = models.ForeignKey(
        User, 
        on_delete=models.CASCADE,
        related_name='created_appointments'
    )
    reminder_sent = models.BooleanField(default=False)
    reminder_sent_at = models.DateTimeField(null=True, blank=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    cancellation_reason = models.TextField(blank=True)
    room_number = models.CharField(max_length=20, blank=True)
    cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    payment_status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('paid', 'Paid'),
            ('partial', 'Partial'),
            ('cancelled', 'Cancelled'),
        ],
        default='pending'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'appointments_appointment'
        verbose_name = 'Appointment'
        verbose_name_plural = 'Appointments'
        ordering = ['-scheduled_datetime']
    
    def __str__(self):
        return f"{self.patient.get_full_name()} - {self.doctor_name} ({self.scheduled_datetime})"
    
    def is_overdue(self):
        """Check if appointment is overdue"""
        from django.utils import timezone
        return (self.scheduled_datetime < timezone.now() and 
                self.status in ['scheduled', 'confirmed'])
    
    def is_today(self):
        """Check if appointment is today"""
        from django.utils import timezone
        return self.scheduled_datetime.date() == timezone.now().date()
    
    def is_this_week(self):
        """Check if appointment is this week"""
        from django.utils import timezone
        from datetime import timedelta
        now = timezone.now()
        week_end = now + timedelta(days=7)
        return now < self.scheduled_datetime <= week_end
    
    def get_time_remaining(self):
        """Get time remaining until appointment"""
        from django.utils import timezone
        from datetime import timedelta
        now = timezone.now()
        if self.scheduled_datetime > now:
            return self.scheduled_datetime - now
        return None
    
    def get_duration_display(self):
        """Get duration in human readable format"""
        if self.duration < 60:
            return f"{self.duration} minutes"
        else:
            hours = self.duration // 60
            minutes = self.duration % 60
            if minutes == 0:
                return f"{hours} hour{'s' if hours > 1 else ''}"
            else:
                return f"{hours}h {minutes}m"
    
    def get_status_color(self):
        """Get color code for status"""
        status_colors = {
            'scheduled': 'blue',
            'confirmed': 'green',
            'completed': 'gray',
            'cancelled': 'red',
            'no_show': 'orange',
        }
        return status_colors.get(self.status, 'gray')
    
    def get_priority_level(self):
        """Determine appointment priority"""
        if self.appointment_type == 'emergency':
            return 'High'
        elif self.appointment_type == 'surgery':
            return 'High'
        elif self.is_overdue():
            return 'High'
        elif self.appointment_type == 'follow_up':
            return 'Medium'
        else:
            return 'Low'
    
    def can_be_cancelled(self):
        """Check if appointment can be cancelled"""
        from django.utils import timezone
        from datetime import timedelta
        
        # Can't cancel if already completed or cancelled
        if self.status in ['completed', 'cancelled']:
            return False
        
        # Can't cancel if less than 2 hours before appointment
        if self.scheduled_datetime - timezone.now() < timedelta(hours=2):
            return False
        
        return True
    
    def can_be_rescheduled(self):
        """Check if appointment can be rescheduled"""
        return self.status in ['scheduled', 'confirmed']
    
    def get_patient_contact_info(self):
        """Get patient's preferred contact information"""
        return self.patient.get_contact_info()
    
    def get_appointment_summary(self):
        """Get a summary of the appointment"""
        return {
            'patient': self.patient.get_full_name(),
            'doctor': self.doctor_name,
            'type': self.get_appointment_type_display(),
            'date': self.scheduled_datetime.strftime('%B %d, %Y'),
            'time': self.scheduled_datetime.strftime('%I:%M %p'),
            'duration': self.get_duration_display(),
            'status': self.get_status_display(),
            'room': self.room_number or 'TBD',
        }
    
    def mark_reminder_sent(self):
        """Mark reminder as sent"""
        from django.utils import timezone
        self.reminder_sent = True
        self.reminder_sent_at = timezone.now()
        self.save(update_fields=['reminder_sent', 'reminder_sent_at'])
    
    def confirm(self):
        """Confirm the appointment"""
        from django.utils import timezone
        self.status = 'confirmed'
        self.confirmed_at = timezone.now()
        self.save(update_fields=['status', 'confirmed_at'])
    
    def complete(self):
        """Mark appointment as completed"""
        from django.utils import timezone
        self.status = 'completed'
        self.completed_at = timezone.now()
        self.save(update_fields=['status', 'completed_at'])
    
    def cancel(self, reason=''):
        """Cancel the appointment"""
        from django.utils import timezone
        self.status = 'cancelled'
        self.cancelled_at = timezone.now()
        self.cancellation_reason = reason
        self.save(update_fields=['status', 'cancelled_at', 'cancellation_reason'])
    
    def mark_no_show(self):
        """Mark appointment as no show"""
        from django.utils import timezone
        self.status = 'no_show'
        self.save(update_fields=['status'])


class AppointmentNote(models.Model):
    """
    Model for storing appointment notes and observations
    """
    NOTE_TYPE_CHOICES = [
        ('general', 'General Note'),
        ('symptom', 'Symptom'),
        ('diagnosis', 'Diagnosis'),
        ('treatment', 'Treatment'),
        ('prescription', 'Prescription'),
        ('follow_up', 'Follow-up'),
        ('vital', 'Vital Signs'),
        ('other', 'Other'),
    ]
    
    appointment = models.ForeignKey(
        Appointment,
        on_delete=models.CASCADE,
        related_name='appointment_notes'
    )
    note_type = models.CharField(
        max_length=20,
        choices=NOTE_TYPE_CHOICES,
        default='general'
    )
    title = models.CharField(max_length=200)
    content = models.TextField()
    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='created_appointment_notes'
    )
    is_private = models.BooleanField(
        default=False,
        help_text="Private notes are only visible to the creator"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'appointments_appointment_note'
        verbose_name = 'Appointment Note'
        verbose_name_plural = 'Appointment Notes'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.appointment} - {self.title}"
    
    def can_be_viewed_by(self, user):
        """Check if user can view this note"""
        if not self.is_private:
            return True
        return self.created_by == user or user.is_manager()
    
    def can_be_edited_by(self, user):
        """Check if user can edit this note"""
        return self.created_by == user or user.is_manager()
