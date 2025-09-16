from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, UserSession, UserActivityLog


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model"""
    full_name = serializers.SerializerMethodField()
    display_name = serializers.SerializerMethodField()
    created_by_name = serializers.SerializerMethodField()
    is_online = serializers.SerializerMethodField()
    permission_summary = serializers.SerializerMethodField()
    role_display_with_department = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name', 'full_name', 'display_name',
            'role', 'department', 'employee_id', 'phone_number', 'profile_picture',
            'permissions', 'permission_summary', 'is_active', 'is_online',
            'created_by', 'created_by_name', 'last_login', 'last_login_ip', 'last_activity',
            'role_display_with_department', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'last_login', 'last_activity']
    
    def get_full_name(self, obj):
        return obj.get_full_name()
    
    def get_display_name(self, obj):
        return obj.get_display_name()
    
    def get_created_by_name(self, obj):
        if obj.created_by:
            return obj.created_by.get_display_name()
        return None
    
    def get_is_online(self, obj):
        return obj.is_online()
    
    def get_permission_summary(self, obj):
        return obj.get_permission_summary()
    
    def get_role_display_with_department(self, obj):
        return obj.get_role_display_with_department()


class UserCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating new users"""
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = [
            'username', 'email', 'first_name', 'last_name', 'role', 'department',
            'employee_id', 'phone_number', 'permissions', 'password', 'password_confirm'
        ]
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("Passwords don't match")
        
        # Validate employee_id uniqueness
        if attrs.get('employee_id'):
            if User.objects.filter(employee_id=attrs['employee_id']).exists():
                raise serializers.ValidationError("Employee ID already exists")
        
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')
        user = User.objects.create_user(**validated_data)
        user.set_password(password)
        user.save()
        return user


class UserUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating users"""
    
    class Meta:
        model = User
        fields = [
            'email', 'first_name', 'last_name', 'phone_number', 'profile_picture',
            'permissions', 'is_active'
        ]
    
    def validate_permissions(self, value):
        """Validate permissions based on user role"""
        if not value:
            return value
        
        # Managers can have any permissions
        if self.instance and self.instance.is_manager():
            return value
        
        # Admins have limited permissions
        allowed_permissions = [
            'manage_patients', 'send_reminders', 'manage_appointments',
            'manage_medications', 'view_reports'
        ]
        
        for permission in value.keys():
            if permission not in allowed_permissions:
                raise serializers.ValidationError(f"Permission '{permission}' not allowed for admin users")
        
        return value


class LoginSerializer(serializers.Serializer):
    """Serializer for user login"""
    username = serializers.CharField()
    password = serializers.CharField()
    
    def validate(self, attrs):
        username = attrs.get('username')
        password = attrs.get('password')
        
        if username and password:
            user = authenticate(username=username, password=password)
            if not user:
                raise serializers.ValidationError('Invalid credentials')
            if not user.is_active:
                raise serializers.ValidationError('User account is disabled')
            attrs['user'] = user
        else:
            raise serializers.ValidationError('Must include username and password')
        
        return attrs


class UserProfileSerializer(serializers.ModelSerializer):
    """Serializer for user profile"""
    full_name = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name', 'full_name',
            'role', 'permissions', 'is_active', 'last_login', 'created_at'
        ]
        read_only_fields = ['id', 'role', 'permissions', 'is_active', 'last_login', 'created_at']
    
    def get_full_name(self, obj):
        return obj.get_full_name()


class UserSessionSerializer(serializers.ModelSerializer):
    """Serializer for UserSession model"""
    user_name = serializers.SerializerMethodField()
    is_expired = serializers.SerializerMethodField()
    session_key_short = serializers.SerializerMethodField()
    
    class Meta:
        model = UserSession
        fields = [
            'id', 'user', 'user_name', 'session_key', 'session_key_short',
            'ip_address', 'user_agent', 'is_active', 'is_expired',
            'created_at', 'last_activity', 'expires_at'
        ]
        read_only_fields = ['id', 'created_at', 'last_activity']
    
    def get_user_name(self, obj):
        return obj.user.get_display_name()
    
    def get_is_expired(self, obj):
        return obj.is_expired()
    
    def get_session_key_short(self, obj):
        return f"{obj.session_key[:8]}..."


class UserActivityLogSerializer(serializers.ModelSerializer):
    """Serializer for UserActivityLog model"""
    user_name = serializers.SerializerMethodField()
    
    class Meta:
        model = UserActivityLog
        fields = [
            'id', 'user', 'user_name', 'action', 'resource_type', 'resource_id',
            'description', 'ip_address', 'user_agent', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']
    
    def get_user_name(self, obj):
        return obj.user.get_display_name()


class UserStatsSerializer(serializers.Serializer):
    """Serializer for user statistics"""
    total_users = serializers.IntegerField()
    active_users = serializers.IntegerField()
    online_users = serializers.IntegerField()
    managers = serializers.IntegerField()
    admins = serializers.IntegerField()
    users_by_department = serializers.DictField()
    recent_activities = UserActivityLogSerializer(many=True)
