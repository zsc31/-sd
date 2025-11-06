# 审批管理模块 Django Admin 配置
from django.contrib import admin
from django.utils.html import format_html
from django.contrib import messages
from django.db.models import Count
from .models import ApprovalWorkflow, ApprovalStep
from config import ROLES

class ApprovalStepInline(admin.TabularInline):
    """审批步骤内联"""
    model = ApprovalStep
    extra = 1
    fields = ['step_order', 'step_name', 'approver_role', 'is_required', 'timeout_hours']
    ordering = ['step_order']

@admin.register(ApprovalWorkflow)
class ApprovalWorkflowAdmin(admin.ModelAdmin):
    """审批工作流管理"""
    list_display = ['name', 'step_count', 'is_active_display', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at']
    inlines = [ApprovalStepInline]
    
    fieldsets = (
        ('基本信息', {
            'fields': ('name', 'description')
        }),
        ('状态设置', {
            'fields': ('is_active',)
        }),
        ('系统信息', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['activate_workflows', 'deactivate_workflows', 'duplicate_workflows']
    
    def step_count(self, obj):
        """步骤数量"""
        count = obj.steps.count()
        if count > 0:
            return format_html(
                '<span style="background-color: #007bff; color: white; padding: 2px 8px; border-radius: 3px; font-size: 12px;">{} 步</span>',
                count
            )
        return format_html('<span style="color: #dc3545;">未配置</span>')
    step_count.short_description = '审批步骤'
    
    def is_active_display(self, obj):
        """启用状态显示"""
        if obj.is_active:
            return format_html('<span style="color: green;">✓ 启用</span>')
        return format_html('<span style="color: red;">✗ 禁用</span>')
    is_active_display.short_description = '状态'
    
    def activate_workflows(self, request, queryset):
        """批量启用工作流"""
        updated = queryset.update(is_active=True)
        self.message_user(request, f'成功启用 {updated} 个工作流', messages.SUCCESS)
    activate_workflows.short_description = '启用选中的工作流'
    
    def deactivate_workflows(self, request, queryset):
        """批量禁用工作流"""
        updated = queryset.update(is_active=False)
        self.message_user(request, f'成功禁用 {updated} 个工作流', messages.WARNING)
    deactivate_workflows.short_description = '禁用选中的工作流'
    
    def duplicate_workflows(self, request, queryset):
        """复制工作流"""
        count = 0
        for workflow in queryset:
            # 复制工作流
            new_workflow = ApprovalWorkflow.objects.create(
                name=f"{workflow.name} (副本)",
                description=workflow.description,
                is_active=False
            )
            
            # 复制步骤
            for step in workflow.steps.all():
                ApprovalStep.objects.create(
                    workflow=new_workflow,
                    step_order=step.step_order,
                    step_name=step.step_name,
                    approver_role=step.approver_role,
                    is_required=step.is_required,
                    timeout_hours=step.timeout_hours
                )
            count += 1
        
        self.message_user(request, f'成功复制 {count} 个工作流', messages.SUCCESS)
    duplicate_workflows.short_description = '复制选中的工作流'
    
    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            step_count=Count('steps')
        )

@admin.register(ApprovalStep)
class ApprovalStepAdmin(admin.ModelAdmin):
    """审批步骤管理"""
    list_display = ['workflow', 'step_order', 'step_name', 'approver_role_display', 
                   'is_required', 'timeout_hours']
    list_filter = ['approver_role', 'is_required', 'workflow']
    search_fields = ['step_name', 'workflow__name']
    list_editable = ['step_order', 'is_required', 'timeout_hours']
    ordering = ['workflow', 'step_order']
    
    fieldsets = (
        ('步骤信息', {
            'fields': ('workflow', 'step_order', 'step_name')
        }),
        ('审批设置', {
            'fields': ('approver_role', 'is_required', 'timeout_hours')
        }),
    )
    
    def approver_role_display(self, obj):
        """审批角色显示"""
        role_colors = {
            'STUDENT': '#17a2b8',
            'TEACHER': '#28a745',
            'LAB_ADMIN': '#007bff',
            'SYSTEM_ADMIN': '#dc3545'
        }
        role_name = ROLES.get(obj.approver_role, obj.approver_role)
        color = role_colors.get(obj.approver_role, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 2px 8px; border-radius: 3px; font-size: 12px;">{}</span>',
            color, role_name
        )
    approver_role_display.short_description = '审批角色'
    
    def is_required_display(self, obj):
        """必需状态显示"""
        if obj.is_required:
            return format_html('<span style="color: red;">✓ 必需</span>')
        return format_html('<span style="color: green;">○ 可选</span>')
    is_required_display.short_description = '是否必需'
    
    def timeout_display(self, obj):
        """超时时间显示"""
        if obj.timeout_hours <= 24:
            return format_html(
                '<span style="color: green;">{} 小时</span>',
                obj.timeout_hours
            )
        elif obj.timeout_hours <= 72:
            return format_html(
                '<span style="color: orange;">{} 小时</span>',
                obj.timeout_hours
            )
        else:
            return format_html(
                '<span style="color: red;">{} 小时</span>',
                obj.timeout_hours
            )
    timeout_display.short_description = '超时时间'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('workflow')

# 自定义管理后台标题
admin.site.site_header = '实验室设备管理系统'
admin.site.site_title = '审批管理后台'
admin.site.index_title = '审批管理控制台'