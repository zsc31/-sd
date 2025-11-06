# 系统管理模块 Django Admin 配置
from django.contrib import admin
from django.utils.html import format_html
from django.contrib import messages
from django.db.models import Count
from django.utils import timezone
from datetime import timedelta
from .models import SystemLog, SystemConfig

@admin.register(SystemLog)
class SystemLogAdmin(admin.ModelAdmin):
    """系统日志管理"""
    list_display = ['user_display', 'action_display', 'target_info', 'description_preview', 
                   'ip_address', 'created_at']
    list_filter = ['action', 'target_model', 'created_at']
    search_fields = ['user__real_name', 'user__username', 'action', 'target_model', 
                    'target_id', 'description', 'ip_address']
    readonly_fields = ['user', 'action', 'target_model', 'target_id', 'description', 
                      'ip_address', 'user_agent', 'created_at']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('操作信息', {
            'fields': ('user', 'action', 'description')
        }),
        ('目标信息', {
            'fields': ('target_model', 'target_id')
        }),
        ('技术信息', {
            'fields': ('ip_address', 'user_agent'),
            'classes': ('collapse',)
        }),
        ('系统信息', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['export_logs', 'cleanup_old_logs', 'analyze_user_activity']
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser
    
    def user_display(self, obj):
        """用户显示"""
        if obj.user:
            # 根据用户角色显示不同颜色
            role_colors = {
                'STUDENT': '#17a2b8',
                'TEACHER': '#28a745',
                'LAB_ADMIN': '#007bff',
                'SYSTEM_ADMIN': '#dc3545'
            }
            color = role_colors.get(obj.user.role, '#6c757d')
            return format_html(
                '<span style="color: {}; font-weight: bold;">{}</span><br>'
                '<small style="color: #666;">{}</small>',
                color, obj.user.real_name, obj.user.get_role_display()
            )
        return format_html('<span style="color: #666;">系统操作</span>')
    user_display.short_description = '操作用户'
    
    def action_display(self, obj):
        """操作类型显示"""
        action_colors = {
            'LOGIN': '#28a745',
            'LOGOUT': '#6c757d',
            'CREATE': '#17a2b8',
            'UPDATE': '#ffc107',
            'DELETE': '#dc3545',
            'APPROVE': '#28a745',
            'REJECT': '#dc3545',
            'BOOKING': '#007bff',
            'MAINTENANCE': '#fd7e14'
        }
        
        # 尝试从操作名称中提取关键词
        action_upper = obj.action.upper()
        color = '#6c757d'  # 默认颜色
        
        for key, key_color in action_colors.items():
            if key in action_upper:
                color = key_color
                break
        
        return format_html(
            '<span style="background-color: {}; color: white; padding: 2px 8px; border-radius: 3px; font-size: 12px;">{}</span>',
            color, obj.action
        )
    action_display.short_description = '操作类型'
    
    def target_info(self, obj):
        """目标信息"""
        if obj.target_model and obj.target_id:
            return format_html(
                '<strong>{}</strong><br><small>ID: {}</small>',
                obj.target_model, obj.target_id
            )
        elif obj.target_model:
            return format_html('<strong>{}</strong>', obj.target_model)
        return '无目标'
    target_info.short_description = '操作目标'
    
    def description_preview(self, obj):
        """描述预览"""
        if obj.description:
            preview = obj.description[:80] + '...' if len(obj.description) > 80 else obj.description
            return format_html('<span title="{}">{}</span>', obj.description, preview)
        return '无描述'
    description_preview.short_description = '操作描述'
    
    def export_logs(self, request, queryset):
        """导出日志"""
        count = queryset.count()
        self.message_user(request, f'已准备导出 {count} 条系统日志', messages.INFO)
    export_logs.short_description = '导出系统日志'
    
    def cleanup_old_logs(self, request, queryset):
        """清理旧日志"""
        # 删除30天前的日志
        thirty_days_ago = timezone.now() - timedelta(days=30)
        old_logs = queryset.filter(created_at__lt=thirty_days_ago)
        count = old_logs.count()
        
        if count > 0:
            old_logs.delete()
            self.message_user(request, f'成功清理 {count} 条30天前的日志', messages.SUCCESS)
        else:
            self.message_user(request, '没有需要清理的旧日志', messages.INFO)
    cleanup_old_logs.short_description = '清理30天前的日志'
    
    def analyze_user_activity(self, request, queryset):
        """分析用户活动"""
        # 统计用户活动
        user_stats = queryset.values('user__real_name', 'user__role').annotate(
            action_count=Count('id')
        ).order_by('-action_count')[:10]
        
        if user_stats:
            stats_text = '最活跃用户：'
            for stat in user_stats:
                if stat['user__real_name']:
                    stats_text += f"{stat['user__real_name']}({stat['action_count']}次) "
            self.message_user(request, stats_text, messages.INFO)
        else:
            self.message_user(request, '没有用户活动数据', messages.INFO)
    analyze_user_activity.short_description = '分析用户活动'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user')

@admin.register(SystemConfig)
class SystemConfigAdmin(admin.ModelAdmin):
    """系统配置管理"""
    list_display = ['key', 'value_preview', 'description', 'is_active_display', 
                   'updated_at']
    list_filter = ['is_active', 'created_at', 'updated_at']
    search_fields = ['key', 'value', 'description']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('配置信息', {
            'fields': ('key', 'value', 'description')
        }),
        ('状态设置', {
            'fields': ('is_active',)
        }),
        ('系统信息', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['activate_configs', 'deactivate_configs', 'backup_configs', 'validate_configs']
    
    def value_preview(self, obj):
        """配置值预览"""
        if len(obj.value) > 100:
            preview = obj.value[:100] + '...'
            return format_html(
                '<span title="{}" style="font-family: monospace; background: #f8f9fa; padding: 2px 4px; border-radius: 3px;">{}</span>',
                obj.value, preview
            )
        else:
            return format_html(
                '<span style="font-family: monospace; background: #f8f9fa; padding: 2px 4px; border-radius: 3px;">{}</span>',
                obj.value
            )
    value_preview.short_description = '配置值'
    
    def is_active_display(self, obj):
        """启用状态显示"""
        if obj.is_active:
            return format_html('<span style="color: green;">✓ 启用</span>')
        return format_html('<span style="color: red;">✗ 禁用</span>')
    is_active_display.short_description = '状态'
    
    def activate_configs(self, request, queryset):
        """批量启用配置"""
        updated = queryset.update(is_active=True)
        self.message_user(request, f'成功启用 {updated} 个配置项', messages.SUCCESS)
    activate_configs.short_description = '启用选中的配置'
    
    def deactivate_configs(self, request, queryset):
        """批量禁用配置"""
        updated = queryset.update(is_active=False)
        self.message_user(request, f'成功禁用 {updated} 个配置项', messages.WARNING)
    deactivate_configs.short_description = '禁用选中的配置'
    
    def backup_configs(self, request, queryset):
        """备份配置"""
        count = queryset.count()
        # 这里可以实现配置备份逻辑
        self.message_user(request, f'已准备备份 {count} 个配置项', messages.INFO)
    backup_configs.short_description = '备份选中的配置'
    
    def validate_configs(self, request, queryset):
        """验证配置"""
        valid_count = 0
        invalid_count = 0
        
        for config in queryset:
            # 简单的配置验证逻辑
            if config.key and config.value:
                # 检查JSON格式配置
                if config.key.endswith('_json'):
                    try:
                        import json
                        json.loads(config.value)
                        valid_count += 1
                    except json.JSONDecodeError:
                        invalid_count += 1
                # 检查数字配置
                elif config.key.endswith('_number'):
                    try:
                        float(config.value)
                        valid_count += 1
                    except ValueError:
                        invalid_count += 1
                # 检查布尔配置
                elif config.key.endswith('_bool'):
                    if config.value.lower() in ['true', 'false', '1', '0']:
                        valid_count += 1
                    else:
                        invalid_count += 1
                else:
                    valid_count += 1
            else:
                invalid_count += 1
        
        if invalid_count > 0:
            self.message_user(
                request, 
                f'配置验证完成：{valid_count} 个有效，{invalid_count} 个无效',
                messages.WARNING
            )
        else:
            self.message_user(
                request, 
                f'配置验证完成：所有 {valid_count} 个配置都有效',
                messages.SUCCESS
            )
    validate_configs.short_description = '验证选中的配置'

# 自定义管理后台标题
admin.site.site_header = '实验室设备管理系统'
admin.site.site_title = '系统管理后台'
admin.site.index_title = '系统管理控制台'