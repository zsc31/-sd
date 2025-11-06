#!/usr/bin/env python3
"""
调试管理员访问报修数据问题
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

def debug_admin_access():
    """调试管理员访问问题"""
    print("🔍 调试管理员访问报修数据问题")
    print("=" * 60)
    
    # 1. 检查test_lab_admin用户
    print("1. 检查test_lab_admin用户信息...")
    try:
        admin_user = User.objects.get(username='test_lab_admin')
        print(f"   用户ID: {admin_user.id}")
        print(f"   用户名: {admin_user.username}")
        print(f"   角色: {admin_user.role}")
        print(f"   是否激活: {admin_user.is_active}")
        print(f"   是否超级用户: {admin_user.is_superuser}")
        print(f"   是否员工: {admin_user.is_staff}")
    except User.DoesNotExist:
        print("   ❌ 用户test_lab_admin不存在")
        return
    
    # 2. 检查所有报修记录
    print("\n2. 检查数据库中的所有报修记录...")
    all_repairs = RepairRequest.objects.all()
    print(f"   数据库总记录数: {all_repairs.count()}")
    
    for repair in all_repairs:
        print(f"   ID: {repair.id}")
        print(f"   设备: {repair.equipment.name if repair.equipment else 'None'}")
        print(f"   报修人: {repair.reporter.username if repair.reporter else 'None'}")
        print(f"   报修人角色: {repair.reporter.role if repair.reporter else 'None'}")
        print(f"   状态: {repair.status}")
        print(f"   创建时间: {repair.created_at}")
        print(f"   描述: {repair.fault_description[:50]}...")
        print("   " + "-" * 40)
    
    # 3. 模拟管理员角色的查询逻辑
    print("\n3. 模拟管理员角色的查询逻辑...")
    if admin_user.role in ['LAB_ADMIN', 'SYS_ADMIN']:
        print(f"   用户角色 {admin_user.role} 应该能看到所有记录")
        admin_repairs = RepairRequest.objects.all()
        print(f"   管理员查询结果: {admin_repairs.count()} 条记录")
        
        for repair in admin_repairs:
            print(f"   - ID: {repair.id}, 设备: {repair.equipment.name if repair.equipment else 'None'}")
    else:
        print(f"   ❌ 用户角色 {admin_user.role} 不是管理员角色")
    
    # 4. 检查RepairRequestListView的查询逻辑
    print("\n4. 检查不同状态的记录...")
    status_choices = [
        ('PENDING', '待处理'),
        ('IN_PROGRESS', '处理中'),
        ('COMPLETED', '已完成'),
        ('CANCELLED', '已取消')
    ]
    status_counts = {}
    for status_choice in status_choices:
        status = status_choice[0]
        count = RepairRequest.objects.filter(status=status).count()
        status_counts[status] = count
        print(f"   {status}: {count} 条记录")
    
    # 5. 检查是否有软删除或其他过滤条件
    print("\n5. 检查记录的详细状态...")
    for repair in all_repairs:
        print(f"   记录 ID {repair.id}:")
        print(f"     - 状态: {repair.status}")
        print(f"     - 是否有设备: {'是' if repair.equipment else '否'}")
        print(f"     - 是否有报修人: {'是' if repair.reporter else '否'}")
        print(f"     - 创建时间: {repair.created_at}")
        if hasattr(repair, 'is_deleted'):
            print(f"     - 是否删除: {repair.is_deleted}")
        if hasattr(repair, 'deleted_at'):
            print(f"     - 删除时间: {repair.deleted_at}")

def test_api_query():
    """测试API查询逻辑"""
    print("\n🔧 测试API查询逻辑...")
    
    try:
        admin_user = User.objects.get(username='test_lab_admin')
        
        # 模拟RepairRequestListView的get_queryset方法
        print("   模拟RepairRequestListView.get_queryset()...")
        
        if admin_user.role in ['LAB_ADMIN', 'SYS_ADMIN']:
            queryset = RepairRequest.objects.all()
            print(f"   管理员查询集: {queryset.count()} 条记录")
            
            # 检查查询集的具体内容
            for repair in queryset:
                print(f"     - ID: {repair.id}, 状态: {repair.status}, 设备: {repair.equipment}")
        
        # 检查是否有额外的过滤条件
        print("\n   检查可能的过滤条件...")
        
        # 检查是否按时间排序有问题
        ordered_repairs = RepairRequest.objects.all().order_by('-created_at')
        print(f"   按时间排序的记录数: {ordered_repairs.count()}")
        
        # 检查是否有select_related或prefetch_related的问题
        try:
            detailed_repairs = RepairRequest.objects.select_related('equipment', 'reporter', 'assigned_to').all()
            print(f"   带关联查询的记录数: {detailed_repairs.count()}")
        except Exception as e:
            print(f"   关联查询出错: {e}")
            
    except Exception as e:
        print(f"   ❌ 测试出错: {e}")

if __name__ == '__main__':
    debug_admin_access()
    test_api_query()