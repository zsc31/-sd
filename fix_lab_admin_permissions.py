#!/usr/bin/env python3
"""
修复LAB_ADMIN权限问题
"""
import os
import sys
import django

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lab_system.settings')
django.setup()

from apps.maintenance.models import RepairRequest
from django.contrib.auth import get_user_model
from apps.equipment.models import Equipment, Laboratory

User = get_user_model()

def fix_lab_admin_permissions():
    """修复LAB_ADMIN权限问题"""
    print("🔧 修复LAB_ADMIN权限问题")
    print("=" * 60)
    
    try:
        # 1. 获取test_lab_admin用户
        admin_user = User.objects.get(username='test_lab_admin')
        print(f"1. 找到用户: {admin_user.username} (角色: {admin_user.role})")
        
        # 2. 获取所有实验室
        all_labs = Laboratory.objects.all()
        print(f"2. 系统中共有 {all_labs.count()} 个实验室")
        
        # 3. 检查当前管理关系
        current_managed = admin_user.managed_labs.all()
        print(f"3. 当前管理的实验室: {current_managed.count()} 个")
        
        # 4. 方案选择
        print("\n选择修复方案:")
        print("方案1: 为test_lab_admin分配所有实验室的管理权限")
        print("方案2: 为test_lab_admin分配包含报修设备的实验室管理权限")
        print("方案3: 修改代码逻辑，让LAB_ADMIN看到所有报修记录")
        
        # 先尝试方案2：分配包含报修设备的实验室
        repair = RepairRequest.objects.first()
        if repair and repair.equipment and repair.equipment.laboratory:
            target_lab = repair.equipment.laboratory
            print(f"\n执行方案2: 分配实验室 '{target_lab.name}' 给 {admin_user.username}")
            
            # 设置管理关系
            target_lab.manager = admin_user
            target_lab.save()
            
            print(f"✅ 已将 {admin_user.username} 设置为 '{target_lab.name}' 的管理员")
            
            # 验证修复结果
            print("\n验证修复结果:")
            managed_labs = admin_user.managed_labs.all()
            print(f"   现在管理的实验室: {managed_labs.count()} 个")
            for lab in managed_labs:
                print(f"   - {lab.name}")
            
            # 测试查询
            queryset = RepairRequest.objects.filter(equipment__laboratory__in=managed_labs)
            print(f"   查询结果: {queryset.count()} 条报修记录")
            
            return True
        else:
            print("❌ 没有找到报修记录或设备信息")
            return False
            
    except User.DoesNotExist:
        print("❌ 用户test_lab_admin不存在")
        return False
    except Exception as e:
        print(f"❌ 修复过程出错: {e}")
        return False

def alternative_fix_code_logic():
    """备选方案：修改代码逻辑"""
    print("\n🔧 备选方案：修改代码逻辑")
    print("=" * 60)
    
    print("如果不想分配实验室管理权限，可以修改views.py中的权限逻辑：")
    print()
    print("在 RepairRequestListView.get_queryset() 中，将:")
    print("    elif user.role == 'LAB_ADMIN':")
    print("        managed_labs = user.managed_labs.all()")
    print("        queryset = queryset.filter(equipment__laboratory__in=managed_labs)")
    print()
    print("修改为:")
    print("    elif user.role == 'LAB_ADMIN':")
    print("        # LAB_ADMIN可以看到所有报修记录")
    print("        pass  # 不做任何过滤")
    print()
    print("或者更精细的控制:")
    print("    elif user.role == 'LAB_ADMIN':")
    print("        managed_labs = user.managed_labs.all()")
    print("        if managed_labs.exists():")
    print("            queryset = queryset.filter(equipment__laboratory__in=managed_labs)")
    print("        # 如果没有管理实验室，则显示所有记录")

def test_fix():
    """测试修复结果"""
    print("\n🧪 测试修复结果")
    print("=" * 60)
    
    try:
        admin_user = User.objects.get(username='test_lab_admin')
        
        # 模拟RepairRequestListView的查询逻辑
        if admin_user.role == 'LAB_ADMIN':
            managed_labs = admin_user.managed_labs.all()
            queryset = RepairRequest.objects.filter(equipment__laboratory__in=managed_labs)
            
            print(f"管理的实验室: {managed_labs.count()} 个")
            print(f"查询到的报修记录: {queryset.count()} 条")
            
            for repair in queryset:
                print(f"  - ID: {repair.id}, 设备: {repair.equipment.name}, 状态: {repair.status}")
            
            if queryset.count() > 0:
                print("✅ 修复成功！现在应该能在前端看到报修记录了")
                return True
            else:
                print("❌ 仍然查询不到记录")
                return False
    except Exception as e:
        print(f"❌ 测试出错: {e}")
        return False

if __name__ == '__main__':
    success = fix_lab_admin_permissions()
    if success:
        test_fix()
    else:
        alternative_fix_code_logic()