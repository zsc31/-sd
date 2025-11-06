# 维护报修模型
from django.db import models
from django.contrib.auth import get_user_model
from apps.equipment.models import Equipment

User = get_user_model()

class RepairRequest(models.Model):
    """报修申请"""
    equipment = models.ForeignKey(Equipment, on_delete=models.CASCADE, related_name='repair_requests')
    reporter = models.ForeignKey(User, on_delete=models.CASCADE, related_name='repair_reports')
    fault_description = models.TextField('故障描述')
    fault_images = models.JSONField('故障图片', default=list, blank=True)  # 存储图片路径列表
    priority = models.CharField('优先级', max_length=20, choices=[
        ('LOW', '低'),
        ('MEDIUM', '中'),
        ('HIGH', '高'),
        ('URGENT', '紧急')
    ], default='MEDIUM')
    status = models.CharField('状态', max_length=20, choices=[
        ('PENDING', '待处理'),
        ('IN_PROGRESS', '处理中'),
        ('COMPLETED', '已完成'),
        ('CANCELLED', '已取消')
    ], default='PENDING')
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_repairs')
    repair_notes = models.TextField('维修记录', blank=True)
    repair_cost = models.DecimalField('维修费用', max_digits=10, decimal_places=2, default=0)
    completed_at = models.DateTimeField('完成时间', null=True, blank=True)
    created_at = models.DateTimeField('报修时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'repair_request'
        verbose_name = '报修申请'
        verbose_name_plural = '报修申请'
    
    def __str__(self):
        return f"{self.equipment.name} - {self.fault_description[:50]}"

class MaintenanceHistory(models.Model):
    """维修历史记录"""
    repair_request = models.ForeignKey(RepairRequest, on_delete=models.CASCADE, related_name='history')
    action_type = models.CharField('操作类型', max_length=20, choices=[
        ('CREATED', '创建报修'),
        ('ASSIGNED', '分配维修员'),
        ('IN_PROGRESS', '开始维修'),
        ('COMPLETED', '完成维修'),
        ('CANCELLED', '取消报修'),
        ('FEEDBACK', '反馈创建')
    ])
    operator = models.ForeignKey(User, on_delete=models.CASCADE, related_name='maintenance_operations')
    description = models.TextField('操作描述', blank=True)
    notes = models.TextField('备注', blank=True)
    created_at = models.DateTimeField('操作时间', auto_now_add=True)
    
    class Meta:
        db_table = 'maintenance_history'
        verbose_name = '维修历史'
        verbose_name_plural = '维修历史'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.repair_request.equipment.name} - {self.get_action_type_display()}"

class MaintenanceNotification(models.Model):
    """维修通知"""
    repair_request = models.ForeignKey(RepairRequest, on_delete=models.CASCADE, related_name='notifications')
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='maintenance_notifications')
    notification_type = models.CharField('通知类型', max_length=20, choices=[
        ('NEW_REPAIR', '新维修请求'),
        ('REPAIR_ASSIGNED', '维修已分配'),
        ('REPAIR_COMPLETED', '维修已完成'),
        ('REPAIR_CANCELLED', '维修已取消')
    ])
    title = models.CharField('通知标题', max_length=200)
    content = models.TextField('通知内容')
    is_read = models.BooleanField('已读', default=False)
    created_at = models.DateTimeField('通知时间', auto_now_add=True)
    read_at = models.DateTimeField('阅读时间', null=True, blank=True)
    
    class Meta:
        db_table = 'maintenance_notification'
        verbose_name = '维修通知'
        verbose_name_plural = '维修通知'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.recipient.real_name} - {self.title}"