from django.utils.deprecation import MiddlewareMixin
from django.utils import timezone
from .models import UserActivityLog


class UserActivityMiddleware(MiddlewareMixin):
    """
    Middleware to track user activity
    """
    
    def process_request(self, request):
        """Process the request and track activity"""
        if request.user.is_authenticated:
            # Update user's last activity
            request.user.update_activity()
            
            # Log API requests (exclude static files and admin)
            if (request.path.startswith('/api/') and 
                not request.path.startswith('/api/admin/') and
                request.method in ['POST', 'PUT', 'PATCH', 'DELETE']):
                
                self.log_activity(request)
    
    def log_activity(self, request):
        """Log user activity"""
        try:
            # Determine action based on HTTP method
            action_map = {
                'POST': 'create',
                'PUT': 'update',
                'PATCH': 'update',
                'DELETE': 'delete',
            }
            
            action = action_map.get(request.method, 'view')
            
            # Determine resource type from URL
            resource_type = self.get_resource_type(request.path)
            
            # Create activity log
            UserActivityLog.objects.create(
                user=request.user,
                action=action,
                resource_type=resource_type,
                resource_id=self.get_resource_id(request),
                description=f"{action.title()} {resource_type} via API",
                ip_address=self.get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', '')[:500]
            )
        except Exception as e:
            # Don't let logging errors break the request
            pass
    
    def get_resource_type(self, path):
        """Extract resource type from URL path"""
        if '/patients/' in path:
            return 'patient'
        elif '/appointments/' in path:
            return 'appointment'
        elif '/medications/' in path:
            return 'medication'
        elif '/reminders/' in path:
            return 'reminder'
        elif '/hospital/' in path:
            return 'hospital'
        elif '/notifications/' in path:
            return 'notification'
        elif '/auth/' in path:
            return 'user'
        return 'unknown'
    
    def get_resource_id(self, request):
        """Extract resource ID from URL path"""
        path_parts = request.path.strip('/').split('/')
        if len(path_parts) >= 3 and path_parts[2].isdigit():
            return path_parts[2]
        return ''
    
    def get_client_ip(self, request):
        """Get client IP address"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
