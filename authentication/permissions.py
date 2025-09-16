from rest_framework import permissions


class IsManagerOrReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow managers to create/edit users.
    Read permissions are allowed for any authenticated user.
    """
    
    def has_permission(self, request, view):
        # Read permissions for any authenticated user
        if request.method in permissions.SAFE_METHODS:
            return request.user and request.user.is_authenticated
        
        # Write permissions only for managers
        return request.user and request.user.is_authenticated and request.user.is_manager()


class IsOwnerOrManager(permissions.BasePermission):
    """
    Custom permission to only allow owners of an object or managers to edit it.
    """
    
    def has_object_permission(self, request, view, obj):
        # Read permissions for any authenticated user
        if request.method in permissions.SAFE_METHODS:
            return request.user and request.user.is_authenticated
        
        # Write permissions only for managers or object owners
        return (request.user and request.user.is_authenticated and 
                (request.user.is_manager() or obj == request.user))


class CanManagePatients(permissions.BasePermission):
    """
    Permission to check if user can manage patients
    """
    
    def has_permission(self, request, view):
        return (request.user and request.user.is_authenticated and 
                request.user.can_manage_patients())


class CanViewAllPatients(permissions.BasePermission):
    """
    Permission to check if user can view all patients
    """
    
    def has_permission(self, request, view):
        return (request.user and request.user.is_authenticated and 
                request.user.can_view_all_patients())


class CanSendReminders(permissions.BasePermission):
    """
    Permission to check if user can send reminders
    """
    
    def has_permission(self, request, view):
        return (request.user and request.user.is_authenticated and 
                request.user.can_send_reminders())
