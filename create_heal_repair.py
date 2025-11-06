#!/usr/bin/env python3
"""
为heal用户创建报修申请，测试数据同步
"""
import os
import sys
import django

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lab_system.settings')
django.setup()

from apps.maintenance.models import RepairRequest
from django.contrib.auth import get_user_model
from apps.equipment.models import Equipment

User = get_user_model()

def create_heal_repair():
    """为heal用户创建报修申请"""
    print("🔧 为heal用户创建报修申请")
    print("=" * 40)
    
    try:
        # 获取heal用户
        heal_user = User.objects.get(username='heal')
        print(f"✅ 找到用户: {heal_user.username} (角色: {heal_user.role})")
        
        # 获取一个设备
        equipment = Equipment.objects.first()
        if not equipment:
            print("❌ 没有找到设备")
            return
        
        print(f"✅ 使用设备: {equipment.name}")
        
        # 检查heal是否已有报修申请
        existing_repairs = RepairRequest.objects.filter(reporter=heal_user)
        print(f"📋 heal现有报修申请数: {existing_repairs.count()}")
        
        # 创建新的报修申请
        repair_request = RepairRequest.objects.create(
            equipment=equipment,
            reporter=heal_user,
            fault_description="前端测试报修申请 - 用于验证数据同步功能",
            priority='MEDIUM',
            status='PENDING'
        )
        
        print(f"✅ 成功创建报修申请 ID: {repair_request.id}")
        print(f"   设备: {repair_request.equipment.name}")
        print(f"   报修人: {repair_request.reporter.username}")
        print(f"   状态: {repair_request.status}")
        print(f"   描述: {repair_request.fault_description}")
        
        # 验证创建结果
        heal_repairs_after = RepairRequest.objects.filter(reporter=heal_user)
        print(f"📊 创建后heal的报修申请数: {heal_repairs_after.count()}")
        
        # 显示所有heal的报修申请
        print("\n📋 heal的所有报修申请:")
        for repair in heal_repairs_after:
            print(f"   - ID: {repair.id}, 设备: {repair.equipment.name}, 状态: {repair.status}")
        
        return repair_request
        
    except User.DoesNotExist:
        print("❌ 用户heal不存在")
        return None
    except Exception as e:
        print(f"❌ 创建报修申请失败: {e}")
        return None

def test_role_based_access():
    """测试基于角色的访问控制"""
    print("\n🔐 测试基于角色的访问控制")
    print("-" * 40)
    
    # 获取所有报修申请
    all_repairs = RepairRequest.objects.all()
    print(f"📊 数据库中总报修申请数: {all_repairs.count()}")
    
    # 测试不同用户的访问权限
    users_to_test = ['heal', 'test_lab_admin']
    
    for username in users_to_test:
        try:
            user = User.objects.get(username=username)
            print(f"\n👤 用户: {username} (角色: {user.role})")
            
            if user.role == 'STUDENT':
                # 学生只能看到自己的报修申请
                user_repairs = RepairRequest.objects.filter(reporter=user)
                print(f"   可见报修申请数: {user_repairs.count()}")
                for repair in user_repairs:
                    print(f"   - {repair.equipment.name}: {repair.status}")
                    
            elif user.role in ['LAB_ADMIN', 'SYS_ADMIN']:
                # 管理员可以看到所有报修申请
                admin_repairs = RepairRequest.objects.all()
                print(f"   可见报修申请数: {admin_repairs.count()}")
                for repair in admin_repairs:
                    print(f"   - {repair.equipment.name}: {repair.status} (报修人: {repair.reporter.username})")
                    
        except User.DoesNotExist:
            print(f"❌ 用户 {username} 不存在")

if __name__ == '__main__':
    # 创建heal的报修申请
    repair = create_heal_repair()
    
    # 测试角色访问控制
    test_role_based_access()
    
    if repair:
        print(f"\n🎉 测试数据创建完成！")
        print(f"💡 现在可以用heal用户登录前端测试数据同步功能")
        print(f"🔗 报修申请ID: {repair.id}")