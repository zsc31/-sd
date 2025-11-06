# 统计报表模型
from django.db import models
from django.contrib.auth import get_user_model
from apps.equipment.models import Equipment

User = get_user_model()

class UsageStatistics(models.Model):
    """使用统计"""
    equipment = models.ForeignKey(Equipment, on_delete=models.CASCADE, related_name='usage_stats')
    date = models.DateField('统计日期')
    total_bookings = models.IntegerField('总预约次数', default=0)
    total_usage_hours = models.DecimalField('总使用时长', max_digits=8, decimal_places=2, default=0)
    utilization_rate = models.DecimalField('利用率', max_digits=5, decimal_places=2, default=0)  # 百分比
    fault_count = models.IntegerField('故障次数', default=0)
    
    class Meta:
        db_table = 'usage_statistics'
        verbose_name = '使用统计'
        verbose_name_plural = '使用统计'
        unique_together = ['equipment', 'date']

class UserStatistics(models.Model):
    """用户统计"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='usage_stats')
    month = models.DateField('统计月份')
    total_bookings = models.IntegerField('总预约次数', default=0)
    completed_bookings = models.IntegerField('完成预约次数', default=0)
    cancelled_bookings = models.IntegerField('取消预约次数', default=0)
    total_usage_hours = models.DecimalField('总使用时长', max_digits=8, decimal_places=2, default=0)
    fault_reports = models.IntegerField('故障报告次数', default=0)
    
    class Meta:
        db_table = 'user_statistics'
        verbose_name = '用户统计'
        verbose_name_plural = '用户统计'
        unique_together = ['user', 'month']