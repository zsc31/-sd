#!/usr/bin/env python
"""
为测试创建使用记录
"""
import os
import sys
import django
from django.conf import settings

# 添加项目路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lab_system.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.booking.models import BookingRequest, BookingUsage
from django.utils import timezone
from datetime import timedelta

def create_usage_record():
    """为测试创建使用记录"""
    print("=== 创建使用记录 ===")
    
    # 获取用户模型
    User = get_user_model()
    
    # 查找一个学生用户
    user = User.objects.filter(role='STUDENT').first()
    if not user:
        print("错误: 没有找到学生用户")
        return
    
    # 查找一个已批准的预约
    booking = BookingRequest.objects.filter(
        user=user,
        status='APPROVED'
    ).first()
    
    if not booking:
        print("错误: 没有找到已批准的预约")
        return
    
    print(f"找到预约: ID={booking.id}")
    
    # 检查是否已有使用记录
    usage, created = BookingUsage.objects.get_or_create(
        booking=booking,
        defaults={
            'actual_start_time': timezone.now() - timedelta(hours=1),
            'is_completed': False,
            'usage_status': 'NORMAL'
        }
    )
    
    if created:
        print(f"✅ 创建了新的使用记录: ID={usage.id}")
    else:
        print(f"使用记录已存在: ID={usage.id}")
        # 确保记录处于可以提前归还的状态
        if not usage.actual_start_time:
            usage.actual_start_time = timezone.now() - timedelta(hours=1)
        if usage.actual_end_time:
            usage.actual_end_time = None
        usage.is_completed = False
        usage.save()
        print("更新了使用记录状态")
    
    print(f"使用记录详情:")
    print(f"  开始时间: {usage.actual_start_time}")
    print(f"  结束时间: {usage.actual_end_time}")
    print(f"  是否完成: {usage.is_completed}")
    print(f"  状态: {usage.usage_status}")

if __name__ == '__main__':
    create_usage_record()