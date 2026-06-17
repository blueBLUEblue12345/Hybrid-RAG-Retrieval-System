from rest_framework import permissions


class IsAdminUser(permissions.BasePermission):
    """仅管理员可访问"""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == "admin"


class IsAdminOrSelf(permissions.BasePermission):
    """管理员或用户本人"""
    def has_object_permission(self, request, view, obj):
        if request.user.role == "admin":
            return True
        return obj == request.user


class HasPermission(permissions.BasePermission):
    """基于细粒度权限"""
    def __init__(self, permission_code):
        self.permission_code = permission_code

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.user.role == "admin":
            return True
        return request.user.permissions.filter(permission=self.permission_code).exists()


def require_permission(permission_code):
    """创建权限类的工厂函数"""
    class DynamicPermission(permissions.BasePermission):
        def has_permission(self, request, view):
            if not request.user or not request.user.is_authenticated:
                return False
            if request.user.role == "admin":
                return True
            return request.user.permissions.filter(permission=permission_code).exists()
    return DynamicPermission
