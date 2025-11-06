#!/usr/bin/env python3
"""
数据导入管理器
用于导入和同步真实的维修数据
"""
import os
import sys
import django
import json
import csv
from datetime import datetime
from decimal import Decimal

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lab_system.settings')
django.setup()

from apps.maintenance.models import RepairRequest
from apps.equipment.models import Equipment, Laboratory, EquipmentCategory
from django.contrib.auth import get_user_model
from django.db import transaction

User = get_user_model()

class DataImportManager:
    """数据导入管理器"""
    
    def __init__(self):
        self.import_log = []
        self.error_log = []
    
    def log_info(self, message):
        """记录信息日志"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] INFO: {message}"
        self.import_log.append(log_entry)
        print(f"ℹ️ {message}")
    
    def log_error(self, message):
        """记录错误日志"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] ERROR: {message}"
        self.error_log.append(log_entry)
        print(f"❌ {message}")
    
    def validate_equipment_data(self, equipment_data):
        """验证设备数据"""
        required_fields = ['name', 'model', 'laboratory_name', 'category_name']
        
        for field in required_fields:
            if field not in equipment_data or not equipment_data[field]:
                return False, f"缺少必需字段: {field}"
        
        # 验证状态值
        valid_statuses = ['AVAILABLE', 'IN_USE', 'MAINTENANCE', 'DISABLED']
        if 'status' in equipment_data and equipment_data['status'] not in valid_statuses:
            return False, f"无效的设备状态: {equipment_data['status']}"
        
        return True, "验证通过"
    
    def validate_repair_data(self, repair_data):
        """验证报修数据"""
        required_fields = ['equipment_name', 'reporter_username', 'fault_description']
        
        for field in required_fields:
            if field not in repair_data or not repair_data[field]:
                return False, f"缺少必需字段: {field}"
        
        # 验证优先级
        valid_priorities = ['LOW', 'MEDIUM', 'HIGH', 'URGENT']
        if 'priority' in repair_data and repair_data['priority'] not in valid_priorities:
            return False, f"无效的优先级: {repair_data['priority']}"
        
        # 验证状态
        valid_statuses = ['PENDING', 'IN_PROGRESS', 'COMPLETED', 'CANCELLED']
        if 'status' in repair_data and repair_data['status'] not in valid_statuses:
            return False, f"无效的状态: {repair_data['status']}"
        
        return True, "验证通过"
    
    def import_equipment_from_csv(self, csv_file_path):
        """从CSV文件导入设备数据"""
        self.log_info(f"开始从CSV文件导入设备数据: {csv_file_path}")
        
        if not os.path.exists(csv_file_path):
            self.log_error(f"CSV文件不存在: {csv_file_path}")
            return False
        
        success_count = 0
        error_count = 0
        
        try:
            with open(csv_file_path, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                
                with transaction.atomic():
                    for row_num, row in enumerate(reader, start=2):
                        try:
                            # 验证数据
                            is_valid, message = self.validate_equipment_data(row)
                            if not is_valid:
                                self.log_error(f"第{row_num}行数据验证失败: {message}")
                                error_count += 1
                                continue
                            
                            # 获取或创建实验室
                            laboratory, created = Laboratory.objects.get_or_create(
                                name=row['laboratory_name'],
                                defaults={
                                    'description': f"从CSV导入的实验室: {row['laboratory_name']}",
                                    'location': row.get('laboratory_location', ''),
                                    'capacity': int(row.get('laboratory_capacity', 20))
                                }
                            )
                            
                            # 获取或创建设备分类
                            category, created = EquipmentCategory.objects.get_or_create(
                                name=row['category_name'],
                                defaults={
                                    'description': f"从CSV导入的设备分类: {row['category_name']}"
                                }
                            )
                            
                            # 创建设备
                            equipment = Equipment.objects.create(
                                name=row['name'],
                                model=row['model'],
                                serial_number=row.get('serial_number', ''),
                                manufacturer=row.get('manufacturer', ''),
                                purchase_date=datetime.strptime(row['purchase_date'], '%Y-%m-%d').date() if row.get('purchase_date') else None,
                                warranty_expiry=datetime.strptime(row['warranty_expiry'], '%Y-%m-%d').date() if row.get('warranty_expiry') else None,
                                status=row.get('status', 'AVAILABLE'),
                                location=row.get('location', ''),
                                specifications=row.get('specifications', ''),
                                laboratory=laboratory,
                                category=category
                            )
                            
                            success_count += 1
                            self.log_info(f"成功导入设备: {equipment.name}")
                            
                        except Exception as e:
                            self.log_error(f"第{row_num}行导入失败: {str(e)}")
                            error_count += 1
                            continue
            
            self.log_info(f"设备数据导入完成 - 成功: {success_count}, 失败: {error_count}")
            return True
            
        except Exception as e:
            self.log_error(f"CSV文件读取失败: {str(e)}")
            return False
    
    def import_repair_from_csv(self, csv_file_path):
        """从CSV文件导入报修数据"""
        self.log_info(f"开始从CSV文件导入报修数据: {csv_file_path}")
        
        if not os.path.exists(csv_file_path):
            self.log_error(f"CSV文件不存在: {csv_file_path}")
            return False
        
        success_count = 0
        error_count = 0
        
        try:
            with open(csv_file_path, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                
                with transaction.atomic():
                    for row_num, row in enumerate(reader, start=2):
                        try:
                            # 验证数据
                            is_valid, message = self.validate_repair_data(row)
                            if not is_valid:
                                self.log_error(f"第{row_num}行数据验证失败: {message}")
                                error_count += 1
                                continue
                            
                            # 查找设备
                            try:
                                equipment = Equipment.objects.get(name=row['equipment_name'])
                            except Equipment.DoesNotExist:
                                self.log_error(f"第{row_num}行: 设备不存在 - {row['equipment_name']}")
                                error_count += 1
                                continue
                            
                            # 查找报修用户
                            try:
                                reporter = User.objects.get(username=row['reporter_username'])
                            except User.DoesNotExist:
                                self.log_error(f"第{row_num}行: 用户不存在 - {row['reporter_username']}")
                                error_count += 1
                                continue
                            
                            # 查找维修人员（如果指定）
                            assigned_to = None
                            if row.get('assigned_to_username'):
                                try:
                                    assigned_to = User.objects.get(username=row['assigned_to_username'])
                                except User.DoesNotExist:
                                    self.log_error(f"第{row_num}行: 维修人员不存在 - {row['assigned_to_username']}")
                            
                            # 创建报修记录
                            repair_request = RepairRequest.objects.create(
                                equipment=equipment,
                                reporter=reporter,
                                fault_description=row['fault_description'],
                                priority=row.get('priority', 'MEDIUM'),
                                status=row.get('status', 'PENDING'),
                                assigned_to=assigned_to,
                                repair_notes=row.get('repair_notes', ''),
                                repair_cost=Decimal(row.get('repair_cost', '0')),
                                completed_at=datetime.strptime(row['completed_at'], '%Y-%m-%d %H:%M:%S') if row.get('completed_at') else None,
                                created_at=datetime.strptime(row['created_at'], '%Y-%m-%d %H:%M:%S') if row.get('created_at') else datetime.now()
                            )
                            
                            success_count += 1
                            self.log_info(f"成功导入报修记录: {repair_request.id}")
                            
                        except Exception as e:
                            self.log_error(f"第{row_num}行导入失败: {str(e)}")
                            error_count += 1
                            continue
            
            self.log_info(f"报修数据导入完成 - 成功: {success_count}, 失败: {error_count}")
            return True
            
        except Exception as e:
            self.log_error(f"CSV文件读取失败: {str(e)}")
            return False
    
    def import_from_json(self, json_file_path):
        """从JSON文件导入数据"""
        self.log_info(f"开始从JSON文件导入数据: {json_file_path}")
        
        if not os.path.exists(json_file_path):
            self.log_error(f"JSON文件不存在: {json_file_path}")
            return False
        
        try:
            with open(json_file_path, 'r', encoding='utf-8') as file:
                data = json.load(file)
            
            # 导入设备数据
            if 'equipment' in data:
                for eq_data in data['equipment']:
                    # 处理设备导入逻辑
                    pass
            
            # 导入报修数据
            if 'repair_requests' in data:
                for repair_data in data['repair_requests']:
                    # 处理报修导入逻辑
                    pass
            
            return True
            
        except Exception as e:
            self.log_error(f"JSON文件处理失败: {str(e)}")
            return False
    
    def generate_sample_csv(self):
        """生成示例CSV文件"""
        # 生成设备示例CSV
        equipment_sample = [
            {
                'name': '高精度分析天平',
                'model': 'Sartorius MSA225S',
                'serial_number': 'SAR2023001',
                'manufacturer': 'Sartorius',
                'purchase_date': '2023-01-15',
                'warranty_expiry': '2026-01-15',
                'status': 'AVAILABLE',
                'location': 'A区-101',
                'specifications': '精度0.1mg，量程220g',
                'laboratory_name': '分析化学实验室',
                'laboratory_location': '化学楼3层',
                'laboratory_capacity': '30',
                'category_name': '分析仪器'
            }
        ]
        
        with open('equipment_sample.csv', 'w', newline='', encoding='utf-8') as file:
            writer = csv.DictWriter(file, fieldnames=equipment_sample[0].keys())
            writer.writeheader()
            writer.writerows(equipment_sample)
        
        # 生成报修示例CSV
        repair_sample = [
            {
                'equipment_name': '高精度分析天平',
                'reporter_username': 'zhang_san',
                'fault_description': '天平显示屏出现闪烁，读数不稳定',
                'priority': 'HIGH',
                'status': 'PENDING',
                'assigned_to_username': 'repair_tech',
                'repair_notes': '',
                'repair_cost': '0',
                'completed_at': '',
                'created_at': '2024-01-20 09:30:00'
            }
        ]
        
        with open('repair_requests_sample.csv', 'w', newline='', encoding='utf-8') as file:
            writer = csv.DictWriter(file, fieldnames=repair_sample[0].keys())
            writer.writeheader()
            writer.writerows(repair_sample)
        
        self.log_info("已生成示例CSV文件: equipment_sample.csv, repair_requests_sample.csv")
    
    def save_logs(self):
        """保存日志文件"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # 保存导入日志
        with open(f'import_log_{timestamp}.txt', 'w', encoding='utf-8') as file:
            file.write('\n'.join(self.import_log))
        
        # 保存错误日志
        if self.error_log:
            with open(f'import_errors_{timestamp}.txt', 'w', encoding='utf-8') as file:
                file.write('\n'.join(self.error_log))
        
        self.log_info(f"日志已保存: import_log_{timestamp}.txt")

def main():
    """主函数"""
    import_manager = DataImportManager()
    
    print("🔄 数据导入管理器")
    print("=" * 50)
    print("1. 生成示例CSV文件")
    print("2. 从CSV导入设备数据")
    print("3. 从CSV导入报修数据")
    print("4. 从JSON导入数据")
    print("5. 退出")
    
    while True:
        choice = input("\n请选择操作 (1-5): ")
        
        if choice == '1':
            import_manager.generate_sample_csv()
        elif choice == '2':
            csv_file = input("请输入设备CSV文件路径: ")
            import_manager.import_equipment_from_csv(csv_file)
        elif choice == '3':
            csv_file = input("请输入报修CSV文件路径: ")
            import_manager.import_repair_from_csv(csv_file)
        elif choice == '4':
            json_file = input("请输入JSON文件路径: ")
            import_manager.import_from_json(json_file)
        elif choice == '5':
            import_manager.save_logs()
            print("👋 再见！")
            break
        else:
            print("❌ 无效选择，请重新输入")

if __name__ == '__main__':
    main()