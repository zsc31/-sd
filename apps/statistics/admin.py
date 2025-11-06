# 统计分析模块 Django Admin 配置
from django.contrib import admin
from django.utils.html import format_html
from django.contrib import messages
from django.db.models import Sum, Avg, Max, Min, Count
from django.urls import reverse
from .models import UsageStatistics, UserStatistics

@admin.register(UsageStatistics)
class UsageStatisticsAdmin(admin.ModelAdmin):
    """使用统计管理"""
    list_display = ['equipment', 'date', 'total_bookings', 'total_usage_hours_display', 
                   'utilization_rate_display', 'fault_count_display']
    list_filter = ['date', 'equipment__category', 'equipment__laboratory']
    search_fields = ['equipment__name', 'equipment__serial_number']
    readonly_fields = ['equipment', 'date', 'total_bookings', 'total_usage_hours', 
                      'utilization_rate', 'fault_count']
    date_hierarchy = 'date'
    
    fieldsets = (
        ('统计基本信息', {
            'fields': ('equipment', 'date')
        }),
        ('使用统计', {
            'fields': ('total_bookings', 'total_usage_hours', 'utilization_rate')
        }),
        ('故障统计', {
            'fields': ('fault_count',)
        }),
    )
    
    actions = ['export_statistics', 'generate_report']
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser
    
    def total_usage_hours_display(self, obj):
        """使用时长显示"""
        hours = float(obj.total_usage_hours)
        if hours >= 24:
            days = int(hours // 24)
            remaining_hours = hours % 24
            return format_html(
                '<span style="font-weight: bold;">{} 天 {} 小时</span>',
                days, f'{remaining_hours:.1f}'
            )
        else:
            return format_html(
                '<span style="font-weight: bold;">{} 小时</span>',
                f'{hours:.1f}'
            )
    total_usage_hours_display.short_description = '总使用时长'
    
    def utilization_rate_display(self, obj):
        """利用率显示"""
        rate = float(obj.utilization_rate)
        if rate >= 80:
            color = '#28a745'  # 绿色 - 高利用率
            icon = '📈'
        elif rate >= 60:
            color = '#ffc107'  # 黄色 - 中等利用率
            icon = '📊'
        elif rate >= 30:
            color = '#fd7e14'  # 橙色 - 低利用率
            icon = '📉'
        else:
            color = '#dc3545'  # 红色 - 很低利用率
            icon = '⚠️'
        
        return format_html(
            '<span style="color: {}; font-weight: bold;">{} {}%</span>',
            color, icon, f'{rate:.1f}'
        )
    utilization_rate_display.short_description = '利用率'
    
    def fault_count_display(self, obj):
        """故障次数显示"""
        if obj.fault_count == 0:
            return format_html('<span style="color: green;">✓ 无故障</span>')
        elif obj.fault_count <= 2:
            return format_html(
                '<span style="color: orange;">⚠️ {} 次</span>',
                obj.fault_count
            )
        else:
            return format_html(
                '<span style="color: red; font-weight: bold;">🚨 {} 次</span>',
                obj.fault_count
            )
    fault_count_display.short_description = '故障次数'
    
    def export_statistics(self, request, queryset):
        """导出统计数据"""
        count = queryset.count()
        self.message_user(request, f'已准备导出 {count} 条使用统计数据', messages.INFO)
    export_statistics.short_description = '导出统计数据'
    
    def generate_report(self, request, queryset):
        """生成报告"""
        # 计算汇总数据
        total_bookings = queryset.aggregate(Sum('total_bookings'))['total_bookings__sum'] or 0
        total_hours = queryset.aggregate(Sum('total_usage_hours'))['total_usage_hours__sum'] or 0
        avg_utilization = queryset.aggregate(Avg('utilization_rate'))['utilization_rate__avg'] or 0
        total_faults = queryset.aggregate(Sum('fault_count'))['fault_count__sum'] or 0
        
        self.message_user(
            request, 
            f'统计报告：总预约 {total_bookings} 次，总使用 {total_hours:.1f} 小时，'
            f'平均利用率 {avg_utilization:.1f}%，总故障 {total_faults} 次',
            messages.INFO
        )
    generate_report.short_description = '生成统计报告'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('equipment')

@admin.register(UserStatistics)
class UserStatisticsAdmin(admin.ModelAdmin):
    """用户统计管理"""
    list_display = ['user', 'month', 'total_bookings', 'completion_rate_display', 
                   'total_usage_hours_display', 'fault_reports_display']
    list_filter = ['month', 'user__role']
    search_fields = ['user__real_name', 'user__username']
    readonly_fields = ['user', 'month', 'total_bookings', 'completed_bookings', 
                      'cancelled_bookings', 'total_usage_hours', 'fault_reports', 
                      'completion_rate_display']
    date_hierarchy = 'month'
    
    fieldsets = (
        ('统计基本信息', {
            'fields': ('user', 'month')
        }),
        ('预约统计', {
            'fields': ('total_bookings', 'completed_bookings', 'cancelled_bookings', 
                      'completion_rate_display')
        }),
        ('使用统计', {
            'fields': ('total_usage_hours',)
        }),
        ('故障统计', {
            'fields': ('fault_reports',)
        }),
    )
    
    actions = ['export_user_statistics', 'generate_user_report', 'calculate_user_scores']
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser
    
    def completion_rate_display(self, obj):
        """完成率显示"""
        if obj.total_bookings == 0:
            return format_html('<span style="color: #666;">无数据</span>')
        
        rate = (obj.completed_bookings / obj.total_bookings) * 100
        if rate >= 90:
            color = '#28a745'  # 绿色 - 高完成率
            icon = '🌟'
        elif rate >= 80:
            color = '#17a2b8'  # 蓝色 - 良好完成率
            icon = '👍'
        elif rate >= 70:
            color = '#ffc107'  # 黄色 - 一般完成率
            icon = '👌'
        else:
            color = '#dc3545'  # 红色 - 低完成率
            icon = '⚠️'
        
        return format_html(
            '<span style="color: {}; font-weight: bold;">{} {}%</span><br>'
            '<small style="color: #666;">({}/{})</small>',
            color, icon, f'{rate:.1f}', obj.completed_bookings, obj.total_bookings
        )
    completion_rate_display.short_description = '完成率'
    
    def total_usage_hours_display(self, obj):
        """使用时长显示"""
        hours = float(obj.total_usage_hours)
        if hours >= 100:
            return format_html(
                '<span style="color: #007bff; font-weight: bold;">{} 小时</span>',
                f'{hours:.1f}'
            )
        elif hours >= 50:
            return format_html(
                '<span style="color: #28a745; font-weight: bold;">{} 小时</span>',
                f'{hours:.1f}'
            )
        elif hours >= 20:
            return format_html(
                '<span style="color: #ffc107; font-weight: bold;">{} 小时</span>',
                f'{hours:.1f}'
            )
        else:
            return format_html(
                '<span style="color: #6c757d;">{} 小时</span>',
                f'{hours:.1f}'
            )
    total_usage_hours_display.short_description = '总使用时长'
    
    def fault_reports_display(self, obj):
        """故障报告显示"""
        if obj.fault_reports == 0:
            return format_html('<span style="color: green;">✓ 无报告</span>')
        elif obj.fault_reports <= 2:
            return format_html(
                '<span style="color: orange;">⚠️ {} 次</span>',
                obj.fault_reports
            )
        else:
            return format_html(
                '<span style="color: red; font-weight: bold;">🚨 {} 次</span>',
                obj.fault_reports
            )
    fault_reports_display.short_description = '故障报告'
    
    def export_user_statistics(self, request, queryset):
        """导出用户统计"""
        count = queryset.count()
        self.message_user(request, f'已准备导出 {count} 条用户统计数据', messages.INFO)
    export_user_statistics.short_description = '导出用户统计'
    
    def generate_user_report(self, request, queryset):
        """生成用户报告"""
        # 计算汇总数据
        total_users = queryset.count()
        total_bookings = queryset.aggregate(Sum('total_bookings'))['total_bookings__sum'] or 0
        total_completed = queryset.aggregate(Sum('completed_bookings'))['completed_bookings__sum'] or 0
        total_cancelled = queryset.aggregate(Sum('cancelled_bookings'))['cancelled_bookings__sum'] or 0
        total_hours = queryset.aggregate(Sum('total_usage_hours'))['total_usage_hours__sum'] or 0
        total_faults = queryset.aggregate(Sum('fault_reports'))['fault_reports__sum'] or 0
        
        avg_completion_rate = (total_completed / total_bookings * 100) if total_bookings > 0 else 0
        
        self.message_user(
            request,
            f'用户报告：{total_users} 个用户，总预约 {total_bookings} 次，'
            f'完成率 {avg_completion_rate:.1f}%，总使用 {total_hours:.1f} 小时，'
            f'故障报告 {total_faults} 次',
            messages.INFO
        )
    generate_user_report.short_description = '生成用户报告'
    
    def calculate_user_scores(self, request, queryset):
        """计算用户评分"""
        updated_count = 0
        for stat in queryset:
            # 简单的评分算法示例
            completion_rate = (stat.completed_bookings / stat.total_bookings * 100) if stat.total_bookings > 0 else 0
            fault_penalty = stat.fault_reports * 5  # 每次故障报告扣5分
            
            # 基础分数 + 完成率奖励 - 故障惩罚
            score = min(100, max(0, 60 + completion_rate * 0.4 - fault_penalty))
            
            # 这里可以更新用户的信用评分
            # stat.user.credit_score = score
            # stat.user.save()
            
            updated_count += 1
        
        self.message_user(request, f'已计算 {updated_count} 个用户的评分', messages.SUCCESS)
    calculate_user_scores.short_description = '计算用户评分'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user')

# 自定义管理后台标题
admin.site.site_header = '实验室设备管理系统'
admin.site.site_title = '统计分析后台'
admin.site.index_title = '统计分析控制台'