from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import RegexValidator
import uuid

User = get_user_model()


class Patient(models.Model):
    """
    Patient model with comprehensive information
    """
    GENDER_CHOICES = [
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
    ]
    
    BLOOD_TYPE_CHOICES = [
        ('A+', 'A+'),
        ('A-', 'A-'),
        ('B+', 'B+'),
        ('B-', 'B-'),
        ('AB+', 'AB+'),
        ('AB-', 'AB-'),
        ('O+', 'O+'),
        ('O-', 'O-'),
    ]
    
    CONTACT_METHOD_CHOICES = [
        ('phone', 'Phone'),
        ('email', 'Email'),
        ('sms', 'SMS'),
        ('whatsapp', 'WhatsApp'),
    ]
    
    # Basic Information
    patient_id = models.CharField(
        max_length=20, 
        unique=True, 
        default=lambda: f"PAT{str(uuid.uuid4())[:8].upper()}"
    )
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    
    # Contact Information
    phone_regex = RegexValidator(
        regex=r'^\+?1?\d{9,15}$',
        message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
    )
    phone_number = models.CharField(validators=[phone_regex], max_length=17, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField()
    
    # Emergency Contact
    emergency_contact = models.CharField(max_length=100)
    emergency_phone = models.CharField(validators=[phone_regex], max_length=17)
    
    # Medical Information
    blood_type = models.CharField(max_length=5, choices=BLOOD_TYPE_CHOICES, blank=True)
    height = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text="Height in cm")
    weight = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text="Weight in kg")
    allergies = models.TextField(blank=True, help_text="List any known allergies")
    medical_conditions = models.TextField(blank=True, help_text="Current medical conditions")
    current_medications = models.TextField(blank=True, help_text="Current medications being taken")
    medical_history = models.TextField(blank=True, help_text="Previous medical history")
    family_history = models.TextField(blank=True, help_text="Family medical history")
    notes = models.TextField(blank=True, help_text="Additional notes about the patient")
    
    # Insurance Information
    insurance_provider = models.CharField(max_length=100, blank=True)
    insurance_number = models.CharField(max_length=50, blank=True)
    
    # System Information
    photo = models.ImageField(upload_to='patient_photos/', blank=True, null=True)
    assigned_admin = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='assigned_patients',
        help_text="Admin user assigned to this patient"
    )
    
    # Communication Preferences
    preferred_contact_method = models.CharField(
        max_length=20, 
        choices=CONTACT_METHOD_CHOICES,
        default='phone'
    )
    preferred_language = models.CharField(max_length=10, default='en')
    reminder_preferences = models.JSONField(
        default=dict,
        help_text="Custom reminder preferences"
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'patients_patient'
        verbose_name = 'Patient'
        verbose_name_plural = 'Patients'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.get_full_name()} ({self.patient_id})"
    
    def get_full_name(self):
        """Return the first_name plus the last_name, with a space in between."""
        full_name = f"{self.first_name} {self.last_name}"
        return full_name.strip()
    
    def get_age(self):
        """Calculate patient's age"""
        from datetime import date
        today = date.today()
        return today.year - self.date_of_birth.year - (
            (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
        )
    
    def get_contact_info(self):
        """Get primary contact information"""
        if self.preferred_contact_method == 'phone':
            return self.phone_number
        elif self.preferred_contact_method == 'email':
            return self.email
        return self.phone_number  # Default to phone
    
    def can_be_managed_by(self, user):
        """Check if user can manage this patient"""
        if user.is_manager():
            return True
        return self.assigned_admin == user
    
    def get_bmi(self):
        """Calculate BMI if height and weight are available"""
        if self.height and self.weight:
            height_m = float(self.height) / 100  # Convert cm to m
            return round(float(self.weight) / (height_m ** 2), 1)
        return None
    
    def get_bmi_category(self):
        """Get BMI category"""
        bmi = self.get_bmi()
        if bmi is None:
            return "Unknown"
        elif bmi < 18.5:
            return "Underweight"
        elif bmi < 25:
            return "Normal"
        elif bmi < 30:
            return "Overweight"
        else:
            return "Obese"
    
    def get_age_group(self):
        """Get age group category"""
        age = self.get_age()
        if age < 18:
            return "Minor"
        elif age < 65:
            return "Adult"
        else:
            return "Senior"
    
    def has_allergies(self):
        """Check if patient has any allergies"""
        return bool(self.allergies and self.allergies.strip())
    
    def has_medical_conditions(self):
        """Check if patient has any medical conditions"""
        return bool(self.medical_conditions and self.medical_conditions.strip())
    
    def get_risk_level(self):
        """Determine patient risk level based on medical conditions"""
        if not self.has_medical_conditions():
            return "Low"
        
        high_risk_conditions = [
            'diabetes', 'heart disease', 'hypertension', 'cancer',
            'stroke', 'kidney disease', 'liver disease'
        ]
        
        conditions_lower = self.medical_conditions.lower()
        if any(condition in conditions_lower for condition in high_risk_conditions):
            return "High"
        
        return "Medium"
    
    def get_last_appointment(self):
        """Get the most recent appointment"""
        return self.appointments.filter(
            status__in=['completed', 'cancelled', 'no_show']
        ).order_by('-scheduled_datetime').first()
    
    def get_upcoming_appointments(self):
        """Get upcoming appointments"""
        from django.utils import timezone
        return self.appointments.filter(
            scheduled_datetime__gt=timezone.now(),
            status__in=['scheduled', 'confirmed']
        ).order_by('scheduled_datetime')
    
    def get_active_medications(self):
        """Get currently active medications"""
        from django.utils import timezone
        today = timezone.now().date()
        return self.medications.filter(
            is_active=True,
            start_date__lte=today,
            end_date__gte=today
        )
    
    def get_contact_display(self):
        """Get formatted contact information for display"""
        contact_info = []
        if self.phone_number:
            contact_info.append(f"Phone: {self.phone_number}")
        if self.email:
            contact_info.append(f"Email: {self.email}")
        return " | ".join(contact_info)


class PatientDocument(models.Model):
    """
    Model for storing patient documents
    """
    DOCUMENT_TYPE_CHOICES = [
        ('id', 'ID Document'),
        ('insurance', 'Insurance Card'),
        ('medical_report', 'Medical Report'),
        ('lab_result', 'Lab Result'),
        ('prescription', 'Prescription'),
        ('xray', 'X-Ray'),
        ('mri', 'MRI'),
        ('ct_scan', 'CT Scan'),
        ('other', 'Other'),
    ]
    
    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name='documents'
    )
    title = models.CharField(max_length=200)
    document_type = models.CharField(
        max_length=20,
        choices=DOCUMENT_TYPE_CHOICES,
        default='other'
    )
    file = models.FileField(upload_to='patient_documents/')
    description = models.TextField(blank=True)
    uploaded_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='uploaded_documents'
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'patients_patient_document'
        verbose_name = 'Patient Document'
        verbose_name_plural = 'Patient Documents'
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return f"{self.patient.get_full_name()} - {self.title}"
    
    def get_file_size(self):
        """Get file size in human readable format"""
        try:
            size = self.file.size
            for unit in ['B', 'KB', 'MB', 'GB']:
                if size < 1024.0:
                    return f"{size:.1f} {unit}"
                size /= 1024.0
            return f"{size:.1f} TB"
        except (ValueError, AttributeError):
            return "Unknown"
    
    def get_file_extension(self):
        """Get file extension"""
        try:
            return self.file.name.split('.')[-1].upper()
        except (AttributeError, IndexError):
            return "Unknown"
