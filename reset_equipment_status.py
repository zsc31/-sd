#!/usr/bin/env python3
"""
重置设备状态脚本
将所有设备状态重置为可用状态
"""
import os
import sys
import django

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lab_system.settings')
django.setup()

from apps.equipment.models import Equipment

def reset_equipment_status():
    """重置设备状态为可用"""
    print("🔧 重置设备状态...")
    print("=" * 50)
    
    # 获取所有设备
    all_equipment = Equipment.objects.all()
    equipment_count = all_equipment.count()
    
    if equipment_count > 0:
        print(f"  发现 {equipment_count} 台设备")
        
        # 将所有设备状态设置为可用
        updated_count = all_equipment.update(status='AVAILABLE')
        print(f"  ✅ 已将 {updated_count} 台设备状态重置为可用")
        
        # 显示更新后的设备状态
        print("\n📋 设备状态更新结果:")
        for eq in all_equipment:
            print(f"    - {eq.name}: {eq.get_status_display()}")
    else:
        print("  ℹ️ 未发现设备")
    
    print("\n" + "=" * 50)
    print("✅ 设备状态重置完成")

if __name__ == '__main__':
    reset_equipment_status()