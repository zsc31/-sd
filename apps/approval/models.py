# 审批流程模型
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class ApprovalWorkflow(models.Model):
    """审批工作流"""
    name = models.CharField('工作流名称', max_length=100)
    description = models.TextField('描述', blank=True)
    is_active = models.BooleanField('是否启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    
    class Meta:
        db_table = 'approval_workflow'
        verbose_name = '审批工作流'
        verbose_name_plural = '审批工作流'
    
    def __str__(self):
        return self.name

class ApprovalStep(models.Model):
    """审批步骤"""
    workflow = models.ForeignKey(ApprovalWorkflow, on_delete=models.CASCADE, related_name='steps')
    step_order = models.IntegerField('步骤顺序')
    step_name = models.CharField('步骤名称', max_length=100)
    approver_role = models.CharField('审批角色', max_length=20)
    is_required = models.BooleanField('是否必需', default=True)
    timeout_hours = models.IntegerField('超时时间(小时)', default=24)
    
    class Meta:
        db_table = 'approval_step'
        verbose_name = '审批步骤'
        verbose_name_plural = '审批步骤'
        unique_together = ['workflow', 'step_order']
        ordering = ['step_order']