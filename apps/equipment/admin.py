# 设备管理模块 Django Admin 配置
from django.contrib import admin
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from django.urls import reverse
from django.http import HttpResponseRedirect
from django.contrib import messages
from django.db.models import Count, Q
from .models import EquipmentCategory, Laboratory, Equipment, EquipmentMaintenance
from config import EQUIPMENT_STATUS

@admin.register(EquipmentCategory)
class EquipmentCategoryAdmin(admin.ModelAdmin):
    """设备分类管理"""
    list_display = ['name', 'equipment_count', 'is_high_risk_display', 'created_at']
    list_filter = ['is_high_risk', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('基本信息', {
            'fields': ('name', 'description')
        }),
        ('安全设置', {
            'fields': ('is_high_risk',)
        }),
        ('系统信息', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def equipment_count(self, obj):
        """设备数量"""
        count = obj.equipments.count()
        if count > 0:
            url = reverse('admin:equipment_equipment_changelist') + f'?category__id__exact={obj.id}'
            return format_html('<a href="{}">{} 台</a>', url, count)
        return '0 台'
    equipment_count.short_description = '设备数量'
    
    def is_high_risk_display(self, obj):
        """高风险设备显示"""
        if obj.is_high_risk:
            return format_html('<span style="color: red; font-weight: bold;">⚠️ 高风险</span>')
        return format_html('<span style="color: green;">✓ 普通</span>')
    is_high_risk_display.short_description = '风险等级'
    
    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            equipment_count=Count('equipments')
        )

@admin.register(Laboratory)
class LaboratoryAdmin(admin.ModelAdmin):
    """实验室管理"""
    list_display = ['name', 'lab_type_display', 'location', 'capacity', 'equipment_count',
                   'manager_display', 'is_open_lab_display', 'is_active_display']
    list_filter = ['lab_type', 'is_open_lab', 'is_active', 'created_at']
    search_fields = ['name', 'location', 'description']
    readonly_fields = ['created_at']
    filter_horizontal = ['manager']
    
    fieldsets = (
        ('基本信息', {
            'fields': ('name', 'lab_type', 'location', 'description')
        }),
        ('容量设置', {
            'fields': ('capacity', 'is_open_lab')
        }),
        ('管理设置', {
            'fields': ('manager', 'is_active')
        }),
        ('系统信息', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['activate_labs', 'deactivate_labs']
    
    def lab_type_display(self, obj):
        """实验室类型显示"""
        type_colors = {
            'PHYSICS': '#FF6B6B',
            'CHEMISTRY': '#4ECDC4', 
            'BIOLOGY': '#45B7D1',
            'COMPUTER': '#96CEB4',
            'ENGINEERING': '#FFEAA7',
            'OTHER': '#DDA0DD'
        }
        color = type_colors.get(obj.lab_type, '#999999')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 2px 8px; border-radius: 3px; font-size: 12px;">{}</span>',
            color, obj.get_lab_type_display()
        )
    lab_type_display.short_description = '实验室类型'

    def manager_display(self, obj):
        """管理员显示"""
        managers = obj.manager.all()
        if managers:
            return ', '.join([m.real_name for m in managers[:3]])  # 最多显示3个管理员
        return '无管理员'
    manager_display.short_description = '管理员'

    def equipment_count(self, obj):
        """设备数量"""
        count = obj.equipments.count()
        if count > 0:
            url = reverse('admin:equipment_equipment_changelist') + f'?laboratory__id__exact={obj.id}'
            return format_html('<a href="{}">{} 台</a>', url, count)
        return '0 台'
    equipment_count.short_description = '设备数量'
    
    def is_open_lab_display(self, obj):
        """开放实验室显示"""
        if obj.is_open_lab:
            return format_html('<span style="color: blue;">🔓 开放</span>')
        return format_html('<span style="color: orange;">🔒 专用</span>')
    is_open_lab_display.short_description = '实验室类型'
    
    def is_active_display(self, obj):
        """启用状态显示"""
        if obj.is_active:
            return format_html('<span style="color: green;">✓ 启用</span>')
        return format_html('<span style="color: red;">✗ 禁用</span>')
    is_active_display.short_description = '状态'
    
    def activate_labs(self, request, queryset):
        """批量启用实验室"""
        updated = queryset.update(is_active=True)
        self.message_user(request, f'成功启用 {updated} 个实验室', messages.SUCCESS)
    activate_labs.short_description = '启用选中的实验室'
    
    def deactivate_labs(self, request, queryset):
        """批量禁用实验室"""
        updated = queryset.update(is_active=False)
        self.message_user(request, f'成功禁用 {updated} 个实验室', messages.WARNING)
    deactivate_labs.short_description = '禁用选中的实验室'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('manager').annotate(
            equipment_count=Count('equipments')
        )

@admin.register(Equipment)
class EquipmentAdmin(admin.ModelAdmin):
    """设备管理"""
    list_display = ['name', 'serial_number', 'category', 'laboratory', 'status_display', 
                   'price', 'image_preview', 'qr_code_display', 'warranty_status']
    list_filter = ['status', 'category', 'laboratory', 'purchase_date', 'warranty_date']
    search_fields = ['name', 'model', 'serial_number', 'qr_code']
    readonly_fields = ['qr_code', 'created_at', 'updated_at', 'image_preview_large']
    raw_id_fields = ['category', 'laboratory']
    date_hierarchy = 'purchase_date'
    
    fieldsets = (
        ('基本信息', {
            'fields': ('name', 'model', 'serial_number', 'category', 'laboratory', 'location')
        }),
        ('状态信息', {
            'fields': ('status', 'qr_code')
        }),
        ('财务信息', {
            'fields': ('price', 'purchase_date', 'warranty_date')
        }),
        ('技术信息', {
            'fields': ('specifications', 'manual_file', 'image', 'image_preview_large')
        }),
        ('安全信息', {
            'fields': ('safety_notice',),
            'classes': ('collapse',)
        }),
        ('系统信息', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['set_available', 'set_maintenance', 'set_broken', 'export_qr_codes']
    
    def status_display(self, obj):
        """状态显示"""
        status_colors = {
            'AVAILABLE': '#28a745',
            'IN_USE': '#007bff',
            'MAINTENANCE': '#ffc107',
            'BROKEN': '#dc3545',
            'RETIRED': '#6c757d'
        }
        color = status_colors.get(obj.status, '#6c757d')
        status_text = EQUIPMENT_STATUS.get(obj.status, obj.status)
        return format_html(
            '<span style="background-color: {}; color: white; padding: 2px 8px; border-radius: 3px; font-size: 12px;">{}</span>',
            color, status_text
        )
    status_display.short_description = '设备状态'
    
    def image_preview(self, obj):
        """图片预览（列表）"""
        if obj.image:
            return format_html('<img src="{}" style="width: 50px; height: 50px; object-fit: cover; border-radius: 4px;" />', obj.image.url)
        return '无图片'
    image_preview.short_description = '设备图片'
    
    def image_preview_large(self, obj):
        """图片预览（详情）"""
        if obj.image:
            return format_html('<img src="{}" style="max-width: 300px; max-height: 300px; border-radius: 8px;" />', obj.image.url)
        return '无图片'
    image_preview_large.short_description = '设备图片预览'
    
    def qr_code_display(self, obj):
        """二维码显示"""
        if obj.qr_code:
            return format_html('<code style="background: #f8f9fa; padding: 2px 4px; border-radius: 3px;">{}</code>', obj.qr_code[:8] + '...')
        return '未生成'
    qr_code_display.short_description = '二维码'
    
    def warranty_status(self, obj):
        """保修状态"""
        if not obj.warranty_date:
            return '无保修信息'
        
        from datetime import date
        today = date.today()
        if obj.warranty_date < today:
            return format_html('<span style="color: red;">已过保</span>')
        elif (obj.warranty_date - today).days <= 30:
            return format_html('<span style="color: orange;">即将过保</span>')
        else:
            return format_html('<span style="color: green;">保修中</span>')
    warranty_status.short_description = '保修状态'
    
    def set_available(self, request, queryset):
        """批量设置为可用"""
        updated = queryset.update(status='AVAILABLE')
        self.message_user(request, f'成功将 {updated} 台设备设置为可用状态', messages.SUCCESS)
    set_available.short_description = '设置为可用状态'
    
    def set_maintenance(self, request, queryset):
        """批量设置为维护中"""
        updated = queryset.update(status='MAINTENANCE')
        self.message_user(request, f'成功将 {updated} 台设备设置为维护状态', messages.WARNING)
    set_maintenance.short_description = '设置为维护状态'
    
    def set_broken(self, request, queryset):
        """批量设置为故障"""
        updated = queryset.update(status='BROKEN')
        self.message_user(request, f'成功将 {updated} 台设备设置为故障状态', messages.ERROR)
    set_broken.short_description = '设置为故障状态'
    
    def export_qr_codes(self, request, queryset):
        """导出二维码"""
        # 这里可以实现二维码导出功能
        count = queryset.count()
        self.message_user(request, f'已准备导出 {count} 个设备的二维码', messages.INFO)
    export_qr_codes.short_description = '导出设备二维码'

@admin.register(EquipmentMaintenance)
class EquipmentMaintenanceAdmin(admin.ModelAdmin):
    """设备维护记录管理"""
    list_display = ['equipment', 'maintenance_type_display', 'maintainer', 'cost', 
                   'start_date', 'end_date', 'is_completed_display', 'created_by']
    list_filter = ['maintenance_type', 'is_completed', 'start_date', 'created_at']
    search_fields = ['equipment__name', 'equipment__serial_number', 'maintainer', 'description']
    readonly_fields = ['created_at']
    raw_id_fields = ['equipment', 'created_by']
    date_hierarchy = 'start_date'
    
    fieldsets = (
        ('维护信息', {
            'fields': ('equipment', 'maintenance_type', 'description')
        }),
        ('执行信息', {
            'fields': ('maintainer', 'cost', 'start_date', 'end_date', 'is_completed')
        }),
        ('系统信息', {
            'fields': ('created_by', 'created_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['mark_completed', 'mark_incomplete']
    
    def maintenance_type_display(self, obj):
        """维护类型显示"""
        type_colors = {
            'ROUTINE': '#28a745',
            'REPAIR': '#ffc107', 
            'UPGRADE': '#007bff'
        }
        color = type_colors.get(obj.maintenance_type, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 2px 8px; border-radius: 3px; font-size: 12px;">{}</span>',
            color, obj.get_maintenance_type_display()
        )
    maintenance_type_display.short_description = '维护类型'
    
    def is_completed_display(self, obj):
        """完成状态显示"""
        if obj.is_completed:
            return format_html('<span style="color: green;">✓ 已完成</span>')
        return format_html('<span style="color: orange;">⏳ 进行中</span>')
    is_completed_display.short_description = '完成状态'
    
    def mark_completed(self, request, queryset):
        """批量标记为已完成"""
        from django.utils import timezone
        updated = queryset.filter(is_completed=False).update(
            is_completed=True,
            end_date=timezone.now()
        )
        self.message_user(request, f'成功标记 {updated} 条维护记录为已完成', messages.SUCCESS)
    mark_completed.short_description = '标记为已完成'
    
    def mark_incomplete(self, request, queryset):
        """批量标记为未完成"""
        updated = queryset.update(is_completed=False, end_date=None)
        self.message_user(request, f'成功标记 {updated} 条维护记录为未完成', messages.WARNING)
    mark_incomplete.short_description = '标记为未完成'

# 自定义管理后台标题
admin.site.site_header = '实验室设备管理系统'
admin.site.site_title = '设备管理后台'
admin.site.index_title = '设备管理控制台'