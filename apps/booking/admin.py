# 预约管理模块 Django Admin 配置
from django.contrib import admin
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from django.urls import reverse
from django.http import HttpResponseRedirect
from django.contrib import messages
from django.db.models import Count, Q
from django.utils import timezone
from .models import (
    BookingRequest, BookingApproval, BookingUsage, AutoApprovalRule,
    RiskAgreement, RiskAgreementSignature, AuditLog, 
    EquipmentFeedback, LaboratoryFeedback
)
from config import BOOKING_STATUS

class BookingApprovalInline(admin.TabularInline):
    """预约审批内联"""
    model = BookingApproval
    extra = 0
    readonly_fields = ['approver', 'approval_level', 'action', 'comment', 'created_at']
    can_delete = False

class BookingUsageInline(admin.StackedInline):
    """使用记录内联"""
    model = BookingUsage
    extra = 0
    readonly_fields = ['actual_start_time', 'actual_end_time']

@admin.register(BookingRequest)
class BookingRequestAdmin(admin.ModelAdmin):
    """预约申请管理"""
    list_display = ['booking_id', 'user', 'target_display', 'project_name', 'time_range', 
                   'status_display', 'safety_status', 'created_at']
    list_filter = ['status', 'safety_agreement_signed', 'risk_agreement_signed', 
                  'requires_risk_agreement', 'start_time', 'created_at']
    search_fields = ['booking_id', 'user__real_name', 'user__username', 'project_name', 
                    'equipment__name', 'laboratory__name']
    readonly_fields = ['booking_id', 'created_at', 'updated_at']
    raw_id_fields = ['user', 'equipment', 'laboratory', 'supervisor']
    date_hierarchy = 'start_time'
    inlines = [BookingApprovalInline, BookingUsageInline]
    
    fieldsets = (
        ('基本信息', {
            'fields': ('booking_id', 'user', 'equipment', 'laboratory')
        }),
        ('预约时间', {
            'fields': ('start_time', 'end_time')
        }),
        ('项目信息', {
            'fields': ('project_name', 'project_description', 'participant_count', 
                      'supervisor', 'supervisor_name')
        }),
        ('状态信息', {
            'fields': ('status',)
        }),
        ('安全协议', {
            'fields': ('safety_agreement_signed', 'safety_signature', 
                      'requires_risk_agreement', 'risk_agreement_signed'),
            'classes': ('collapse',)
        }),
        ('系统信息', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['approve_bookings', 'reject_bookings', 'cancel_bookings', 'export_bookings']
    
    def target_display(self, obj):
        """预约目标显示"""
        if obj.equipment:
            return format_html(
                '<span style="color: #007bff;">🔧 {}</span>',
                obj.equipment.name
            )
        elif obj.laboratory:
            return format_html(
                '<span style="color: #28a745;">🏢 {}</span>',
                obj.laboratory.name
            )
        return '未指定'
    target_display.short_description = '预约目标'
    
    def time_range(self, obj):
        """时间范围显示"""
        start = obj.start_time.strftime('%m-%d %H:%M')
        end = obj.end_time.strftime('%m-%d %H:%M')
        duration = obj.end_time - obj.start_time
        hours = duration.total_seconds() / 3600
        return format_html(
            '{} ~ {}<br><small style="color: #666;">({} 小时)</small>',
            start, end, f'{hours:.1f}'
        )
    time_range.short_description = '预约时间'
    
    def status_display(self, obj):
        """状态显示"""
        status_colors = {
            'PENDING': '#ffc107',
            'APPROVED': '#28a745',
            'REJECTED': '#dc3545',
            'CANCELLED': '#6c757d',
            'IN_USE': '#007bff',
            'COMPLETED': '#17a2b8',
            'OVERDUE': '#fd7e14'
        }
        color = status_colors.get(obj.status, '#6c757d')
        status_text = BOOKING_STATUS.get(obj.status, obj.status)
        return format_html(
            '<span style="background-color: {}; color: white; padding: 2px 8px; border-radius: 3px; font-size: 12px;">{}</span>',
            color, status_text
        )
    status_display.short_description = '预约状态'
    
    def safety_status(self, obj):
        """安全状态显示"""
        status_parts = []
        
        if obj.safety_agreement_signed:
            status_parts.append('<span style="color: green;">✓ 安全协议</span>')
        else:
            status_parts.append('<span style="color: red;">✗ 安全协议</span>')
            
        if obj.requires_risk_agreement:
            if obj.risk_agreement_signed:
                status_parts.append('<span style="color: green;">✓ 风险同意</span>')
            else:
                status_parts.append('<span style="color: red;">✗ 风险同意</span>')
        
        return format_html('<br>'.join(status_parts))
    safety_status.short_description = '安全状态'
    
    def approve_bookings(self, request, queryset):
        """批量批准预约"""
        pending_bookings = queryset.filter(status='PENDING')
        updated = pending_bookings.update(status='APPROVED')
        self.message_user(request, f'成功批准 {updated} 个预约申请', messages.SUCCESS)
    approve_bookings.short_description = '批准选中的预约'
    
    def reject_bookings(self, request, queryset):
        """批量拒绝预约"""
        pending_bookings = queryset.filter(status='PENDING')
        updated = pending_bookings.update(status='REJECTED')
        self.message_user(request, f'成功拒绝 {updated} 个预约申请', messages.WARNING)
    reject_bookings.short_description = '拒绝选中的预约'
    
    def cancel_bookings(self, request, queryset):
        """批量取消预约"""
        active_bookings = queryset.filter(status__in=['PENDING', 'APPROVED'])
        updated = active_bookings.update(status='CANCELLED')
        self.message_user(request, f'成功取消 {updated} 个预约申请', messages.INFO)
    cancel_bookings.short_description = '取消选中的预约'
    
    def export_bookings(self, request, queryset):
        """导出预约数据"""
        count = queryset.count()
        self.message_user(request, f'已准备导出 {count} 条预约记录', messages.INFO)
    export_bookings.short_description = '导出预约数据'

@admin.register(BookingApproval)
class BookingApprovalAdmin(admin.ModelAdmin):
    """审批记录管理"""
    list_display = ['booking', 'approver', 'approval_level_display', 'action_display', 
                   'comment_preview', 'created_at']
    list_filter = ['approval_level', 'action', 'created_at']
    search_fields = ['booking__booking_id', 'approver__real_name', 'comment']
    readonly_fields = ['created_at']
    raw_id_fields = ['booking', 'approver']
    
    def approval_level_display(self, obj):
        """审批级别显示"""
        level_map = {1: '指导教师', 2: '实验室管理员'}
        level_text = level_map.get(obj.approval_level, f'级别{obj.approval_level}')
        colors = {1: '#007bff', 2: '#28a745'}
        color = colors.get(obj.approval_level, '#6c757d')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color, level_text
        )
    approval_level_display.short_description = '审批级别'
    
    def action_display(self, obj):
        """操作显示"""
        action_colors = {
            'APPROVE': '#28a745',
            'REJECT': '#dc3545',
            'RETURN': '#ffc107'
        }
        color = action_colors.get(obj.action, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 2px 8px; border-radius: 3px; font-size: 12px;">{}</span>',
            color, obj.get_action_display()
        )
    action_display.short_description = '审批操作'
    
    def comment_preview(self, obj):
        """审批意见预览"""
        if obj.comment:
            preview = obj.comment[:50] + '...' if len(obj.comment) > 50 else obj.comment
            return format_html('<span title="{}">{}</span>', obj.comment, preview)
        return '无意见'
    comment_preview.short_description = '审批意见'

@admin.register(BookingUsage)
class BookingUsageAdmin(admin.ModelAdmin):
    """使用记录管理"""
    list_display = ['booking', 'actual_time_range', 'usage_status_display', 
                   'is_completed_display', 'early_return_display']
    list_filter = ['usage_status', 'is_completed', 'is_early_return']
    search_fields = ['booking__booking_id', 'booking__user__real_name', 'usage_notes']
    raw_id_fields = ['booking']
    
    fieldsets = (
        ('预约信息', {
            'fields': ('booking',)
        }),
        ('使用时间', {
            'fields': ('actual_start_time', 'actual_end_time', 'is_early_return', 'early_return_time')
        }),
        ('使用状态', {
            'fields': ('usage_status', 'is_completed')
        }),
        ('使用记录', {
            'fields': ('usage_notes', 'fault_description')
        }),
    )
    
    def actual_time_range(self, obj):
        """实际使用时间"""
        if obj.actual_start_time:
            start = obj.actual_start_time.strftime('%m-%d %H:%M')
            if obj.actual_end_time:
                end = obj.actual_end_time.strftime('%m-%d %H:%M')
                return f'{start} ~ {end}'
            return f'{start} ~ 使用中'
        return '未开始'
    actual_time_range.short_description = '实际使用时间'
    
    def usage_status_display(self, obj):
        """使用状态显示"""
        status_colors = {
            'NORMAL': '#28a745',
            'FAULT': '#dc3545',
            'OVERTIME': '#ffc107'
        }
        color = status_colors.get(obj.usage_status, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 2px 8px; border-radius: 3px; font-size: 12px;">{}</span>',
            color, obj.get_usage_status_display()
        )
    usage_status_display.short_description = '使用状态'
    
    def is_completed_display(self, obj):
        """完成状态显示"""
        if obj.is_completed:
            return format_html('<span style="color: green;">✓ 已完成</span>')
        return format_html('<span style="color: orange;">⏳ 进行中</span>')
    is_completed_display.short_description = '完成状态'
    
    def early_return_display(self, obj):
        """提前归还显示"""
        if obj.is_early_return and obj.early_return_time:
            return format_html(
                '<span style="color: blue;">✓ {}</span>',
                obj.early_return_time.strftime('%m-%d %H:%M')
            )
        return '正常归还'
    early_return_display.short_description = '提前归还'

@admin.register(AutoApprovalRule)
class AutoApprovalRuleAdmin(admin.ModelAdmin):
    """自动审批规则管理"""
    list_display = ['name', 'equipment_category', 'time_range_display', 
                   'max_duration_hours', 'user_score_threshold', 'is_active_display']
    list_filter = ['is_active', 'equipment_category', 'created_at']
    search_fields = ['name']
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('规则基本信息', {
            'fields': ('name', 'equipment_category')
        }),
        ('时间限制', {
            'fields': ('time_range_start', 'time_range_end', 'max_duration_hours')
        }),
        ('用户限制', {
            'fields': ('user_score_threshold',)
        }),
        ('规则状态', {
            'fields': ('is_active',)
        }),
        ('系统信息', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['activate_rules', 'deactivate_rules']
    
    def time_range_display(self, obj):
        """时间范围显示"""
        if obj.time_range_start and obj.time_range_end:
            return f'{obj.time_range_start.strftime("%H:%M")} - {obj.time_range_end.strftime("%H:%M")}'
        return '全天'
    time_range_display.short_description = '适用时间段'
    
    def is_active_display(self, obj):
        """启用状态显示"""
        if obj.is_active:
            return format_html('<span style="color: green;">✓ 启用</span>')
        return format_html('<span style="color: red;">✗ 禁用</span>')
    is_active_display.short_description = '状态'
    
    def activate_rules(self, request, queryset):
        """批量启用规则"""
        updated = queryset.update(is_active=True)
        self.message_user(request, f'成功启用 {updated} 条规则', messages.SUCCESS)
    activate_rules.short_description = '启用选中的规则'
    
    def deactivate_rules(self, request, queryset):
        """批量禁用规则"""
        updated = queryset.update(is_active=False)
        self.message_user(request, f'成功禁用 {updated} 条规则', messages.WARNING)
    deactivate_rules.short_description = '禁用选中的规则'

@admin.register(RiskAgreement)
class RiskAgreementAdmin(admin.ModelAdmin):
    """风险同意书管理"""
    list_display = ['title', 'version', 'is_active_display', 'signature_count', 
                   'created_by', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['title', 'content', 'version']
    readonly_fields = ['created_at', 'updated_at', 'signature_count']
    raw_id_fields = ['created_by']
    
    fieldsets = (
        ('同意书信息', {
            'fields': ('title', 'version', 'content')
        }),
        ('状态设置', {
            'fields': ('is_active',)
        }),
        ('统计信息', {
            'fields': ('signature_count',),
            'classes': ('collapse',)
        }),
        ('系统信息', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def signature_count(self, obj):
        """签名数量"""
        count = obj.signatures.count()
        if count > 0:
            url = reverse('admin:booking_riskagreementsignature_changelist') + f'?agreement__id__exact={obj.id}'
            return format_html('<a href="{}">{} 次</a>', url, count)
        return '0 次'
    signature_count.short_description = '签名次数'
    
    def is_active_display(self, obj):
        """启用状态显示"""
        if obj.is_active:
            return format_html('<span style="color: green;">✓ 启用</span>')
        return format_html('<span style="color: red;">✗ 禁用</span>')
    is_active_display.short_description = '状态'

@admin.register(RiskAgreementSignature)
class RiskAgreementSignatureAdmin(admin.ModelAdmin):
    """签名记录管理"""
    list_display = ['user', 'agreement', 'booking', 'signature_preview', 
                   'ip_address', 'is_confirmed_display', 'signed_at']
    list_filter = ['is_confirmed', 'signed_at']
    search_fields = ['user__real_name', 'agreement__title', 'booking__booking_id']
    readonly_fields = ['signed_at', 'signature_preview_large']
    raw_id_fields = ['booking', 'agreement', 'user']
    
    fieldsets = (
        ('签名信息', {
            'fields': ('user', 'agreement', 'booking')
        }),
        ('签名数据', {
            'fields': ('signature_image', 'signature_preview_large', 'is_confirmed')
        }),
        ('技术信息', {
            'fields': ('ip_address', 'user_agent'),
            'classes': ('collapse',)
        }),
        ('系统信息', {
            'fields': ('signed_at',),
            'classes': ('collapse',)
        }),
    )
    
    def signature_preview(self, obj):
        """签名预览（列表）"""
        if obj.signature_image:
            return format_html(
                '<img src="{}" style="width: 80px; height: 30px; object-fit: contain; border: 1px solid #ddd;" />',
                obj.signature_image.url
            )
        return '无签名'
    signature_preview.short_description = '签名预览'
    
    def signature_preview_large(self, obj):
        """签名预览（详情）"""
        if obj.signature_image:
            return format_html(
                '<img src="{}" style="max-width: 400px; max-height: 150px; border: 1px solid #ddd;" />',
                obj.signature_image.url
            )
        return '无签名'
    signature_preview_large.short_description = '签名图片'
    
    def is_confirmed_display(self, obj):
        """确认状态显示"""
        if obj.is_confirmed:
            return format_html('<span style="color: green;">✓ 已确认</span>')
        return format_html('<span style="color: orange;">⏳ 待确认</span>')
    is_confirmed_display.short_description = '确认状态'

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    """审计日志管理"""
    list_display = ['user', 'action_display', 'model_name', 'object_repr', 
                   'ip_address', 'created_at']
    list_filter = ['action', 'model_name', 'created_at']
    search_fields = ['user__real_name', 'object_repr', 'ip_address']
    readonly_fields = ['user', 'action', 'model_name', 'object_id', 'object_repr', 
                      'changes', 'ip_address', 'user_agent', 'created_at']
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False
    
    def action_display(self, obj):
        """操作显示"""
        action_colors = {
            'CREATE': '#28a745',
            'UPDATE': '#007bff',
            'DELETE': '#dc3545',
            'SIGN': '#17a2b8',
            'APPROVE': '#28a745',
            'REJECT': '#dc3545'
        }
        color = action_colors.get(obj.action, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 2px 8px; border-radius: 3px; font-size: 12px;">{}</span>',
            color, obj.get_action_display()
        )
    action_display.short_description = '操作类型'

@admin.register(EquipmentFeedback)
class EquipmentFeedbackAdmin(admin.ModelAdmin):
    """设备反馈管理"""
    list_display = ['user_display', 'equipment_name', 'equipment_condition_display', 
                   'usage_experience_display', 'needs_maintenance_display', 'created_at']
    list_filter = ['equipment_condition', 'usage_experience', 'needs_maintenance', 
                  'maintenance_priority', 'is_anonymous', 'created_at']
    search_fields = ['user__real_name', 'booking__equipment__name', 'feedback_content']
    readonly_fields = ['created_at']
    raw_id_fields = ['booking', 'user']
    
    fieldsets = (
        ('反馈基本信息', {
            'fields': ('user', 'booking', 'is_anonymous')
        }),
        ('设备评价', {
            'fields': ('equipment_condition', 'usage_experience')
        }),
        ('反馈内容', {
            'fields': ('feedback_content',)
        }),
        ('维修需求', {
            'fields': ('needs_maintenance', 'maintenance_description', 'maintenance_priority')
        }),
        ('附加信息', {
            'fields': ('images',),
            'classes': ('collapse',)
        }),
        ('系统信息', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def user_display(self, obj):
        """用户显示"""
        if obj.is_anonymous:
            return format_html('<span style="color: #666;">匿名用户</span>')
        return obj.user.real_name
    user_display.short_description = '反馈用户'
    
    def equipment_name(self, obj):
        """设备名称"""
        if obj.booking.equipment:
            return obj.booking.equipment.name
        return '未知设备'
    equipment_name.short_description = '设备名称'
    
    def equipment_condition_display(self, obj):
        """设备状态显示"""
        condition_colors = {
            'EXCELLENT': '#28a745',
            'GOOD': '#17a2b8',
            'FAIR': '#ffc107',
            'POOR': '#dc3545'
        }
        color = condition_colors.get(obj.equipment_condition, '#6c757d')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color, obj.get_equipment_condition_display()
        )
    equipment_condition_display.short_description = '设备状态'
    
    def usage_experience_display(self, obj):
        """使用体验显示"""
        experience_colors = {
            'VERY_SATISFIED': '#28a745',
            'SATISFIED': '#17a2b8',
            'NEUTRAL': '#ffc107',
            'DISSATISFIED': '#dc3545'
        }
        color = experience_colors.get(obj.usage_experience, '#6c757d')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color, obj.get_usage_experience_display()
        )
    usage_experience_display.short_description = '使用体验'
    
    def needs_maintenance_display(self, obj):
        """维修需求显示"""
        if obj.needs_maintenance:
            priority_colors = {
                'LOW': '#17a2b8',
                'MEDIUM': '#ffc107',
                'HIGH': '#fd7e14',
                'URGENT': '#dc3545'
            }
            color = priority_colors.get(obj.maintenance_priority, '#dc3545')
            return format_html(
                '<span style="color: {}; font-weight: bold;">⚠️ {}</span>',
                color, obj.get_maintenance_priority_display()
            )
        return format_html('<span style="color: green;">✓ 无需维修</span>')
    needs_maintenance_display.short_description = '维修需求'

@admin.register(LaboratoryFeedback)
class LaboratoryFeedbackAdmin(admin.ModelAdmin):
    """实验室反馈管理"""
    list_display = ['user_display', 'laboratory_name', 'overall_satisfaction_display', 
                   'environment_rating_display', 'needs_maintenance_display', 'created_at']
    list_filter = ['overall_satisfaction', 'environment_rating', 'equipment_availability',
                  'cleanliness_rating', 'safety_rating', 'needs_maintenance', 'created_at']
    search_fields = ['user__real_name', 'booking__laboratory__name', 'feedback_content']
    readonly_fields = ['created_at']
    raw_id_fields = ['booking', 'user']
    
    fieldsets = (
        ('反馈基本信息', {
            'fields': ('user', 'booking', 'is_anonymous')
        }),
        ('实验室评价', {
            'fields': ('environment_rating', 'equipment_availability', 
                      'cleanliness_rating', 'safety_rating', 'overall_satisfaction')
        }),
        ('反馈内容', {
            'fields': ('feedback_content', 'suggestions')
        }),
        ('维护需求', {
            'fields': ('needs_maintenance', 'maintenance_description', 'maintenance_priority')
        }),
        ('附加信息', {
            'fields': ('images',),
            'classes': ('collapse',)
        }),
        ('系统信息', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def user_display(self, obj):
        """用户显示"""
        if obj.is_anonymous:
            return format_html('<span style="color: #666;">匿名用户</span>')
        return obj.user.real_name
    user_display.short_description = '反馈用户'
    
    def laboratory_name(self, obj):
        """实验室名称"""
        if obj.booking.laboratory:
            return obj.booking.laboratory.name
        return '未知实验室'
    laboratory_name.short_description = '实验室名称'
    
    def overall_satisfaction_display(self, obj):
        """总体满意度显示"""
        satisfaction_colors = {
            'VERY_SATISFIED': '#28a745',
            'SATISFIED': '#17a2b8',
            'NEUTRAL': '#ffc107',
            'DISSATISFIED': '#dc3545'
        }
        color = satisfaction_colors.get(obj.overall_satisfaction, '#6c757d')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color, obj.get_overall_satisfaction_display()
        )
    overall_satisfaction_display.short_description = '总体满意度'
    
    def environment_rating_display(self, obj):
        """环境评价显示"""
        rating_colors = {
            'EXCELLENT': '#28a745',
            'GOOD': '#17a2b8',
            'FAIR': '#ffc107',
            'POOR': '#dc3545'
        }
        color = rating_colors.get(obj.environment_rating, '#6c757d')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color, obj.get_environment_rating_display()
        )
    environment_rating_display.short_description = '环境评价'
    
    def needs_maintenance_display(self, obj):
        """维护需求显示"""
        if obj.needs_maintenance:
            priority_colors = {
                'LOW': '#17a2b8',
                'MEDIUM': '#ffc107',
                'HIGH': '#fd7e14',
                'URGENT': '#dc3545'
            }
            color = priority_colors.get(obj.maintenance_priority, '#dc3545')
            return format_html(
                '<span style="color: {}; font-weight: bold;">⚠️ {}</span>',
                color, obj.get_maintenance_priority_display()
            )
        return format_html('<span style="color: green;">✓ 无需维护</span>')
    needs_maintenance_display.short_description = '维护需求'