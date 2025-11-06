#!/usr/bin/env python
"""
创建测试数据脚本
"""
import os
import sys
import django

# 设置Django环境
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lab_system.settings')
django.setup()

from apps.equipment.models import Equipment, EquipmentCategory, Laboratory
from django.contrib.auth import get_user_model

User = get_user_model()

def create_test_data():
    """创建测试数据"""
    print("开始创建测试数据...")
    
    # 创建设备分类
    categories = [
        {'name': '显微镜', 'description': '各类显微镜设备'},
        {'name': '分析仪器', 'description': '化学分析仪器'},
        {'name': '测量设备', 'description': '精密测量设备'},
        {'name': '计算机设备', 'description': '计算机及相关设备'},
    ]
    
    created_categories = []
    for cat_data in categories:
        category, created = EquipmentCategory.objects.get_or_create(
            name=cat_data['name'],
            defaults={'description': cat_data['description']}
        )
        created_categories.append(category)
        print(f"{'创建' if created else '已存在'} 分类: {category.name}")
    
    # 创建实验室
    labs = [
        {'name': '物理实验室A', 'location': '理工楼201', 'capacity': 30},
        {'name': '化学实验室B', 'location': '理工楼301', 'capacity': 25},
        {'name': '生物实验室C', 'location': '生科楼101', 'capacity': 20},
        {'name': '计算机实验室D', 'location': '信息楼501', 'capacity': 40},
    ]
    
    created_labs = []
    for lab_data in labs:
        lab, created = Laboratory.objects.get_or_create(
            name=lab_data['name'],
            defaults={
                'location': lab_data['location'],
                'capacity': lab_data['capacity']
            }
        )
        created_labs.append(lab)
        print(f"{'创建' if created else '已存在'} 实验室: {lab.name}")
    
    # 创建设备
    equipments = [
        {
            'name': '光学显微镜',
            'model': 'Olympus CX23',
            'serial_number': 'OLY001',
            'category': created_categories[0],  # 显微镜
            'laboratory': created_labs[0],      # 物理实验室A
            'status': 'AVAILABLE'
        },
        {
            'name': '电子显微镜',
            'model': 'JEOL JSM-6010',
            'serial_number': 'JEOL001',
            'category': created_categories[0],  # 显微镜
            'laboratory': created_labs[0],      # 物理实验室A
            'status': 'AVAILABLE'
        },
        {
            'name': '气相色谱仪',
            'model': 'Agilent 7890B',
            'serial_number': 'AG001',
            'category': created_categories[1],  # 分析仪器
            'laboratory': created_labs[1],      # 化学实验室B
            'status': 'AVAILABLE'
        },
        {
            'name': '液相色谱仪',
            'model': 'Waters ACQUITY',
            'serial_number': 'WAT001',
            'category': created_categories[1],  # 分析仪器
            'laboratory': created_labs[1],      # 化学实验室B
            'status': 'MAINTENANCE'
        },
        {
            'name': '精密天平',
            'model': 'Mettler Toledo XS205',
            'serial_number': 'MT001',
            'category': created_categories[2],  # 测量设备
            'laboratory': created_labs[2],      # 生物实验室C
            'status': 'AVAILABLE'
        },
        {
            'name': '高性能工作站',
            'model': 'Dell Precision 7760',
            'serial_number': 'DELL001',
            'category': created_categories[3],  # 计算机设备
            'laboratory': created_labs[3],      # 计算机实验室D
            'status': 'AVAILABLE'
        }
    ]
    
    for eq_data in equipments:
        equipment, created = Equipment.objects.get_or_create(
            serial_number=eq_data['serial_number'],
            defaults=eq_data
        )
        print(f"{'创建' if created else '已存在'} 设备: {equipment.name} ({equipment.serial_number})")
    
    print("测试数据创建完成！")
    print(f"分类数量: {EquipmentCategory.objects.count()}")
    print(f"实验室数量: {Laboratory.objects.count()}")
    print(f"设备数量: {Equipment.objects.count()}")

if __name__ == '__main__':
    create_test_data()