from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
from django.core.validators import RegexValidator


class User(AbstractUser):
    """
    Custom User model with role-based permissions
    """
    ROLE_CHOICES = [
        ('manager', 'Manager'),
        ('admin', 'Admin'),
    ]
    
    DEPARTMENT_CHOICES = [
        ('administration', 'Administration'),
        ('nursing', 'Nursing'),
        ('medical', 'Medical'),
        ('pharmacy', 'Pharmacy'),
        ('reception', 'Reception'),
        ('billing', 'Billing'),
    ]
    
    role = models.CharField(
        max_length=10, 
        choices=ROLE_CHOICES,
        default='admin',
        help_text='User role in the system'
    )
    department = models.CharField(
        max_length=20,
        choices=DEPARTMENT_CHOICES,
        default='administration',
        help_text='Department the user belongs to'
    )
    employee_id = models.CharField(
        max_length=20,
        unique=True,
        blank=True,
        help_text='Employee ID number'
    )
    phone_regex = RegexValidator(
        regex=r'^\+?1?\d{9,15}$',
        message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
    )
    phone_number = models.CharField(
        validators=[phone_regex], 
        max_length=17, 
        blank=True,
        help_text='Contact phone number'
    )
    created_by = models.ForeignKey(
        'self', 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True,
        help_text='User who created this account'
    )
    permissions = models.JSONField(
        default=dict,
        help_text='Custom permissions for this user'
    )
    is_active = models.BooleanField(
        default=True,
        help_text='Whether this user account is active'
    )
    last_login_ip = models.GenericIPAddressField(
        null=True, 
        blank=True,
        help_text='IP address of last login'
    )
    last_activity = models.DateTimeField(
        null=True,
        blank=True,
        help_text='Last activity timestamp'
    )
    profile_picture = models.ImageField(
        upload_to='user_profiles/',
        blank=True,
        null=True,
        help_text='User profile picture'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'auth_user'
        verbose_name = 'User'
        verbose_name_plural = 'Users'
    
    def __str__(self):
        return f"{self.get_full_name()} ({self.role})"
    
    def get_full_name(self):
        """Return the first_name plus the last_name, with a space in between."""
        full_name = f"{self.first_name} {self.last_name}"
        return full_name.strip() or self.username
    
    def is_manager(self):
        """Check if user is a manager"""
        return self.role == 'manager'
    
    def is_admin(self):
        """Check if user is an admin"""
        return self.role == 'admin'
    
    def can_manage_users(self):
        """Check if user can manage other users"""
        return self.is_manager()
    
    def can_view_all_patients(self):
        """Check if user can view all patients"""
        return self.is_manager() or self.permissions.get('view_all_patients', False)
    
    def can_manage_patients(self):
        """Check if user can manage patients"""
        return self.is_manager() or self.permissions.get('manage_patients', False)
    
    def can_send_reminders(self):
        """Check if user can send reminders"""
        return self.is_manager() or self.permissions.get('send_reminders', False)
    
    def can_manage_appointments(self):
        """Check if user can manage appointments"""
        return self.is_manager() or self.permissions.get('manage_appointments', False)
    
    def can_manage_medications(self):
        """Check if user can manage medications"""
        return self.is_manager() or self.permissions.get('manage_medications', False)
    
    def can_view_reports(self):
        """Check if user can view reports"""
        return self.is_manager() or self.permissions.get('view_reports', False)
    
    def can_manage_hospital_settings(self):
        """Check if user can manage hospital settings"""
        return self.is_manager()
    
    def update_activity(self):
        """Update last activity timestamp"""
        self.last_activity = timezone.now()
        self.save(update_fields=['last_activity'])
    
    def get_display_name(self):
        """Get display name for the user"""
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.username
    
    def get_role_display_with_department(self):
        """Get role display with department"""
        return f"{self.get_role_display()} - {self.get_department_display()}"
    
    def is_online(self):
        """Check if user is currently online (active within last 5 minutes)"""
        if not self.last_activity:
            return False
        return (timezone.now() - self.last_activity).total_seconds() < 300  # 5 minutes
    
    def get_permission_summary(self):
        """Get a summary of user permissions"""
        return {
            'can_manage_users': self.can_manage_users(),
            'can_view_all_patients': self.can_view_all_patients(),
            'can_manage_patients': self.can_manage_patients(),
            'can_send_reminders': self.can_send_reminders(),
            'can_manage_appointments': self.can_manage_appointments(),
            'can_manage_medications': self.can_manage_medications(),
            'can_view_reports': self.can_view_reports(),
            'can_manage_hospital_settings': self.can_manage_hospital_settings(),
        }


class UserSession(models.Model):
    """
    Model for tracking user sessions
    """
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE,
        related_name='sessions'
    )
    session_key = models.CharField(max_length=40, unique=True)
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_activity = models.DateTimeField(auto_now=True)
    expires_at = models.DateTimeField()
    
    class Meta:
        db_table = 'auth_user_session'
        verbose_name = 'User Session'
        verbose_name_plural = 'User Sessions'
        ordering = ['-last_activity']
    
    def __str__(self):
        return f"{self.user.username} - {self.session_key[:8]}..."
    
    def is_expired(self):
        """Check if session is expired"""
        return timezone.now() > self.expires_at
    
    def extend_session(self, hours=24):
        """Extend session expiration"""
        self.expires_at = timezone.now() + timezone.timedelta(hours=hours)
        self.save(update_fields=['expires_at'])


class UserActivityLog(models.Model):
    """
    Model for logging user activities
    """
    ACTION_CHOICES = [
        ('login', 'Login'),
        ('logout', 'Logout'),
        ('create', 'Create'),
        ('update', 'Update'),
        ('delete', 'Delete'),
        ('view', 'View'),
        ('send_reminder', 'Send Reminder'),
        ('export', 'Export'),
        ('import', 'Import'),
    ]
    
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE,
        related_name='activity_logs'
    )
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    resource_type = models.CharField(max_length=50, blank=True)
    resource_id = models.CharField(max_length=50, blank=True)
    description = models.TextField()
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'auth_user_activity_log'
        verbose_name = 'User Activity Log'
        verbose_name_plural = 'User Activity Logs'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.action} - {self.created_at}"
