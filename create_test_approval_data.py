#!/usr/bin/env python3
"""
创建审批管理页面测试数据
"""
import os
import sys
import django
from datetime import datetime, timedelta
from django.utils import timezone

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lab_system.settings')
django.setup()

from apps.authentication.models import User
from apps.booking.models import BookingRequest
from apps.equipment.models import Equipment, Laboratory, EquipmentCategory

def create_test_data():
    """创建测试数据"""
    print("开始创建审批管理测试数据...")
    
    # 创建用户
    try:
        # 学生用户
        student = User.objects.get_or_create(
            username='test_student',
            defaults={
                'real_name': '张三',
                'email': 'student@test.com',
                'role': 'STUDENT',
                'student_id': '2021001',
                'is_active': True
            }
        )[0]
        
        # 教师用户
        teacher = User.objects.get_or_create(
            username='test_teacher',
            defaults={
                'real_name': '李教授',
                'email': 'teacher@test.com',
                'role': 'TEACHER',
                'student_id': 'T001',
                'is_active': True
            }
        )[0]
        
        # 实验室管理员
        lab_admin = User.objects.get_or_create(
            username='test_lab_admin',
            defaults={
                'real_name': '王管理员',
                'email': 'admin@test.com',
                'role': 'LAB_ADMIN',
                'student_id': 'A001',
                'is_active': True
            }
        )[0]
        
        print(f"✅ 用户创建完成: 学生({student.real_name}), 教师({teacher.real_name}), 管理员({lab_admin.real_name})")
        
    except Exception as e:
        print(f"❌ 用户创建失败: {e}")
        return
    
    # 创建设备类别
    try:
        category = EquipmentCategory.objects.get_or_create(
            name='测试设备类别',
            defaults={
                'description': '用于测试的设备类别',
                'is_high_risk': False
            }
        )[0]
        
        print(f"✅ 设备类别创建完成: {category.name}")
        
    except Exception as e:
        print(f"❌ 设备类别创建失败: {e}")
        return
    
    # 创建实验室
    try:
        laboratory = Laboratory.objects.get_or_create(
            name='测试实验室',
            defaults={
                'description': '用于测试的实验室',
                'location': '测试楼101',
                'capacity': 20,
                'is_open_lab': True,
                'manager': lab_admin
            }
        )[0]
        
        print(f"✅ 实验室创建完成: {laboratory.name}")
        
    except Exception as e:
        print(f"❌ 实验室创建失败: {e}")
        return
    
    # 创建设备
    try:
        equipment = Equipment.objects.get_or_create(
            name='测试设备A',
            defaults={
                'model': 'TEST-001',
                'serial_number': 'SN001',
                'category': category,
                'laboratory': laboratory,
                'status': 'AVAILABLE'
            }
        )[0]
        
        equipment2 = Equipment.objects.get_or_create(
            name='测试设备B',
            defaults={
                'model': 'TEST-002',
                'serial_number': 'SN002',
                'category': category,
                'laboratory': laboratory,
                'status': 'AVAILABLE'
            }
        )[0]
        
        print(f"✅ 设备创建完成: {equipment.name}, {equipment2.name}")
        
    except Exception as e:
        print(f"❌ 设备创建失败: {e}")
        return
    
    # 创建预约申请
    try:
        now = timezone.now()
        
        # 创建多个待审批的预约
        bookings_data = [
            {
                'user': student,
                'equipment': equipment,
                'supervisor': teacher,
                'project_name': '机器学习算法研究',
                'project_description': '使用深度学习技术进行图像识别研究',
                'supervisor_name': teacher.real_name,
                'start_time': now + timedelta(days=1),
                'end_time': now + timedelta(days=1, hours=2),
            },
            {
                'user': student,
                'equipment': equipment2,
                'supervisor': teacher,
                'project_name': '数据分析项目',
                'project_description': '对实验数据进行统计分析和可视化',
                'supervisor_name': teacher.real_name,
                'start_time': now + timedelta(days=2),
                'end_time': now + timedelta(days=2, hours=3),
            },
            {
                'user': student,
                'laboratory': laboratory,
                'supervisor': teacher,
                'project_name': '软件测试实验',
                'project_description': '进行软件功能测试和性能测试',
                'supervisor_name': teacher.real_name,
                'start_time': now + timedelta(days=3),
                'end_time': now + timedelta(days=3, hours=4),
            }
        ]
        
        created_bookings = []
        for booking_data in bookings_data:
            booking = BookingRequest.objects.create(**booking_data)
            created_bookings.append(booking)
            print(f"✅ 预约创建完成: {booking.booking_id} - {booking.project_name}")
        
        print(f"✅ 总共创建了 {len(created_bookings)} 个待审批预约")
        
    except Exception as e:
        print(f"❌ 预约创建失败: {e}")
        return
    
    print("\n🎉 测试数据创建完成！")
    print("📊 数据统计:")
    print(f"   - 用户: {User.objects.count()} 个")
    print(f"   - 实验室: {Laboratory.objects.count()} 个")
    print(f"   - 设备: {Equipment.objects.count()} 个")
    print(f"   - 待审批预约: {BookingRequest.objects.filter(status='PENDING').count()} 个")
    print(f"   - 总预约: {BookingRequest.objects.count()} 个")
    print("\n💡 现在可以测试审批管理页面了！")

if __name__ == '__main__':
    create_test_data()