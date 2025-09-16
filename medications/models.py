from django.db import models
from django.contrib.auth import get_user_model
from patients.models import Patient

User = get_user_model()


class Medication(models.Model):
    """
    Medication model for tracking patient medications
    """
    FREQUENCY_CHOICES = [
        ('once_daily', 'Once Daily'),
        ('twice_daily', 'Twice Daily'),
        ('three_times_daily', 'Three Times Daily'),
        ('four_times_daily', 'Four Times Daily'),
        ('every_6_hours', 'Every 6 Hours'),
        ('every_8_hours', 'Every 8 Hours'),
        ('every_12_hours', 'Every 12 Hours'),
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
        ('as_needed', 'As Needed'),
    ]
    
    MEDICATION_TYPE_CHOICES = [
        ('tablet', 'Tablet'),
        ('capsule', 'Capsule'),
        ('liquid', 'Liquid'),
        ('injection', 'Injection'),
        ('cream', 'Cream'),
        ('ointment', 'Ointment'),
        ('drops', 'Drops'),
        ('inhaler', 'Inhaler'),
        ('patch', 'Patch'),
        ('other', 'Other'),
    ]
    
    patient = models.ForeignKey(
        Patient, 
        on_delete=models.CASCADE,
        related_name='medications'
    )
    drug_name = models.CharField(max_length=100)
    generic_name = models.CharField(max_length=100, blank=True)
    dosage = models.CharField(max_length=50)
    medication_type = models.CharField(
        max_length=20,
        choices=MEDICATION_TYPE_CHOICES,
        default='tablet'
    )
    frequency = models.CharField(
        max_length=20, 
        choices=FREQUENCY_CHOICES,
        default='once_daily'
    )
    quantity = models.PositiveIntegerField(default=1, help_text="Quantity per dose")
    total_quantity = models.PositiveIntegerField(null=True, blank=True, help_text="Total quantity prescribed")
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    instructions = models.TextField(
        help_text="Specific instructions for taking the medication"
    )
    side_effects = models.TextField(blank=True, help_text="Known side effects")
    contraindications = models.TextField(blank=True, help_text="Contraindications")
    prescribed_by = models.CharField(max_length=100)
    prescribed_by_user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='prescribed_medications'
    )
    is_active = models.BooleanField(default=True)
    reminder_time = models.TimeField(
        help_text="Time to send reminder (30 minutes before taking)"
    )
    reminder_enabled = models.BooleanField(default=True)
    cost_per_unit = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    total_cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'medications_medication'
        verbose_name = 'Medication'
        verbose_name_plural = 'Medications'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.drug_name} - {self.patient.get_full_name()}"
    
    def is_current(self):
        """Check if medication is currently active"""
        from django.utils import timezone
        today = timezone.now().date()
        return (self.is_active and 
                self.start_date <= today and 
                (not self.end_date or self.end_date >= today))
    
    def get_reminder_time(self):
        """Get the actual reminder time (30 minutes before taking)"""
        from datetime import timedelta
        return (self.reminder_time - timedelta(minutes=30)).time()
    
    def get_dosage_display(self):
        """Get formatted dosage display"""
        return f"{self.quantity} {self.get_medication_type_display()}{'s' if self.quantity > 1 else ''} - {self.dosage}"
    
    def get_frequency_display(self):
        """Get human-readable frequency"""
        frequency_map = {
            'once_daily': 'Once daily',
            'twice_daily': 'Twice daily',
            'three_times_daily': 'Three times daily',
            'four_times_daily': 'Four times daily',
            'every_6_hours': 'Every 6 hours',
            'every_8_hours': 'Every 8 hours',
            'every_12_hours': 'Every 12 hours',
            'weekly': 'Weekly',
            'monthly': 'Monthly',
            'as_needed': 'As needed',
        }
        return frequency_map.get(self.frequency, self.frequency)
    
    def get_duration_days(self):
        """Get medication duration in days"""
        if not self.end_date:
            return None
        return (self.end_date - self.start_date).days
    
    def get_days_remaining(self):
        """Get days remaining for medication"""
        from django.utils import timezone
        if not self.end_date:
            return None
        today = timezone.now().date()
        if self.end_date < today:
            return 0
        return (self.end_date - today).days
    
    def is_about_to_expire(self, days=7):
        """Check if medication is about to expire"""
        days_remaining = self.get_days_remaining()
        return days_remaining is not None and days_remaining <= days
    
    def get_total_cost(self):
        """Calculate total cost if not set"""
        if self.total_cost:
            return self.total_cost
        if self.cost_per_unit and self.total_quantity:
            return self.cost_per_unit * self.total_quantity
        return None
    
    def get_medication_summary(self):
        """Get a summary of the medication"""
        return {
            'drug_name': self.drug_name,
            'generic_name': self.generic_name or 'N/A',
            'dosage': self.get_dosage_display(),
            'frequency': self.get_frequency_display(),
            'start_date': self.start_date.strftime('%B %d, %Y'),
            'end_date': self.end_date.strftime('%B %d, %Y') if self.end_date else 'Ongoing',
            'prescribed_by': self.prescribed_by,
            'is_active': self.is_active,
            'reminder_time': self.reminder_time.strftime('%I:%M %p'),
        }
    
    def can_be_taken_now(self):
        """Check if medication can be taken now"""
        from django.utils import timezone
        from datetime import timedelta
        
        if not self.is_current() or not self.reminder_enabled:
            return False
        
        now = timezone.now().time()
        reminder_time = self.get_reminder_time()
        
        # Check if current time is within 1 hour of reminder time
        time_diff = abs((now.hour * 60 + now.minute) - (reminder_time.hour * 60 + reminder_time.minute))
        return time_diff <= 60  # Within 1 hour
    
    def get_next_dose_time(self):
        """Get next dose time based on frequency"""
        from django.utils import timezone
        from datetime import timedelta
        
        now = timezone.now()
        today = now.date()
        reminder_time = self.reminder_time
        
        # Calculate next dose based on frequency
        if self.frequency == 'once_daily':
            next_dose = datetime.combine(today, reminder_time)
            if next_dose <= now:
                next_dose += timedelta(days=1)
        elif self.frequency == 'twice_daily':
            # Assume 12 hours apart
            next_dose = datetime.combine(today, reminder_time)
            if next_dose <= now:
                next_dose += timedelta(hours=12)
        elif self.frequency == 'three_times_daily':
            # Assume 8 hours apart
            next_dose = datetime.combine(today, reminder_time)
            if next_dose <= now:
                next_dose += timedelta(hours=8)
        elif self.frequency == 'four_times_daily':
            # Assume 6 hours apart
            next_dose = datetime.combine(today, reminder_time)
            if next_dose <= now:
                next_dose += timedelta(hours=6)
        else:
            # Default to daily
            next_dose = datetime.combine(today, reminder_time)
            if next_dose <= now:
                next_dose += timedelta(days=1)
        
        return next_dose


class MedicationInteraction(models.Model):
    """
    Model for tracking drug interactions
    """
    SEVERITY_CHOICES = [
        ('minor', 'Minor'),
        ('moderate', 'Moderate'),
        ('major', 'Major'),
        ('severe', 'Severe'),
    ]
    
    medication1 = models.ForeignKey(
        Medication,
        on_delete=models.CASCADE,
        related_name='interactions_as_first'
    )
    medication2 = models.ForeignKey(
        Medication,
        on_delete=models.CASCADE,
        related_name='interactions_as_second'
    )
    severity = models.CharField(
        max_length=20,
        choices=SEVERITY_CHOICES,
        default='minor'
    )
    description = models.TextField()
    recommendation = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'medications_medication_interaction'
        verbose_name = 'Medication Interaction'
        verbose_name_plural = 'Medication Interactions'
        unique_together = ['medication1', 'medication2']
    
    def __str__(self):
        return f"{self.medication1.drug_name} + {self.medication2.drug_name} - {self.severity}"
    
    def get_severity_color(self):
        """Get color code for severity"""
        severity_colors = {
            'minor': 'green',
            'moderate': 'yellow',
            'major': 'orange',
            'severe': 'red',
        }
        return severity_colors.get(self.severity, 'gray')
