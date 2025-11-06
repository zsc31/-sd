#!/usr/bin/env python3
"""
数据备份脚本
备份当前数据库中的维护报修和设备数据
"""
import os
import sys
import django
import json
from datetime import datetime

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lab_system.settings')
django.setup()

from apps.maintenance.models import RepairRequest
from apps.equipment.models import Equipment, EquipmentCategory, Laboratory
from django.contrib.auth import get_user_model
from django.core import serializers

User = get_user_model()

def backup_data():
    """备份数据"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = f"data_backup_{timestamp}"
    
    # 创建备份目录
    if not os.path.exists(backup_dir):
        os.makedirs(backup_dir)
    
    print(f"🔄 开始数据备份到目录: {backup_dir}")
    print("=" * 50)
    
    # 1. 备份维护报修数据
    print("📋 备份维护报修数据...")
    maintenance_data = RepairRequest.objects.all()
    with open(f"{backup_dir}/repair_requests.json", 'w', encoding='utf-8') as f:
        serialized_data = serializers.serialize('json', maintenance_data, ensure_ascii=False, indent=2)
        f.write(serialized_data)
    print(f"  ✅ 已备份 {maintenance_data.count()} 条维护报修记录")
    
    # 2. 备份设备数据
    print("🔧 备份设备数据...")
    equipment_data = Equipment.objects.all()
    with open(f"{backup_dir}/equipment.json", 'w', encoding='utf-8') as f:
        serialized_data = serializers.serialize('json', equipment_data, ensure_ascii=False, indent=2)
        f.write(serialized_data)
    print(f"  ✅ 已备份 {equipment_data.count()} 台设备记录")
    
    # 3. 备份实验室数据
    print("🏢 备份实验室数据...")
    lab_data = Laboratory.objects.all()
    with open(f"{backup_dir}/laboratories.json", 'w', encoding='utf-8') as f:
        serialized_data = serializers.serialize('json', lab_data, ensure_ascii=False, indent=2)
        f.write(serialized_data)
    print(f"  ✅ 已备份 {lab_data.count()} 个实验室记录")
    
    # 4. 备份设备分类数据
    print("📂 备份设备分类数据...")
    category_data = EquipmentCategory.objects.all()
    with open(f"{backup_dir}/equipment_categories.json", 'w', encoding='utf-8') as f:
        serialized_data = serializers.serialize('json', category_data, ensure_ascii=False, indent=2)
        f.write(serialized_data)
    print(f"  ✅ 已备份 {category_data.count()} 个设备分类记录")
    
    # 5. 创建备份信息文件
    backup_info = {
        "backup_time": timestamp,
        "backup_description": "维护报修功能数据备份",
        "data_summary": {
            "maintenance_requests": maintenance_data.count(),
            "equipment": equipment_data.count(),
            "laboratories": lab_data.count(),
            "equipment_categories": category_data.count()
        },
        "data_analysis": {
            "test_repair_requests": RepairRequest.objects.filter(
                reporter__username__icontains='test'
            ).count(),
            "test_equipment": Equipment.objects.filter(name__icontains='测试').count()
        }
    }
    
    with open(f"{backup_dir}/backup_info.json", 'w', encoding='utf-8') as f:
        json.dump(backup_info, f, ensure_ascii=False, indent=2)
    
    print("\n📊 备份统计:")
    print(f"  维护报修记录: {backup_info['data_summary']['maintenance_requests']} 条")
    print(f"  设备记录: {backup_info['data_summary']['equipment']} 台")
    print(f"  实验室记录: {backup_info['data_summary']['laboratories']} 个")
    print(f"  设备分类记录: {backup_info['data_summary']['equipment_categories']} 个")
    print(f"  测试报修记录: {backup_info['data_analysis']['test_repair_requests']} 条")
    print(f"  测试设备记录: {backup_info['data_analysis']['test_equipment']} 台")
    
    print("\n" + "=" * 50)
    print(f"✅ 数据备份完成，备份文件保存在: {backup_dir}")
    return backup_dir

if __name__ == '__main__':
    backup_data()