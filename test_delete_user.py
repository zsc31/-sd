#!/usr/bin/env python
"""
测试删除用户API的脚本
"""
import os
import sys
import django

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lab_system.settings')
sys.path.insert(0, '/e/AAAAAAA/programm/Control_System')

django.setup()

from django.contrib.auth import get_user_model
from apps.booking.models import BookingRequest
from config import BOOKING_STATUS

User = get_user_model()

print("=" * 60)
print("测试删除用户API相关功能")
print("=" * 60)

# 测试1: 检查用户模型
print("\n1. 检查用户模型...")
try:
    user_count = User.objects.count()
    print(f"   [OK] 当前系统共有 {user_count} 个用户")

    # 查看用户列表
    users = User.objects.all()[:5]  # 只显示前5个
    print("   用户列表:")
    for user in users:
        print(f"     - ID: {user.id}, 用户名: {user.username}, 姓名: {user.real_name}, 角色: {user.role}")
except Exception as e:
    print(f"   [ERROR] 检查用户模型失败: {e}")

# 测试2: 检查BookingRequest模型
print("\n2. 检查预约模型...")
try:
    booking_count = BookingRequest.objects.count()
    print(f"   [OK] 当前系统共有 {booking_count} 个预约")

    # 查看预约状态分布
    from django.db.models import Count
    status_stats = BookingRequest.objects.values('status').annotate(count=Count('status'))
    print("   预约状态分布:")
    for stat in status_stats:
        status_name = BOOKING_STATUS.get(stat['status'], stat['status'])
        print(f"     - {status_name}: {stat['count']} 个")
except Exception as e:
    print(f"   [ERROR] 检查预约模型失败: {e}")

# 测试3: 模拟删除用户检查逻辑
print("\n3. 模拟删除用户检查逻辑...")
try:
    # 获取一个测试用户
    test_user = User.objects.first()
    if test_user:
        print(f"   测试用户: {test_user.real_name} (ID: {test_user.id})")

        # 检查活跃预约
        active_bookings = BookingRequest.objects.filter(
            user=test_user,
            status__in=['PENDING', 'APPROVED']
        ).count()

        print(f"   [OK] 活跃预约数量: {active_bookings}")

        if active_bookings > 0:
            print(f"   [WARN] 该用户有未完成的预约，无法删除")
        else:
            print(f"   [OK] 该用户可以删除")
    else:
        print("   [ERROR] 没有找到测试用户")
except Exception as e:
    import traceback
    print(f"   [ERROR] 模拟删除检查失败: {e}")
    print(traceback.format_exc())

# 测试4: 检查删除用户的权限逻辑
print("\n4. 检查删除权限...")
try:
    # 查看系统管理员用户
    sys_admins = User.objects.filter(role='SYS_ADMIN')
    if sys_admins.exists():
        print(f"   [OK] 找到 {sys_admins.count()} 个系统管理员:")
        for admin in sys_admins:
            print(f"     - ID: {admin.id}, 用户名: {admin.username}")
    else:
        print("   [WARN] 没有找到系统管理员用户")
except Exception as e:
    print(f"   [ERROR] 检查权限失败: {e}")

print("\n" + "=" * 60)
print("测试完成")
print("=" * 60)
