# 维护管理模块 Django Admin 配置
from django.contrib import admin
from django.utils.html import format_html
from django.contrib import messages
from django.db.models import Count, Q, Avg
from django.utils import timezone
from .models import RepairRequest, MaintenanceHistory, MaintenanceNotification

class MaintenanceHistoryInline(admin.TabularInline):
    """维修历史内联"""
    model = MaintenanceHistory
    extra = 0
    readonly_fields = ['action_type', 'operator', 'description', 'notes', 'created_at']
    can_delete = False
    ordering = ['-created_at']

class MaintenanceNotificationInline(admin.TabularInline):
    """维修通知内联"""
    model = MaintenanceNotification
    extra = 0
    readonly_fields = ['recipient', 'notification_type', 'title', 'is_read', 'created_at']
    can_delete = False
    fields = ['recipient', 'notification_type', 'title', 'is_read', 'created_at']

@admin.register(RepairRequest)
class RepairRequestAdmin(admin.ModelAdmin):
    """报修申请管理"""
    list_display = ['equipment', 'reporter', 'fault_preview', 'priority_display', 
                   'status_display', 'assigned_to', 'repair_cost', 'duration_display', 'created_at']
    list_filter = ['status', 'priority', 'assigned_to', 'created_at', 'completed_at']
    search_fields = ['equipment__name', 'equipment__serial_number', 'reporter__real_name', 
                    'fault_description', 'repair_notes']
    readonly_fields = ['created_at', 'updated_at', 'duration_display']
    raw_id_fields = ['equipment', 'reporter', 'assigned_to']
    date_hierarchy = 'created_at'
    inlines = [MaintenanceHistoryInline, MaintenanceNotificationInline]
    
    fieldsets = (
        ('报修信息', {
            'fields': ('equipment', 'reporter', 'fault_description', 'fault_images')
        }),
        ('处理信息', {
            'fields': ('priority', 'status', 'assigned_to')
        }),
        ('维修记录', {
            'fields': ('repair_notes', 'repair_cost', 'completed_at')
        }),
        ('系统信息', {
            'fields': ('created_at', 'updated_at', 'duration_display'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['assign_to_me', 'mark_in_progress', 'mark_completed', 'mark_cancelled', 
              'set_high_priority', 'export_repair_data']
    
    def fault_preview(self, obj):
        """故障描述预览"""
        preview = obj.fault_description[:50] + '...' if len(obj.fault_description) > 50 else obj.fault_description
        return format_html('<span title="{}">{}</span>', obj.fault_description, preview)
    fault_preview.short_description = '故障描述'
    
    def priority_display(self, obj):
        """优先级显示"""
        priority_colors = {
            'LOW': '#17a2b8',
            'MEDIUM': '#ffc107',
            'HIGH': '#fd7e14',
            'URGENT': '#dc3545'
        }
        priority_icons = {
            'LOW': '🔵',
            'MEDIUM': '🟡',
            'HIGH': '🟠',
            'URGENT': '🔴'
        }
        color = priority_colors.get(obj.priority, '#6c757d')
        icon = priority_icons.get(obj.priority, '⚪')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{} {}</span>',
            color, icon, obj.get_priority_display()
        )
    priority_display.short_description = '优先级'
    
    def status_display(self, obj):
        """状态显示"""
        status_colors = {
            'PENDING': '#ffc107',
            'IN_PROGRESS': '#007bff',
            'COMPLETED': '#28a745',
            'CANCELLED': '#6c757d'
        }
        color = status_colors.get(obj.status, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 2px 8px; border-radius: 3px; font-size: 12px;">{}</span>',
            color, obj.get_status_display()
        )
    status_display.short_description = '处理状态'
    
    def duration_display(self, obj):
        """处理时长显示"""
        if obj.completed_at:
            duration = obj.completed_at - obj.created_at
            days = duration.days
            hours = duration.seconds // 3600
            if days > 0:
                return format_html('<span style="color: #666;">{} 天 {} 小时</span>', days, hours)
            else:
                return format_html('<span style="color: #666;">{} 小时</span>', hours)
        else:
            # 计算从创建到现在的时长
            duration = timezone.now() - obj.created_at
            days = duration.days
            hours = duration.seconds // 3600
            if obj.status in ['COMPLETED', 'CANCELLED']:
                return '未记录'
            elif days > 7:
                return format_html('<span style="color: red; font-weight: bold;">⚠️ {} 天 {} 小时</span>', days, hours)
            elif days > 3:
                return format_html('<span style="color: orange;">{} 天 {} 小时</span>', days, hours)
            else:
                return format_html('<span style="color: green;">{} 天 {} 小时</span>', days, hours)
    duration_display.short_description = '处理时长'
    
    def assign_to_me(self, request, queryset):
        """分配给我"""
        pending_requests = queryset.filter(status='PENDING')
        updated = pending_requests.update(assigned_to=request.user, status='IN_PROGRESS')
        
        # 创建历史记录
        for repair_request in pending_requests:
            MaintenanceHistory.objects.create(
                repair_request=repair_request,
                action_type='ASSIGNED',
                operator=request.user,
                description=f'维修任务已分配给 {request.user.real_name}'
            )
        
        self.message_user(request, f'成功分配 {updated} 个维修任务给您', messages.SUCCESS)
    assign_to_me.short_description = '分配给我处理'
    
    def mark_in_progress(self, request, queryset):
        """标记为处理中"""
        updated = queryset.filter(status='PENDING').update(status='IN_PROGRESS')
        self.message_user(request, f'成功将 {updated} 个维修任务标记为处理中', messages.INFO)
    mark_in_progress.short_description = '标记为处理中'
    
    def mark_completed(self, request, queryset):
        """标记为已完成"""
        now = timezone.now()
        in_progress_requests = queryset.filter(status='IN_PROGRESS')
        updated = in_progress_requests.update(status='COMPLETED', completed_at=now)
        
        # 创建历史记录
        for repair_request in in_progress_requests:
            MaintenanceHistory.objects.create(
                repair_request=repair_request,
                action_type='COMPLETED',
                operator=request.user,
                description='维修任务已完成'
            )
        
        self.message_user(request, f'成功完成 {updated} 个维修任务', messages.SUCCESS)
    mark_completed.short_description = '标记为已完成'
    
    def mark_cancelled(self, request, queryset):
        """标记为已取消"""
        active_requests = queryset.filter(status__in=['PENDING', 'IN_PROGRESS'])
        updated = active_requests.update(status='CANCELLED')
        
        # 创建历史记录
        for repair_request in active_requests:
            MaintenanceHistory.objects.create(
                repair_request=repair_request,
                action_type='CANCELLED',
                operator=request.user,
                description='维修任务已取消'
            )
        
        self.message_user(request, f'成功取消 {updated} 个维修任务', messages.WARNING)
    mark_cancelled.short_description = '标记为已取消'
    
    def set_high_priority(self, request, queryset):
        """设置为高优先级"""
        updated = queryset.update(priority='HIGH')
        self.message_user(request, f'成功将 {updated} 个维修任务设置为高优先级', messages.WARNING)
    set_high_priority.short_description = '设置为高优先级'
    
    def export_repair_data(self, request, queryset):
        """导出维修数据"""
        count = queryset.count()
        self.message_user(request, f'已准备导出 {count} 条维修记录', messages.INFO)
    export_repair_data.short_description = '导出维修数据'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'equipment', 'reporter', 'assigned_to'
        )

@admin.register(MaintenanceHistory)
class MaintenanceHistoryAdmin(admin.ModelAdmin):
    """维修历史管理"""
    list_display = ['repair_request', 'action_type_display', 'operator', 
                   'description_preview', 'created_at']
    list_filter = ['action_type', 'created_at', 'operator']
    search_fields = ['repair_request__equipment__name', 'operator__real_name', 
                    'description', 'notes']
    readonly_fields = ['repair_request', 'action_type', 'operator', 'description', 
                      'notes', 'created_at']
    raw_id_fields = ['repair_request', 'operator']
    date_hierarchy = 'created_at'
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser
    
    def action_type_display(self, obj):
        """操作类型显示"""
        action_colors = {
            'CREATED': '#17a2b8',
            'ASSIGNED': '#007bff',
            'IN_PROGRESS': '#ffc107',
            'COMPLETED': '#28a745',
            'CANCELLED': '#6c757d',
            'FEEDBACK': '#fd7e14'
        }
        action_icons = {
            'CREATED': '📝',
            'ASSIGNED': '👤',
            'IN_PROGRESS': '🔧',
            'COMPLETED': '✅',
            'CANCELLED': '❌',
            'FEEDBACK': '💬'
        }
        color = action_colors.get(obj.action_type, '#6c757d')
        icon = action_icons.get(obj.action_type, '📋')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{} {}</span>',
            color, icon, obj.get_action_type_display()
        )
    action_type_display.short_description = '操作类型'
    
    def description_preview(self, obj):
        """描述预览"""
        if obj.description:
            preview = obj.description[:50] + '...' if len(obj.description) > 50 else obj.description
            return format_html('<span title="{}">{}</span>', obj.description, preview)
        return '无描述'
    description_preview.short_description = '操作描述'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'repair_request__equipment', 'operator'
        )

@admin.register(MaintenanceNotification)
class MaintenanceNotificationAdmin(admin.ModelAdmin):
    """维修通知管理"""
    list_display = ['recipient', 'notification_type_display', 'title', 'is_read_display', 
                   'created_at', 'read_at']
    list_filter = ['notification_type', 'is_read', 'created_at']
    search_fields = ['recipient__real_name', 'title', 'content']
    readonly_fields = ['repair_request', 'recipient', 'notification_type', 'title', 
                      'content', 'created_at', 'read_at']
    raw_id_fields = ['repair_request', 'recipient']
    date_hierarchy = 'created_at'
    
    actions = ['mark_as_read', 'mark_as_unread']
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser
    
    def notification_type_display(self, obj):
        """通知类型显示"""
        type_colors = {
            'NEW_REPAIR': '#17a2b8',
            'REPAIR_ASSIGNED': '#007bff',
            'REPAIR_COMPLETED': '#28a745',
            'REPAIR_CANCELLED': '#6c757d'
        }
        type_icons = {
            'NEW_REPAIR': '🆕',
            'REPAIR_ASSIGNED': '👤',
            'REPAIR_COMPLETED': '✅',
            'REPAIR_CANCELLED': '❌'
        }
        color = type_colors.get(obj.notification_type, '#6c757d')
        icon = type_icons.get(obj.notification_type, '📢')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{} {}</span>',
            color, icon, obj.get_notification_type_display()
        )
    notification_type_display.short_description = '通知类型'
    
    def is_read_display(self, obj):
        """阅读状态显示"""
        if obj.is_read:
            return format_html('<span style="color: green;">✓ 已读</span>')
        return format_html('<span style="color: orange; font-weight: bold;">● 未读</span>')
    is_read_display.short_description = '阅读状态'
    
    def mark_as_read(self, request, queryset):
        """标记为已读"""
        now = timezone.now()
        updated = queryset.filter(is_read=False).update(is_read=True, read_at=now)
        self.message_user(request, f'成功标记 {updated} 条通知为已读', messages.SUCCESS)
    mark_as_read.short_description = '标记为已读'
    
    def mark_as_unread(self, request, queryset):
        """标记为未读"""
        updated = queryset.update(is_read=False, read_at=None)
        self.message_user(request, f'成功标记 {updated} 条通知为未读', messages.INFO)
    mark_as_unread.short_description = '标记为未读'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'repair_request__equipment', 'recipient'
        )

# 自定义管理后台标题
admin.site.site_header = '实验室设备管理系统'
admin.site.site_title = '维护管理后台'
admin.site.index_title = '维护管理控制台'