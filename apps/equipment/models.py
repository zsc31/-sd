# 设备管理模型
from django.db import models
from django.contrib.auth import get_user_model
from config import EQUIPMENT_STATUS
import uuid

User = get_user_model()

class EquipmentCategory(models.Model):
    """设备分类"""
    name = models.CharField('分类名称', max_length=50, unique=True)
    description = models.TextField('描述', blank=True)
    is_high_risk = models.BooleanField('高风险设备', default=False)  # 需要安全须知
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    
    class Meta:
        db_table = 'equipment_category'
        verbose_name = '设备分类'
        verbose_name_plural = '设备分类'
    
    def __str__(self):
        return self.name

class Laboratory(models.Model):
    """实验室/房间"""
    LAB_TYPE_CHOICES = [
        ('PHYSICS', '物理实验室'),
        ('CHEMISTRY', '化学实验室'),
        ('BIOLOGY', '生物实验室'),
        ('COMPUTER', '计算机实验室'),
        ('ENGINEERING', '工程实验室'),
        ('OTHER', '其他'),
    ]
    
    name = models.CharField('实验室名称', max_length=100)
    lab_type = models.CharField('实验室类型', max_length=20, choices=LAB_TYPE_CHOICES, default='OTHER')
    location = models.CharField('位置', max_length=200)
    capacity = models.IntegerField('容量', default=1)  # 开放实验室可多人使用
    is_open_lab = models.BooleanField('开放实验室', default=False)
    is_active = models.BooleanField('是否启用', default=True)  # 实验室启用/禁用状态
    manager = models.ManyToManyField(User, blank=True, related_name='managed_labs', verbose_name='管理员')
    description = models.TextField('描述', blank=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    
    class Meta:
        db_table = 'laboratory'
        verbose_name = '实验室'
        verbose_name_plural = '实验室管理'
    
    def __str__(self):
        return self.name

class Equipment(models.Model):
    """设备信息"""
    name = models.CharField('设备名称', max_length=100)
    model = models.CharField('型号', max_length=100, blank=True)
    serial_number = models.CharField('序列号', max_length=100, unique=True)
    category = models.ForeignKey(EquipmentCategory, on_delete=models.CASCADE, related_name='equipments')
    laboratory = models.ForeignKey(Laboratory, on_delete=models.CASCADE, related_name='equipments')
    location = models.CharField('设备位置', max_length=200, blank=True)  # 设备在实验室内的具体位置
    price = models.DecimalField('设备价格', max_digits=10, decimal_places=2, null=True, blank=True)
    status = models.CharField('状态', max_length=20, choices=[(k, v) for k, v in EQUIPMENT_STATUS.items()], default='AVAILABLE')
    qr_code = models.CharField('二维码', max_length=100, unique=True, blank=True)
    purchase_date = models.DateField('购买日期', null=True, blank=True)
    warranty_date = models.DateField('保修期至', null=True, blank=True)
    specifications = models.JSONField('技术规格', default=dict, blank=True)
    manual_file = models.FileField('使用手册', upload_to='manuals/', blank=True)
    image = models.ImageField('设备图片', upload_to='equipment/', blank=True)
    safety_notice = models.TextField('安全须知', blank=True)  # 高风险设备的安全提醒
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'equipment'
        verbose_name = '设备'
        verbose_name_plural = '设备管理'
    
    def save(self, *args, **kwargs):
        if not self.qr_code:
            self.qr_code = str(uuid.uuid4())
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.name} ({self.serial_number})"

class EquipmentMaintenance(models.Model):
    """设备维护记录"""
    equipment = models.ForeignKey(Equipment, on_delete=models.CASCADE, related_name='maintenance_records')
    maintenance_type = models.CharField('维护类型', max_length=20, choices=[
        ('ROUTINE', '例行维护'),
        ('REPAIR', '故障维修'),
        ('UPGRADE', '升级改造')
    ])
    description = models.TextField('维护描述')
    cost = models.DecimalField('费用', max_digits=10, decimal_places=2, default=0)
    maintainer = models.CharField('维护人员', max_length=50)
    start_date = models.DateTimeField('开始时间')
    end_date = models.DateTimeField('结束时间', null=True, blank=True)
    is_completed = models.BooleanField('是否完成', default=False)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    
    class Meta:
        db_table = 'equipment_maintenance'
        verbose_name = '维护记录'
        verbose_name_plural = '维护记录'