#!/usr/bin/env python3
"""
创建测试报修数据
"""
import os
import sys
import django
from datetime import datetime, timedelta
import random

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lab_system.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.equipment.models import Equipment
from apps.maintenance.models import RepairRequest

User = get_user_model()

def create_test_repair_data():
    """创建测试报修数据"""
    print("🔧 创建测试报修数据...")
    
    # 获取测试用户
    try:
        student = User.objects.get(username='test_student')
        teacher = User.objects.get(username='test_teacher')
        lab_admin = User.objects.get(username='test_lab_admin')
    except User.DoesNotExist:
        print("❌ 请先运行 create_login_users.py 创建测试用户")
        return
    
    # 获取设备
    equipments = list(Equipment.objects.all()[:5])  # 取前5个设备
    if not equipments:
        print("❌ 没有找到设备，请先创建设备数据")
        return
    
    # 清除现有报修数据
    RepairRequest.objects.all().delete()
    print("🗑️ 清除现有报修数据")
    
    # 故障描述模板
    fault_descriptions = [
        "设备无法正常启动，显示屏黑屏",
        "设备运行时发出异常噪音，疑似轴承问题",
        "温度控制系统失效，无法达到设定温度",
        "设备精度下降，加工误差超出允许范围",
        "电源指示灯闪烁，设备间歇性断电",
        "软件界面卡死，无法进行参数设置",
        "传感器读数异常，数据不准确",
        "设备外壳有裂纹，存在安全隐患",
        "冷却系统故障，设备过热保护启动",
        "机械臂动作不流畅，定位不准确"
    ]
    
    # 创建报修数据
    repair_requests = []
    
    for i in range(15):  # 创建15条报修记录
        equipment = random.choice(equipments)
        reporter = random.choice([student, teacher])
        
        # 随机生成报修时间（最近30天内）
        days_ago = random.randint(0, 30)
        created_at = datetime.now() - timedelta(days=days_ago)
        
        # 根据时间确定状态
        if days_ago <= 2:
            status = 'PENDING'
            assigned_to = None
            repair_notes = ''
            repair_cost = 0
            completed_at = None
        elif days_ago <= 10:
            status = random.choice(['PENDING', 'IN_PROGRESS'])
            assigned_to = lab_admin if status == 'IN_PROGRESS' else None
            repair_notes = '正在检查设备故障原因' if status == 'IN_PROGRESS' else ''
            repair_cost = 0
            completed_at = None
        else:
            status = random.choice(['COMPLETED', 'IN_PROGRESS'])
            assigned_to = lab_admin
            if status == 'COMPLETED':
                repair_notes = '已更换故障部件，设备恢复正常运行'
                repair_cost = random.randint(50, 500)
                completed_at = created_at + timedelta(days=random.randint(1, 5))
            else:
                repair_notes = '正在等待配件到货'
                repair_cost = 0
                completed_at = None
        
        repair_request = RepairRequest.objects.create(
            equipment=equipment,
            reporter=reporter,
            fault_description=random.choice(fault_descriptions),
            priority=random.choice(['LOW', 'MEDIUM', 'HIGH', 'URGENT']),
            status=status,
            assigned_to=assigned_to,
            repair_notes=repair_notes,
            repair_cost=repair_cost,
            completed_at=completed_at,
            created_at=created_at,
            updated_at=created_at
        )
        repair_requests.append(repair_request)
        
        # 如果是维修中或已完成，更新设备状态
        if status in ['IN_PROGRESS', 'COMPLETED']:
            if status == 'IN_PROGRESS':
                equipment.status = 'MAINTENANCE'
            else:
                equipment.status = 'AVAILABLE'
            equipment.save()
    
    print(f"✅ 成功创建 {len(repair_requests)} 条报修记录")
    
    # 统计信息
    stats = {
        'PENDING': RepairRequest.objects.filter(status='PENDING').count(),
        'IN_PROGRESS': RepairRequest.objects.filter(status='IN_PROGRESS').count(),
        'COMPLETED': RepairRequest.objects.filter(status='COMPLETED').count(),
        'CANCELLED': RepairRequest.objects.filter(status='CANCELLED').count(),
    }
    
    print("\n📊 报修统计:")
    print(f"   待处理: {stats['PENDING']} 条")
    print(f"   处理中: {stats['IN_PROGRESS']} 条")
    print(f"   已完成: {stats['COMPLETED']} 条")
    print(f"   已取消: {stats['CANCELLED']} 条")
    
    print("\n🎯 测试说明:")
    print("1. 访问前端页面: http://localhost:8080/maintenance")
    print("2. 使用管理员账号登录查看所有报修")
    print("3. 使用学生/教师账号登录查看自己的报修")
    print("4. 测试报修申请的创建、分配、完成等功能")

if __name__ == '__main__':
    create_test_repair_data()