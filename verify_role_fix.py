#!/usr/bin/env python3
"""
验证角色权限修复
"""

import os
import sys
import django

# 设置Django环境
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lab_system.settings')
django.setup()

from apps.authentication.models import User
from apps.authentication.serializers import UserSerializer

def verify_role_fix():
    """验证角色权限修复"""
    print("=== 验证角色权限修复 ===")
    
    try:
        admin_user = User.objects.get(username='admin')
        serializer = UserSerializer(admin_user)
        user_role = serializer.data['role']
        
        print(f"用户角色: {user_role}")
        print()
        
        # 模拟修复后的前端权限检查
        print("=== 修复后的权限检查结果 ===")
        can_approve = user_role in ['TEACHER', 'LAB_ADMIN']
        can_maintain = user_role == 'LAB_ADMIN'
        can_view_stats = user_role in ['LAB_ADMIN', 'SYS_ADMIN']
        is_admin = user_role == 'SYS_ADMIN'
        can_manage_equipment = user_role in ['SYS_ADMIN', 'LAB_ADMIN']
        
        print(f"✓ canApprove: {can_approve}")
        print(f"✓ canMaintain: {can_maintain}")
        print(f"✓ canViewStats: {can_view_stats}")
        print(f"✓ isAdmin: {is_admin}")
        print(f"✓ canManageEquipment: {can_manage_equipment}")
        
        print()
        print("=== 权限分析 ===")
        if user_role == 'SYS_ADMIN':
            print("✓ 系统管理员权限:")
            print("  - 可以查看统计信息")
            print("  - 是管理员")
            print("  - 可以管理设备状态")
            print("  - 不能审批申请 (需要TEACHER或LAB_ADMIN角色)")
            print("  - 不能维护设备 (需要LAB_ADMIN角色)")
        
        print()
        print("=== 建议 ===")
        print("如果系统管理员需要所有权限，建议:")
        print("1. 修改权限逻辑，让SYS_ADMIN拥有所有权限")
        print("2. 或者为admin用户分配LAB_ADMIN角色")
        
    except Exception as e:
        print(f"❌ 错误: {e}")

if __name__ == '__main__':
    verify_role_fix()