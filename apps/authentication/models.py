# 用户认证模型
import os
import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
from config import ROLES

def avatar_upload_path(instance, filename):
    """生成安全的头像文件路径"""
    # 获取文件扩展名
    ext = filename.split('.')[-1] if '.' in filename else 'jpg'
    # 生成新的文件名（使用UUID确保唯一性，避免中文字符）
    filename = f"{uuid.uuid4().hex}.{ext}"
    # 返回路径：avatars/年份/月份/文件名
    now = timezone.now()
    return os.path.join('avatars', str(now.year), str(now.month).zfill(2), filename)

class User(AbstractUser):
    """扩展用户模型"""
    student_id = models.CharField('学号/工号', max_length=20, unique=True, null=True, blank=True)
    real_name = models.CharField('真实姓名', max_length=50)
    phone = models.CharField('联系电话', max_length=20, blank=True)
    department = models.CharField('院系', max_length=100, blank=True)
    role = models.JSONField('角色', default=list)
    is_active = models.BooleanField('是否激活', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'auth_user_extended'
        verbose_name = '用户'
        verbose_name_plural = '用户管理'

    def __str__(self):
        return f"{self.real_name}({self.username})"

class PendingUser(models.Model):
    """待审核用户模型"""
    APPROVAL_STATUS = [('PENDING', '待审核'), ('APPROVED', '已通过'), ('REJECTED', '已拒绝')]

    username = models.CharField('用户名', max_length=150, unique=True)
    password = models.CharField('密码', max_length=128)  # 存储加密后的密码
    real_name = models.CharField('真实姓名', max_length=50)
    phone = models.CharField('联系电话', max_length=20)
    department = models.CharField('院系', max_length=100, blank=True)
    role = models.JSONField('申请角色', default=list)
    managed_labs = models.JSONField('管理实验室', default=list)
    student_id = models.CharField('学号/工号', max_length=20, blank=True)
    email = models.EmailField('邮箱', blank=True)
    status = models.CharField('审核状态', max_length=20, choices=APPROVAL_STATUS, default='PENDING')
    rejection_reason = models.TextField('拒绝原因', blank=True)
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_users')
    created_at = models.DateTimeField('申请时间', auto_now_add=True)
    processed_at = models.DateTimeField('处理时间', null=True, blank=True)

    class Meta:
        db_table = 'pending_users'
        verbose_name = '待审核用户'
        verbose_name_plural = '待审核用户'

    def __str__(self):
        return f"{self.real_name}({self.username}) - {self.get_status_display()}"

class UserProfile(models.Model):
    """用户档案"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    avatar = models.ImageField('头像', upload_to=avatar_upload_path, blank=True)
    bio = models.TextField('个人简介', blank=True)
    score = models.IntegerField('信用评分', default=100)  # 用于预约权限控制
    last_login_ip = models.GenericIPAddressField('最后登录IP', null=True, blank=True)

    class Meta:
        db_table = 'user_profile'
        verbose_name = '用户档案'
        verbose_name_plural = '用户档案'