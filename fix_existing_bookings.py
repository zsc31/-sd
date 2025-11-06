#!/usr/bin/env python
"""
修复现有预约记录的supervisor外键
为只有supervisor_name但没有supervisor外键的预约自动设置外键关联
"""
import os
import sys
import django

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lab_system.settings')
django.setup()

from apps.booking.models import BookingRequest
from apps.authentication.models import User

def fix_existing_bookings():
    print("=== 修复现有预约记录的supervisor外键 ===")
    
    # 查找需要修复的预约记录
    bookings_to_fix = BookingRequest.objects.filter(
        supervisor__isnull=True,  # 没有外键关联
        supervisor_name__isnull=False  # 但有姓名
    ).exclude(supervisor_name='')
    
    print(f"找到需要修复的预约记录: {bookings_to_fix.count()} 条")
    
    fixed_count = 0
    failed_count = 0
    
    for booking in bookings_to_fix:
        print(f"\n处理预约: {booking.booking_id}")
        print(f"  学生: {booking.user.real_name}")
        print(f"  指导教师姓名: {booking.supervisor_name}")
        
        # 尝试匹配教师
        teachers = User.objects.filter(
            role='TEACHER',
            real_name__icontains=booking.supervisor_name.strip()
        )
        
        if teachers.count() == 1:
            teacher = teachers.first()
            booking.supervisor = teacher
            booking.save()
            print(f"  ✅ 成功设置外键: {teacher.real_name}")
            fixed_count += 1
        elif teachers.count() > 1:
            print(f"  ⚠️  找到多个匹配的教师:")
            for teacher in teachers:
                print(f"    - {teacher.real_name} ({teacher.username})")
            print(f"  跳过，需要手动处理")
            failed_count += 1
        else:
            print(f"  ❌ 未找到匹配的教师")
            failed_count += 1
    
    print(f"\n=== 修复完成 ===")
    print(f"成功修复: {fixed_count} 条")
    print(f"需要手动处理: {failed_count} 条")
    
    # 显示修复后的统计
    print(f"\n=== 修复后统计 ===")
    total_bookings = BookingRequest.objects.count()
    with_supervisor = BookingRequest.objects.filter(supervisor__isnull=False).count()
    without_supervisor = BookingRequest.objects.filter(supervisor__isnull=True).count()
    
    print(f"总预约数: {total_bookings}")
    print(f"有外键关联: {with_supervisor}")
    print(f"无外键关联: {without_supervisor}")

if __name__ == '__main__':
    fix_existing_bookings()