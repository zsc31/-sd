# 管理后台功能增强
from django.contrib import admin
from django.utils.html import format_html
from django.contrib import messages
from django.http import HttpResponse, HttpResponseRedirect
from django.urls import path, reverse
from django.shortcuts import render
from django.db.models import Count, Q, Sum, Avg
from django.utils import timezone
from datetime import datetime, timedelta
import csv
import json
from io import StringIO

from apps.equipment.models import Equipment, Laboratory, EquipmentCategory
from apps.booking.models import BookingRequest
from apps.maintenance.models import RepairRequest
from apps.authentication.models import User

class AdminEnhancementMixin:
    """管理后台增强混入类"""
    
    def get_urls(self):
        """添加自定义URL"""
        urls = super().get_urls()
        custom_urls = [
            path('export-csv/', self.admin_site.admin_view(self.export_csv), name=f'{self.model._meta.app_label}_{self.model._meta.model_name}_export_csv'),
            path('bulk-operations/', self.admin_site.admin_view(self.bulk_operations_view), name=f'{self.model._meta.app_label}_{self.model._meta.model_name}_bulk_operations'),
            path('statistics/', self.admin_site.admin_view(self.statistics_view), name=f'{self.model._meta.app_label}_{self.model._meta.model_name}_statistics'),
        ]
        return custom_urls + urls
    
    def export_csv(self, request):
        """导出CSV文件"""
        response = HttpResponse(content_type='text/csv; charset=utf-8')
        response['Content-Disposition'] = f'attachment; filename="{self.model._meta.verbose_name_plural}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv"'
        response.write('\ufeff')  # UTF-8 BOM
        
        writer = csv.writer(response)
        
        # 写入表头
        field_names = []
        headers = []
        for field in self.list_display:
            if hasattr(self.model, field):
                model_field = self.model._meta.get_field(field)
                headers.append(model_field.verbose_name)
                field_names.append(field)
            elif hasattr(self, field):
                headers.append(field.replace('_', ' ').title())
                field_names.append(field)
        
        writer.writerow(headers)
        
        # 写入数据
        queryset = self.get_queryset(request)
        for obj in queryset:
            row = []
            for field_name in field_names:
                if hasattr(obj, field_name):
                    value = getattr(obj, field_name)
                    if callable(value):
                        value = value()
                    row.append(str(value) if value is not None else '')
                elif hasattr(self, field_name):
                    method = getattr(self, field_name)
                    if callable(method):
                        value = method(obj)
                        # 移除HTML标签
                        if isinstance(value, str) and '<' in value:
                            import re
                            value = re.sub(r'<[^>]+>', '', value)
                        row.append(str(value) if value is not None else '')
            writer.writerow(row)
        
        return response
    
    def bulk_operations_view(self, request):
        """批量操作视图"""
        if request.method == 'POST':
            operation = request.POST.get('operation')
            selected_ids = request.POST.getlist('selected_ids')
            
            if not selected_ids:
                messages.error(request, '请选择要操作的项目')
                return HttpResponseRedirect(request.META.get('HTTP_REFERER', '../'))
            
            queryset = self.model.objects.filter(id__in=selected_ids)
            
            if operation == 'delete':
                count = queryset.count()
                queryset.delete()
                messages.success(request, f'成功删除 {count} 个项目')
            elif operation == 'export':
                return self.export_selected_csv(request, queryset)
            
            return HttpResponseRedirect(request.META.get('HTTP_REFERER', '../'))
        
        # GET请求显示批量操作页面
        context = {
            'title': f'{self.model._meta.verbose_name_plural} 批量操作',
            'model_name': self.model._meta.verbose_name_plural,
            'opts': self.model._meta,
        }
        return render(request, 'admin/bulk_operations.html', context)
    
    def statistics_view(self, request):
        """统计视图"""
        # 基础统计
        total_count = self.model.objects.count()
        
        # 时间统计（如果模型有created_at字段）
        time_stats = {}
        if hasattr(self.model, 'created_at'):
            today = timezone.now().date()
            time_stats = {
                'today': self.model.objects.filter(created_at__date=today).count(),
                'this_week': self.model.objects.filter(created_at__date__gte=today - timedelta(days=7)).count(),
                'this_month': self.model.objects.filter(created_at__date__gte=today - timedelta(days=30)).count(),
            }
        
        context = {
            'title': f'{self.model._meta.verbose_name_plural} 统计',
            'model_name': self.model._meta.verbose_name_plural,
            'total_count': total_count,
            'time_stats': time_stats,
            'opts': self.model._meta,
        }
        return render(request, 'admin/statistics.html', context)
    
    def export_selected_csv(self, request, queryset):
        """导出选中项目的CSV"""
        response = HttpResponse(content_type='text/csv; charset=utf-8')
        response['Content-Disposition'] = f'attachment; filename="selected_{self.model._meta.verbose_name_plural}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv"'
        response.write('\ufeff')  # UTF-8 BOM
        
        writer = csv.writer(response)
        
        # 写入表头
        headers = [field.verbose_name for field in self.model._meta.fields]
        writer.writerow(headers)
        
        # 写入数据
        for obj in queryset:
            row = []
            for field in self.model._meta.fields:
                value = getattr(obj, field.name)
                if callable(value):
                    value = value()
                row.append(str(value) if value is not None else '')
            writer.writerow(row)
        
        return response

class AdvancedFilterMixin:
    """高级过滤器混入类"""
    
    def get_list_filter(self, request):
        """动态生成过滤器"""
        filters = list(super().get_list_filter(request))
        
        # 添加日期范围过滤器
        if hasattr(self.model, 'created_at'):
            filters.append('created_at')
        
        # 添加状态过滤器
        if hasattr(self.model, 'status'):
            filters.append('status')
        
        # 添加用户过滤器
        if hasattr(self.model, 'user'):
            filters.append('user')
        
        return filters

class BulkActionsMixin:
    """批量操作混入类"""
    
    def get_actions(self, request):
        """获取批量操作"""
        actions = super().get_actions(request)
        
        # 添加导出操作
        actions['export_selected_items'] = (
            self.export_selected_items,
            'export_selected_items',
            '导出选中项目'
        )
        
        # 添加批量删除操作（如果用户有权限）
        if request.user.has_perm(f'{self.model._meta.app_label}.delete_{self.model._meta.model_name}'):
            actions['bulk_delete'] = (
                self.bulk_delete,
                'bulk_delete',
                '批量删除选中项目'
            )
        
        return actions
    
    def export_selected_items(self, request, queryset):
        """导出选中项目"""
        response = HttpResponse(content_type='application/json; charset=utf-8')
        response['Content-Disposition'] = f'attachment; filename="export_{self.model._meta.verbose_name_plural}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json"'
        
        data = []
        for obj in queryset:
            item_data = {}
            for field in self.model._meta.fields:
                value = getattr(obj, field.name)
                if hasattr(value, 'isoformat'):  # 日期时间字段
                    value = value.isoformat()
                elif hasattr(value, '__str__'):
                    value = str(value)
                item_data[field.name] = value
            data.append(item_data)
        
        response.write(json.dumps(data, ensure_ascii=False, indent=2))
        return response
    
    export_selected_items.short_description = '导出选中项目为JSON'
    
    def bulk_delete(self, request, queryset):
        """批量删除"""
        count = queryset.count()
        queryset.delete()
        self.message_user(request, f'成功删除 {count} 个 {self.model._meta.verbose_name}', messages.SUCCESS)
    
    bulk_delete.short_description = '批量删除选中项目'

class DashboardMixin:
    """仪表板混入类"""
    
    def changelist_view(self, request, extra_context=None):
        """增强列表视图"""
        extra_context = extra_context or {}
        
        # 添加统计信息
        if hasattr(self, 'get_dashboard_stats'):
            extra_context['dashboard_stats'] = self.get_dashboard_stats()
        
        # 添加图表数据
        if hasattr(self, 'get_chart_data'):
            extra_context['chart_data'] = self.get_chart_data()
        
        return super().changelist_view(request, extra_context)
    
    def get_dashboard_stats(self):
        """获取仪表板统计数据"""
        return {
            'total_count': self.model.objects.count(),
            'active_count': self.model.objects.filter(
                **{f'{self.get_status_field()}': self.get_active_status()}
            ).count() if self.get_status_field() else 0,
        }
    
    def get_status_field(self):
        """获取状态字段名"""
        if hasattr(self.model, 'status'):
            return 'status'
        elif hasattr(self.model, 'is_active'):
            return 'is_active'
        return None
    
    def get_active_status(self):
        """获取活跃状态值"""
        status_field = self.get_status_field()
        if status_field == 'is_active':
            return True
        elif status_field == 'status':
            # 根据不同模型返回不同的活跃状态
            if hasattr(self.model, 'AVAILABLE'):
                return 'AVAILABLE'
            elif hasattr(self.model, 'ACTIVE'):
                return 'ACTIVE'
        return None

# 创建增强的管理后台基类
class EnhancedModelAdmin(AdminEnhancementMixin, AdvancedFilterMixin, 
                        BulkActionsMixin, DashboardMixin, admin.ModelAdmin):
    """增强的模型管理基类"""
    
    # 默认配置
    list_per_page = 25
    list_max_show_all = 200
    preserve_filters = True
    
    # 默认操作
    actions_on_top = True
    actions_on_bottom = True
    
    def get_readonly_fields(self, request, obj=None):
        """动态只读字段"""
        readonly_fields = list(super().get_readonly_fields(request, obj))
        
        # 添加时间戳字段为只读
        if hasattr(self.model, 'created_at') and 'created_at' not in readonly_fields:
            readonly_fields.append('created_at')
        if hasattr(self.model, 'updated_at') and 'updated_at' not in readonly_fields:
            readonly_fields.append('updated_at')
        
        return readonly_fields
    
    def save_model(self, request, obj, form, change):
        """保存模型时的额外处理"""
        # 设置创建者或更新者
        if hasattr(obj, 'created_by') and not change:
            obj.created_by = request.user
        if hasattr(obj, 'updated_by'):
            obj.updated_by = request.user
        
        super().save_model(request, obj, form, change)
        
        # 记录操作日志
        self.log_admin_action(request, obj, change)
    
    def log_admin_action(self, request, obj, change):
        """记录管理员操作日志"""
        try:
            from apps.system_admin.models import SystemLog
            
            action = '更新' if change else '创建'
            SystemLog.objects.create(
                user=request.user,
                action=f'{action}{self.model._meta.verbose_name}',
                target_model=self.model._meta.label,
                target_id=str(obj.pk),
                description=f'{action} {self.model._meta.verbose_name}: {str(obj)}',
                ip_address=self.get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', '')
            )
        except Exception:
            # 忽略日志记录错误
            pass
    
    def get_client_ip(self, request):
        """获取客户端IP地址"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip