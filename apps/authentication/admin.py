# 用户认证模块管理后台
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import User, PendingUser, UserProfile
from config import ROLES

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """用户管理"""
    list_display = ('username', 'real_name', 'student_id', 'role_display', 'department', 'phone', 'is_active', 'created_at')
    list_filter = ('role', 'is_active', 'department', 'created_at')
    search_fields = ('username', 'real_name', 'student_id', 'phone', 'email')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at', 'last_login', 'date_joined')
    
    fieldsets = (
        ('基本信息', {
            'fields': ('username', 'password', 'real_name', 'student_id', 'email')
        }),
        ('联系信息', {
            'fields': ('phone', 'department')
        }),
        ('权限设置', {
            'fields': ('role', 'is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')
        }),
        ('时间信息', {
            'fields': ('created_at', 'updated_at', 'last_login', 'date_joined'),
            'classes': ('collapse',)
        }),
    )
    
    add_fieldsets = (
        ('创建用户', {
            'classes': ('wide',),
            'fields': ('username', 'real_name', 'student_id', 'email', 'phone', 'department', 'role', 'password1', 'password2'),
        }),
    )
    
    def role_display(self, obj):
        """角色显示"""
        role_colors = {
            'STUDENT': '#28a745',
            'TEACHER': '#007bff', 
            'LAB_ADMIN': '#ffc107',
            'SYS_ADMIN': '#dc3545',
            'ADMIN': '#6f42c1'
        }
        color = role_colors.get(obj.role, '#6c757d')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            ROLES.get(obj.role, obj.role)
        )
    role_display.short_description = '角色'
    
    actions = ['activate_users', 'deactivate_users', 'reset_passwords']
    
    def activate_users(self, request, queryset):
        """批量激活用户"""
        updated = queryset.update(is_active=True)
        self.message_user(request, f'成功激活 {updated} 个用户')
    activate_users.short_description = '激活选中用户'
    
    def deactivate_users(self, request, queryset):
        """批量停用用户"""
        updated = queryset.update(is_active=False)
        self.message_user(request, f'成功停用 {updated} 个用户')
    deactivate_users.short_description = '停用选中用户'

@admin.register(PendingUser)
class PendingUserAdmin(admin.ModelAdmin):
    """待审核用户管理"""
    list_display = ('username', 'real_name', 'student_id', 'role_display', 'status_display', 'created_at', 'processed_at', 'approved_by')
    list_filter = ('status', 'role', 'created_at')
    search_fields = ('username', 'real_name', 'student_id', 'phone', 'email')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'processed_at')
    
    fieldsets = (
        ('申请信息', {
            'fields': ('username', 'real_name', 'student_id', 'email', 'phone', 'department', 'role')
        }),
        ('审核信息', {
            'fields': ('status', 'rejection_reason', 'approved_by', 'created_at', 'processed_at')
        }),
    )
    
    def role_display(self, obj):
        """角色显示"""
        return ROLES.get(obj.role, obj.role)
    role_display.short_description = '申请角色'
    
    def status_display(self, obj):
        """状态显示"""
        status_colors = {
            'PENDING': '#ffc107',
            'APPROVED': '#28a745',
            'REJECTED': '#dc3545'
        }
        color = status_colors.get(obj.status, '#6c757d')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            obj.get_status_display()
        )
    status_display.short_description = '审核状态'
    
    actions = ['approve_users', 'reject_users']
    
    def approve_users(self, request, queryset):
        """批量通过审核"""
        from django.utils import timezone
        from django.contrib.auth.hashers import make_password
        
        approved_count = 0
        for pending_user in queryset.filter(status='PENDING'):
            # 创建正式用户
            User.objects.create(
                username=pending_user.username,
                password=pending_user.password,  # 已经是加密的密码
                real_name=pending_user.real_name,
                student_id=pending_user.student_id,
                email=pending_user.email,
                phone=pending_user.phone,
                department=pending_user.department,
                role=pending_user.role,
                is_active=True
            )
            # 更新审核状态
            pending_user.status = 'APPROVED'
            pending_user.approved_by = request.user
            pending_user.processed_at = timezone.now()
            pending_user.save()
            approved_count += 1
        
        self.message_user(request, f'成功通过 {approved_count} 个用户的审核')
    approve_users.short_description = '通过选中用户审核'
    
    def reject_users(self, request, queryset):
        """批量拒绝审核"""
        from django.utils import timezone
        
        updated = queryset.filter(status='PENDING').update(
            status='REJECTED',
            processed_at=timezone.now(),
            rejection_reason='批量拒绝'
        )
        self.message_user(request, f'成功拒绝 {updated} 个用户的审核')
    reject_users.short_description = '拒绝选中用户审核'

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    """用户档案管理"""
    list_display = ('user', 'user_real_name', 'user_role', 'score', 'last_login_ip')
    list_filter = ('user__role', 'score')
    search_fields = ('user__username', 'user__real_name', 'bio')
    ordering = ('-user__created_at',)
    
    fieldsets = (
        ('用户信息', {
            'fields': ('user',)
        }),
        ('档案信息', {
            'fields': ('avatar', 'bio', 'score')
        }),
        ('登录信息', {
            'fields': ('last_login_ip',)
        }),
    )
    
    def user_real_name(self, obj):
        """用户真实姓名"""
        return obj.user.real_name
    user_real_name.short_description = '真实姓名'
    
    def user_role(self, obj):
        """用户角色"""
        return ROLES.get(obj.user.role, obj.user.role)
    user_role.short_description = '角色'
    
    def avatar_preview(self, obj):
        """头像预览"""
        if obj.avatar:
            return format_html('<img src="{}" width="50" height="50" style="border-radius: 50%;" />', obj.avatar.url)
        return '无头像'
    avatar_preview.short_description = '头像预览'
    
    readonly_fields = ('avatar_preview',)

# 自定义管理后台标题
admin.site.site_header = '实验室设备管理系统'
admin.site.site_title = '管理后台'
admin.site.index_title = '系统管理'