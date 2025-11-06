# 权限控制
from rest_framework import permissions
from functools import wraps
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from config import ROLES

class RoleBasedPermission(permissions.BasePermission):
    """基于角色的权限控制"""
    required_roles = []
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        if hasattr(view, 'required_roles'):
            required_roles = view.required_roles
        else:
            required_roles = self.required_roles
        
        if not required_roles:
            return True
        
        return request.user.role in required_roles

class IsStudent(RoleBasedPermission):
    """学生权限"""
    required_roles = ['STUDENT']

class IsTeacher(RoleBasedPermission):
    """教师权限"""
    required_roles = ['TEACHER']

class IsLabAdmin(RoleBasedPermission):
    """实验室管理员权限"""
    required_roles = ['LAB_ADMIN']

class IsSysAdmin(RoleBasedPermission):
    """系统管理员权限"""
    required_roles = ['SYS_ADMIN']

class IsAdmin(RoleBasedPermission):
    """超级管理员权限"""
    required_roles = ['ADMIN']

class IsTeacherOrLabAdmin(RoleBasedPermission):
    """教师或实验室管理员权限"""
    required_roles = ['TEACHER', 'LAB_ADMIN']

class IsLabAdminOrSysAdmin(RoleBasedPermission):
    """实验室管理员或系统管理员权限"""
    required_roles = ['LAB_ADMIN', 'SYS_ADMIN', 'ADMIN']

def require_roles(*roles):
    """角色权限装饰器"""
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.role in roles:
                return JsonResponse({'error': '权限不足'}, status=403)
            return view_func(request, *args, **kwargs)
        return _wrapped_view
    return decorator

def require_student(view_func):
    """学生权限装饰器"""
    return require_roles('STUDENT')(view_func)

def require_teacher(view_func):
    """教师权限装饰器"""
    return require_roles('TEACHER')(view_func)

def require_lab_admin(view_func):
    """实验室管理员权限装饰器"""
    return require_roles('LAB_ADMIN')(view_func)

def require_sys_admin(view_func):
    """系统管理员权限装饰器"""
    return require_roles('SYS_ADMIN')(view_func)

def require_admin(view_func):
    """超级管理员权限装饰器"""
    return require_roles('ADMIN')(view_func)

def require_teacher_or_lab_admin(view_func):
    """教师或实验室管理员权限装饰器"""
    return require_roles('TEACHER', 'LAB_ADMIN')(view_func)

def require_lab_admin_or_sys_admin(view_func):
    """实验室管理员或系统管理员权限装饰器"""
    return require_roles('LAB_ADMIN', 'SYS_ADMIN', 'ADMIN')(view_func)

class CanCancelBooking(permissions.BasePermission):
    """取消预约权限：用户可以取消自己的预约，admin可以取消所有预约"""
    
    def has_permission(self, request, view):
        # 必须是已认证用户
        return request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        # admin角色可以取消所有预约
        if request.user.role == 'ADMIN':
            return True
        
        # 其他用户只能取消自己的预约
        return obj.user == request.user

class CanManageLaboratory(permissions.BasePermission):
    """实验室管理权限：实验室管理员可以管理分配的实验室，系统管理员可以管理所有实验室"""
    
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in ['LAB_ADMIN', 'SYS_ADMIN', 'ADMIN']
    
    def has_object_permission(self, request, view, obj):
        # 系统管理员和超级管理员可以管理所有实验室
        if request.user.role in ['SYS_ADMIN', 'ADMIN']:
            return True
        
        # 实验室管理员只能管理分配给自己的实验室
        if request.user.role == 'LAB_ADMIN':
            return obj in request.user.managed_labs.all()
        
        return False

class CanApproveLaboratoryBooking(permissions.BasePermission):
    """实验室预约审批权限"""
    
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in ['TEACHER', 'LAB_ADMIN', 'SYS_ADMIN', 'ADMIN']
    
    def has_object_permission(self, request, view, obj):
        # 系统管理员和超级管理员可以审批所有预约
        if request.user.role in ['SYS_ADMIN', 'ADMIN']:
            return True
        
        # 实验室管理员可以审批管理实验室的预约
        if request.user.role == 'LAB_ADMIN' and obj.laboratory:
            return obj.laboratory in request.user.managed_labs.all()
        
        # 教师可以审批学生的预约（如果是指导教师）
        if request.user.role == 'TEACHER':
            return (obj.supervisor == request.user or 
                    (obj.supervisor_name and request.user.real_name in obj.supervisor_name))
        
        return False

class CanViewLaboratoryBookings(permissions.BasePermission):
    """查看实验室预约权限"""
    
    def has_permission(self, request, view):
        return request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        # 系统管理员可以查看所有预约
        if request.user.role in ['SYS_ADMIN', 'ADMIN']:
            return True
        
        # 实验室管理员可以查看管理实验室的预约
        if request.user.role == 'LAB_ADMIN' and obj.laboratory:
            return obj.laboratory in request.user.managed_labs.all()
        
        # 教师可以查看指导学生的预约
        if request.user.role == 'TEACHER':
            return (obj.supervisor == request.user or 
                    (obj.supervisor_name and request.user.real_name in obj.supervisor_name))
        
        # 学生只能查看自己的预约
        if request.user.role == 'STUDENT':
            return obj.user == request.user
        
        return False