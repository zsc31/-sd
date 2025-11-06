# 预约管理模型
from django.db import models
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from apps.equipment.models import Equipment, Laboratory
from config import BOOKING_STATUS
import uuid

User = get_user_model()

class BookingRequest(models.Model):
    """预约申请"""
    booking_id = models.CharField('预约编号', max_length=32, unique=True, blank=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    equipment = models.ForeignKey(Equipment, on_delete=models.CASCADE, related_name='bookings', null=True, blank=True)
    laboratory = models.ForeignKey(Laboratory, on_delete=models.CASCADE, related_name='bookings', null=True, blank=True)
    start_time = models.DateTimeField('开始时间')
    end_time = models.DateTimeField('结束时间')
    project_name = models.CharField('项目名称', max_length=200)
    project_description = models.TextField('项目描述', blank=True)
    participant_count = models.IntegerField('参与人数', default=1)  # 实验室预约参与人数
    supervisor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='supervised_bookings', limit_choices_to={'role': 'TEACHER'}, null=True, blank=True)  # 保持向后兼容
    supervisor_name = models.CharField('指导教师姓名', max_length=50, blank=True)  # 新增文本字段
    status = models.CharField('状态', max_length=20, choices=[(k, v) for k, v in BOOKING_STATUS.items()], default='PENDING')
    safety_agreement_signed = models.BooleanField('安全协议已签署', default=False)
    safety_signature = models.TextField('电子签名', blank=True)  # 存储签名数据
    requires_risk_agreement = models.BooleanField('需要风险同意书', default=False)  # 是否需要风险同意书
    risk_agreement_signed = models.BooleanField('风险同意书已签署', default=False)  # 风险同意书签署状态
    created_at = models.DateTimeField('申请时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'booking_request'
        verbose_name = '预约申请'
        verbose_name_plural = '预约申请'
    
    def save(self, *args, **kwargs):
        if not self.booking_id:
            self.booking_id = str(uuid.uuid4()).replace('-', '')[:16]
        super().save(*args, **kwargs)
    
    def clean(self):
        if not self.equipment and not self.laboratory:
            raise ValidationError('必须选择设备或实验室')
        if self.start_time >= self.end_time:
            raise ValidationError('结束时间必须晚于开始时间')
    
    def __str__(self):
        target = self.equipment.name if self.equipment else self.laboratory.name
        return f"{self.user.real_name} - {target} ({self.booking_id})"

class BookingApproval(models.Model):
    """审批记录"""
    booking = models.ForeignKey(BookingRequest, on_delete=models.CASCADE, related_name='approvals')
    approver = models.ForeignKey(User, on_delete=models.CASCADE)
    approval_level = models.IntegerField('审批级别')  # 1:指导教师, 2:实验室管理员
    action = models.CharField('操作', max_length=20, choices=[
        ('APPROVE', '批准'),
        ('REJECT', '拒绝'),
        ('RETURN', '退回')
    ])
    comment = models.TextField('审批意见', blank=True)
    created_at = models.DateTimeField('审批时间', auto_now_add=True)
    
    class Meta:
        db_table = 'booking_approval'
        verbose_name = '审批记录'
        verbose_name_plural = '审批记录'
        unique_together = ['booking', 'approval_level']

class BookingUsage(models.Model):
    """设备使用记录"""
    booking = models.OneToOneField(BookingRequest, on_delete=models.CASCADE, related_name='usage')
    actual_start_time = models.DateTimeField('实际开始时间', null=True, blank=True)
    actual_end_time = models.DateTimeField('实际结束时间', null=True, blank=True)
    usage_status = models.CharField('使用状态', max_length=20, choices=[
        ('NORMAL', '正常'),
        ('FAULT', '故障'),
        ('OVERTIME', '超时')
    ], default='NORMAL')
    usage_notes = models.TextField('使用记录', blank=True)
    fault_description = models.TextField('故障描述', blank=True)
    is_completed = models.BooleanField('是否完成', default=False)
    is_early_return = models.BooleanField('是否提前归还', default=False)  # 新增：提前归还标记
    early_return_time = models.DateTimeField('提前归还时间', null=True, blank=True)  # 新增：提前归还时间
    
    class Meta:
        db_table = 'booking_usage'
        verbose_name = '使用记录'
        verbose_name_plural = '使用记录'

class AutoApprovalRule(models.Model):
    """自动审批规则"""
    name = models.CharField('规则名称', max_length=100)
    equipment_category = models.ForeignKey('equipment.EquipmentCategory', on_delete=models.CASCADE, null=True, blank=True)
    time_range_start = models.TimeField('时间段开始', null=True, blank=True)
    time_range_end = models.TimeField('时间段结束', null=True, blank=True)
    max_duration_hours = models.IntegerField('最大时长(小时)', default=4)
    user_score_threshold = models.IntegerField('用户评分阈值', default=80)
    is_active = models.BooleanField('是否启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'auto_approval_rule'
        verbose_name = '自动审批规则'
        verbose_name_plural = '自动审批规则'

    def __str__(self):
        return self.name

class RiskAgreement(models.Model):
    """风险同意书模板"""
    title = models.CharField('标题', max_length=200, default='高风险设备使用风险同意书')
    content = models.TextField('同意书内容')
    version = models.CharField('版本号', max_length=20, default='1.0')
    is_active = models.BooleanField('是否启用', default=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_agreements')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'risk_agreement'
        verbose_name = '风险同意书'
        verbose_name_plural = '风险同意书管理'
    
    def __str__(self):
        return f"{self.title} v{self.version}"

class MobileSignatureSession(models.Model):
    """移动端签名会话"""
    STATUS_CHOICES = [
        ('PENDING', '待签名'),
        ('SIGNED', '已签名'),
        ('EXPIRED', '已过期'),
        ('CANCELLED', '已取消')
    ]

    booking = models.ForeignKey(BookingRequest, on_delete=models.CASCADE, related_name='mobile_signature_sessions')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    token = models.CharField('二维码Token', max_length=64, unique=True)
    signature_type = models.CharField('签名类型', max_length=20, choices=[
        ('RISK_AGREEMENT', '风险同意书'),
        ('RETURN_CONFIRM', '归还确认')
    ])
    expires_at = models.DateTimeField('过期时间')
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='PENDING')
    ip_address = models.GenericIPAddressField('IP地址', null=True, blank=True)
    user_agent = models.TextField('用户代理', blank=True)
    signed_at = models.DateTimeField('签名时间', null=True, blank=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'mobile_signature_session'
        verbose_name = '移动端签名会话'
        verbose_name_plural = '移动端签名会话'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.real_name} - {self.get_signature_type_display()} - {self.get_status_display()}"

    @property
    def is_expired(self):
        """检查是否过期"""
        from django.utils import timezone
        return timezone.now() > self.expires_at

class RiskAgreementSignature(models.Model):
    """风险同意书签名记录"""
    booking = models.OneToOneField(BookingRequest, on_delete=models.CASCADE, related_name='risk_signature')
    agreement = models.ForeignKey(RiskAgreement, on_delete=models.CASCADE, related_name='signatures')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='risk_signatures')
    signature_image = models.ImageField('签名照片', upload_to='signatures/')
    signature_vector_data = models.JSONField('签名矢量数据', default=dict, blank=True)  # 新增：笔迹路径数据
    qr_code_token = models.CharField('二维码Token', max_length=64, null=True, blank=True)  # 新增：关联的二维码token
    signed_via_mobile = models.BooleanField('通过移动端签名', default=False)  # 新增：是否通过手机签名
    ip_address = models.GenericIPAddressField('签名IP地址', null=True, blank=True)
    user_agent = models.TextField('用户代理', blank=True)
    is_confirmed = models.BooleanField('已确认', default=True)
    signed_at = models.DateTimeField('签名时间', auto_now_add=True)

    class Meta:
        db_table = 'risk_agreement_signature'
        verbose_name = '签名记录'
        verbose_name_plural = '签名记录管理'

    def __str__(self):
        return f"{self.user.real_name} - {self.agreement.title}"

class AuditLog(models.Model):
    """审计日志"""
    ACTION_CHOICES = [
        ('CREATE', '创建'),
        ('UPDATE', '更新'),
        ('DELETE', '删除'),
        ('SIGN', '签名'),
        ('APPROVE', '审批'),
        ('REJECT', '拒绝'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='audit_logs')
    action = models.CharField('操作类型', max_length=20, choices=ACTION_CHOICES)
    model_name = models.CharField('模型名称', max_length=50)
    object_id = models.CharField('对象ID', max_length=50)
    object_repr = models.CharField('对象描述', max_length=200)
    changes = models.JSONField('变更内容', default=dict, blank=True)
    ip_address = models.GenericIPAddressField('IP地址')
    user_agent = models.TextField('用户代理', blank=True)
    created_at = models.DateTimeField('操作时间', auto_now_add=True)
    
    class Meta:
        db_table = 'audit_log'
        verbose_name = '审计日志'
        verbose_name_plural = '审计日志'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.real_name} {self.get_action_display()} {self.model_name}"

class EquipmentFeedback(models.Model):
    """设备归还反馈"""
    booking = models.OneToOneField(BookingRequest, on_delete=models.CASCADE, related_name='feedback')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='equipment_feedbacks')
    equipment_condition = models.CharField('设备状态', max_length=20, choices=[
        ('EXCELLENT', '优秀'),
        ('GOOD', '良好'),
        ('FAIR', '一般'),
        ('POOR', '较差')
    ], default='GOOD')
    usage_experience = models.CharField('使用体验', max_length=20, choices=[
        ('VERY_SATISFIED', '非常满意'),
        ('SATISFIED', '满意'),
        ('NEUTRAL', '一般'),
        ('DISSATISFIED', '不满意')
    ], default='SATISFIED')
    feedback_content = models.TextField('反馈内容', blank=True)
    needs_maintenance = models.BooleanField('需要维修', default=False)
    maintenance_description = models.TextField('维修问题描述', blank=True)
    maintenance_priority = models.CharField('维修优先级', max_length=20, choices=[
        ('LOW', '低'),
        ('MEDIUM', '中'),
        ('HIGH', '高'),
        ('URGENT', '紧急')
    ], default='MEDIUM', blank=True)
    images = models.JSONField('相关图片', default=list, blank=True)  # 存储图片路径列表
    is_anonymous = models.BooleanField('匿名反馈', default=False)
    created_at = models.DateTimeField('反馈时间', auto_now_add=True)
    
    class Meta:
        db_table = 'equipment_feedback'
        verbose_name = '设备反馈'
        verbose_name_plural = '设备反馈'
    
    def __str__(self):
        equipment_name = self.booking.equipment.name if self.booking.equipment else self.booking.laboratory.name
        return f"{self.user.real_name} - {equipment_name} 反馈"

class LaboratoryFeedback(models.Model):
    """实验室使用反馈"""
    booking = models.OneToOneField(BookingRequest, on_delete=models.CASCADE, related_name='lab_feedback')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='laboratory_feedbacks')
    environment_rating = models.CharField('环境评价', max_length=20, choices=[
        ('EXCELLENT', '优秀'),
        ('GOOD', '良好'),
        ('FAIR', '一般'),
        ('POOR', '较差')
    ], default='GOOD')
    equipment_availability = models.CharField('设备可用性', max_length=20, choices=[
        ('FULLY_AVAILABLE', '完全可用'),
        ('MOSTLY_AVAILABLE', '大部分可用'),
        ('PARTIALLY_AVAILABLE', '部分可用'),
        ('UNAVAILABLE', '不可用')
    ], default='FULLY_AVAILABLE')
    cleanliness_rating = models.CharField('清洁度评价', max_length=20, choices=[
        ('EXCELLENT', '优秀'),
        ('GOOD', '良好'),
        ('FAIR', '一般'),
        ('POOR', '较差')
    ], default='GOOD')
    safety_rating = models.CharField('安全性评价', max_length=20, choices=[
        ('EXCELLENT', '优秀'),
        ('GOOD', '良好'),
        ('FAIR', '一般'),
        ('POOR', '较差')
    ], default='GOOD')
    overall_satisfaction = models.CharField('总体满意度', max_length=20, choices=[
        ('VERY_SATISFIED', '非常满意'),
        ('SATISFIED', '满意'),
        ('NEUTRAL', '一般'),
        ('DISSATISFIED', '不满意')
    ], default='SATISFIED')
    feedback_content = models.TextField('反馈内容', blank=True)
    suggestions = models.TextField('改进建议', blank=True)
    needs_maintenance = models.BooleanField('需要维护', default=False)
    maintenance_description = models.TextField('维护问题描述', blank=True)
    maintenance_priority = models.CharField('维护优先级', max_length=20, choices=[
        ('LOW', '低'),
        ('MEDIUM', '中'),
        ('HIGH', '高'),
        ('URGENT', '紧急')
    ], default='MEDIUM', blank=True)
    images = models.JSONField('相关图片', default=list, blank=True)  # 存储图片路径列表
    is_anonymous = models.BooleanField('匿名反馈', default=False)
    created_at = models.DateTimeField('反馈时间', auto_now_add=True)
    
    class Meta:
        db_table = 'laboratory_feedback'
        verbose_name = '实验室反馈'
        verbose_name_plural = '实验室反馈'
    
    def __str__(self):
        lab_name = self.booking.laboratory.name if self.booking.laboratory else '未知实验室'
        return f"{self.user.real_name} - {lab_name} 反馈"