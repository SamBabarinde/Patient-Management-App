from rest_framework import generics, status, permissions, viewsets
from rest_framework.decorators import api_view, permission_classes, action
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import login, logout
from django.utils import timezone
from django.db import models
from django.db.models import Count, Q
from .models import User, UserSession, UserActivityLog
from .serializers import (
    UserSerializer, UserCreateSerializer, UserUpdateSerializer, LoginSerializer, 
    UserProfileSerializer, UserSessionSerializer, UserActivityLogSerializer, UserStatsSerializer
)
from .permissions import IsManagerOrReadOnly, IsOwnerOrManager


class LoginView(generics.GenericAPIView):
    """User login view"""
    serializer_class = LoginSerializer
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = serializer.validated_data['user']
        
        # Update last login IP
        user.last_login_ip = self.get_client_ip(request)
        user.save()
        
        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'user': UserSerializer(user).data,
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }
        })
    
    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class LogoutView(generics.GenericAPIView):
    """User logout view"""
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        try:
            refresh_token = request.data["refresh"]
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({'message': 'Successfully logged out'})
        except Exception as e:
            return Response({'error': 'Invalid token'}, status=status.HTTP_400_BAD_REQUEST)


class UserProfileView(generics.RetrieveUpdateAPIView):
    """User profile view"""
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        return self.request.user


class UserViewSet(viewsets.ModelViewSet):
    """User management viewset"""
    queryset = User.objects.all()
    permission_classes = [permissions.IsAuthenticated, IsManagerOrReadOnly]
    filterset_fields = ['role', 'department', 'is_active']
    search_fields = ['username', 'email', 'first_name', 'last_name', 'employee_id']
    ordering_fields = ['created_at', 'last_login', 'username']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        if self.action == 'create':
            return UserCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return UserUpdateSerializer
        return UserSerializer
    
    def get_queryset(self):
        """Filter users based on role"""
        if self.request.user.is_manager():
            return User.objects.all()
        # Admins can only see themselves and users they created
        return User.objects.filter(
            Q(id=self.request.user.id) | 
            Q(created_by=self.request.user)
        )
    
    def perform_create(self, serializer):
        """Set created_by field"""
        serializer.save(created_by=self.request.user)
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """Get user statistics"""
        queryset = self.get_queryset()
        
        stats = {
            'total_users': queryset.count(),
            'active_users': queryset.filter(is_active=True).count(),
            'online_users': queryset.filter(
                last_activity__gte=timezone.now() - timezone.timedelta(minutes=5)
            ).count(),
            'managers': queryset.filter(role='manager').count(),
            'admins': queryset.filter(role='admin').count(),
            'users_by_department': dict(
                queryset.values('department').annotate(count=Count('id')).values_list('department', 'count')
            ),
            'recent_activities': UserActivityLog.objects.filter(
                user__in=queryset
            ).order_by('-created_at')[:10]
        }
        
        serializer = UserStatsSerializer(stats)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def deactivate(self, request, pk=None):
        """Deactivate a user"""
        user = self.get_object()
        if user == request.user:
            return Response(
                {'error': 'Cannot deactivate your own account'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user.is_active = False
        user.save()
        return Response({'message': 'User deactivated successfully'})
    
    @action(detail=True, methods=['post'])
    def activate(self, request, pk=None):
        """Activate a user"""
        user = self.get_object()
        user.is_active = True
        user.save()
        return Response({'message': 'User activated successfully'})


class UserSessionViewSet(viewsets.ReadOnlyModelViewSet):
    """User session management viewset"""
    serializer_class = UserSessionSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Filter sessions based on user role"""
        if self.request.user.is_manager():
            return UserSession.objects.all()
        # Users can only see their own sessions
        return UserSession.objects.filter(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def terminate(self, request, pk=None):
        """Terminate a session"""
        session = self.get_object()
        if not request.user.is_manager() and session.user != request.user:
            return Response(
                {'error': 'Cannot terminate other users\' sessions'}, 
                status=status.HTTP_403_FORBIDDEN
            )
        
        session.is_active = False
        session.save()
        return Response({'message': 'Session terminated successfully'})


class UserActivityLogViewSet(viewsets.ReadOnlyModelViewSet):
    """User activity log viewset"""
    serializer_class = UserActivityLogSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['action', 'resource_type']
    search_fields = ['description', 'user__username']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """Filter activity logs based on user role"""
        if self.request.user.is_manager():
            return UserActivityLog.objects.all()
        # Users can only see their own activity logs
        return UserActivityLog.objects.filter(user=self.request.user)
