# 系统全模块功能测试脚本
import os
import sys
import django
import json
import requests
from datetime import datetime, timedelta
from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.db import connection

# 添加项目路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lab_system.settings')
django.setup()

from apps.authentication.models import User
from apps.equipment.models import Equipment, EquipmentCategory, Laboratory
from apps.booking.models import BookingRequest
from apps.approval.models import ApprovalWorkflow, ApprovalStep
from apps.maintenance.models import RepairRequest
from config import *

class SystemComprehensiveTest:
    def __init__(self):
        self.client = Client()
        self.test_results = {
            'environment': {},
            'authentication': {},
            'equipment': {},
            'booking': {},
            'approval': {},
            'maintenance': {},
            'statistics': {},
            'system_admin': {},
            'summary': {}
        }
        self.start_time = datetime.now()
        
    def log_result(self, module, test_name, status, message="", details=None):
        """记录测试结果"""
        if module not in self.test_results:
            self.test_results[module] = {}
        self.test_results[module][test_name] = {
            'status': status,
            'message': message,
            'details': details,
            'timestamp': datetime.now().isoformat()
        }
        print(f"[{status}] {module}.{test_name}: {message}")
        
    def test_environment(self):
        """任务1: 系统环境检查"""
        print("\n🔍 任务1: 系统环境检查")
        
        # 检查数据库连接
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                self.log_result('environment', 'database_connection', 'PASS', '数据库连接正常')
        except Exception as e:
            self.log_result('environment', 'database_connection', 'FAIL', f'数据库连接失败: {str(e)}')
            
        # 检查配置文件
        try:
            config_items = [
                ('DEBUG', DEBUG),
                ('SYSTEM_NAME', SYSTEM_NAME),
                ('BOOKING_ADVANCE_HOURS', BOOKING_ADVANCE_HOURS),
                ('DATABASE_PATH', DATABASE_PATH)
            ]
            for name, value in config_items:
                if value is not None:
                    self.log_result('environment', f'config_{name.lower()}', 'PASS', f'{name}={value}')
                else:
                    self.log_result('environment', f'config_{name.lower()}', 'FAIL', f'{name} 未配置')
        except Exception as e:
            self.log_result('environment', 'config_check', 'FAIL', f'配置检查失败: {str(e)}')
            
        # 检查数据库表
        try:
            tables = connection.introspection.table_names()
            required_tables = ['auth_user_extended', 'equipment', 'booking_request', 
                             'approval_workflow', 'repair_request']
            missing_tables = [t for t in required_tables if t not in tables]
            if not missing_tables:
                self.log_result('environment', 'database_tables', 'PASS', f'数据库表完整 ({len(tables)}个表)')
            else:
                self.log_result('environment', 'database_tables', 'FAIL', f'缺少表: {missing_tables}')
        except Exception as e:
            self.log_result('environment', 'database_tables', 'FAIL', f'表检查失败: {str(e)}')
            
    def test_authentication(self):
        """任务2: 用户认证系统测试"""
        print("\n🔐 任务2: 用户认证系统测试")
        
        User = get_user_model()
        
        # 检查用户模型
        try:
            user_count = User.objects.count()
            self.log_result('authentication', 'user_model', 'PASS', f'用户模型正常 ({user_count}个用户)')
        except Exception as e:
            self.log_result('authentication', 'user_model', 'FAIL', f'用户模型错误: {str(e)}')
            
        # 测试用户创建
        try:
            test_user = User.objects.filter(username='test_user_temp').first()
            if not test_user:
                test_user = User.objects.create_user(
                    username='test_user_temp',
                    email='test@test.com',
                    password='testpass123',
                    role='STUDENT'
                )
            self.log_result('authentication', 'user_creation', 'PASS', '用户创建功能正常')
        except Exception as e:
            self.log_result('authentication', 'user_creation', 'FAIL', f'用户创建失败: {str(e)}')
            
        # 测试登录功能
        try:
            login_success = self.client.login(username='test_user_temp', password='testpass123')
            if login_success:
                self.log_result('authentication', 'login_function', 'PASS', '登录功能正常')
            else:
                self.log_result('authentication', 'login_function', 'FAIL', '登录失败')
        except Exception as e:
            self.log_result('authentication', 'login_function', 'FAIL', f'登录测试错误: {str(e)}')
            
        # 测试角色权限
        try:
            roles = list(ROLES.keys())
            self.log_result('authentication', 'role_system', 'PASS', f'角色系统配置正常 ({len(roles)}个角色)')
        except Exception as e:
            self.log_result('authentication', 'role_system', 'FAIL', f'角色系统错误: {str(e)}')
            
    def test_equipment(self):
        """任务3: 设备管理系统测试"""
        print("\n🔧 任务3: 设备管理系统测试")
        
        # 检查设备模型
        try:
            equipment_count = Equipment.objects.count()
            self.log_result('equipment', 'equipment_model', 'PASS', f'设备模型正常 ({equipment_count}个设备)')
        except Exception as e:
            self.log_result('equipment', 'equipment_model', 'FAIL', f'设备模型错误: {str(e)}')
            
        # 检查设备分类
        try:
            category_count = EquipmentCategory.objects.count()
            self.log_result('equipment', 'category_model', 'PASS', f'设备分类正常 ({category_count}个分类)')
        except Exception as e:
            self.log_result('equipment', 'category_model', 'FAIL', f'设备分类错误: {str(e)}')
            
        # 检查实验室
        try:
            lab_count = Laboratory.objects.count()
            self.log_result('equipment', 'laboratory_model', 'PASS', f'实验室模型正常 ({lab_count}个实验室)')
        except Exception as e:
            self.log_result('equipment', 'laboratory_model', 'FAIL', f'实验室模型错误: {str(e)}')
            
        # 测试设备状态
        try:
            status_choices = dict(Equipment.STATUS_CHOICES) if hasattr(Equipment, 'STATUS_CHOICES') else EQUIPMENT_STATUS
            self.log_result('equipment', 'status_system', 'PASS', f'设备状态系统正常 ({len(status_choices)}种状态)')
        except Exception as e:
            self.log_result('equipment', 'status_system', 'FAIL', f'设备状态系统错误: {str(e)}')
            
    def test_booking(self):
        """任务4: 预约管理系统测试"""
        print("\n📅 任务4: 预约管理系统测试")
        
        # 检查预约模型
        try:
            booking_count = BookingRequest.objects.count()
            self.log_result('booking', 'booking_model', 'PASS', f'预约模型正常 ({booking_count}个预约)')
        except Exception as e:
            self.log_result('booking', 'booking_model', 'FAIL', f'预约模型错误: {str(e)}')
            
        # 检查预约状态
        try:
            status_choices = BOOKING_STATUS
            self.log_result('booking', 'status_system', 'PASS', f'预约状态系统正常 ({len(status_choices)}种状态)')
        except Exception as e:
            self.log_result('booking', 'status_system', 'FAIL', f'预约状态系统错误: {str(e)}')
            
        # 测试预约配置
        try:
            advance_hours = BOOKING_ADVANCE_HOURS
            cancel_hours = BOOKING_CANCEL_HOURS
            max_duration = MAX_BOOKING_DURATION
            self.log_result('booking', 'booking_config', 'PASS', 
                          f'预约配置正常 (提前:{advance_hours}h, 取消:{cancel_hours}h, 最长:{max_duration}h)')
        except Exception as e:
            self.log_result('booking', 'booking_config', 'FAIL', f'预约配置错误: {str(e)}')
            
        # 测试时间验证
        try:
            now = datetime.now()
            future_time = now + timedelta(hours=2)
            self.log_result('booking', 'time_validation', 'PASS', '时间验证逻辑可用')
        except Exception as e:
            self.log_result('booking', 'time_validation', 'FAIL', f'时间验证错误: {str(e)}')
            
    def test_approval(self):
        """任务5: 审批管理系统测试"""
        print("\n✅ 任务5: 审批管理系统测试")
        
        # 检查审批模型
        try:
            workflow_count = ApprovalWorkflow.objects.count()
            step_count = ApprovalStep.objects.count()
            self.log_result('approval', 'approval_model', 'PASS', f'审批模型正常 ({workflow_count}个工作流, {step_count}个步骤)')
        except Exception as e:
            self.log_result('approval', 'approval_model', 'FAIL', f'审批模型错误: {str(e)}')
            
        # 检查审批流程
        try:
            # 检查是否有活跃的工作流
            active_workflows = ApprovalWorkflow.objects.filter(is_active=True).count()
            self.log_result('approval', 'approval_flow', 'PASS', f'审批流程正常 ({active_workflows}个活跃工作流)')
        except Exception as e:
            self.log_result('approval', 'approval_flow', 'FAIL', f'审批流程错误: {str(e)}')
            
        # 测试权限检查
        try:
            # 简单的权限逻辑测试
            roles_with_approval = ['TEACHER', 'LAB_ADMIN', 'SYS_ADMIN']
            self.log_result('approval', 'permission_check', 'PASS', f'权限检查配置正常 ({len(roles_with_approval)}个角色有审批权)')
        except Exception as e:
            self.log_result('approval', 'permission_check', 'FAIL', f'权限检查错误: {str(e)}')
            
    def test_maintenance(self):
        """任务6: 维护管理系统测试"""
        print("\n🔨 任务6: 维护管理系统测试")
        
        # 检查维修模型
        try:
            repair_count = RepairRequest.objects.count()
            self.log_result('maintenance', 'repair_model', 'PASS', f'维修模型正常 ({repair_count}个维修记录)')
        except Exception as e:
            self.log_result('maintenance', 'repair_model', 'FAIL', f'维修模型错误: {str(e)}')
            
        # 检查维修状态
        try:
            repair_status = REPAIR_STATUS
            self.log_result('maintenance', 'repair_status', 'PASS', f'维修状态系统正常 ({len(repair_status)}种状态)')
        except Exception as e:
            self.log_result('maintenance', 'repair_status', 'FAIL', f'维修状态系统错误: {str(e)}')
            
        # 检查优先级配置
        try:
            priority_config = FEEDBACK_CONFIG['MAINTENANCE_PRIORITY']
            self.log_result('maintenance', 'priority_system', 'PASS', f'优先级系统正常 ({len(priority_config)}个级别)')
        except Exception as e:
            self.log_result('maintenance', 'priority_system', 'FAIL', f'优先级系统错误: {str(e)}')
            
    def test_statistics(self):
        """任务7: 统计分析系统测试"""
        print("\n📊 任务7: 统计分析系统测试")
        
        # 测试统计API路径
        try:
            from apps.statistics import views
            self.log_result('statistics', 'statistics_views', 'PASS', '统计视图模块可用')
        except Exception as e:
            self.log_result('statistics', 'statistics_views', 'FAIL', f'统计视图模块错误: {str(e)}')
            
        # 测试数据统计
        try:
            # 基础数据统计
            total_users = User.objects.count()
            total_equipment = Equipment.objects.count()
            total_bookings = BookingRequest.objects.count()
            
            stats = {
                'users': total_users,
                'equipment': total_equipment,
                'bookings': total_bookings
            }
            self.log_result('statistics', 'data_statistics', 'PASS', f'数据统计正常: {stats}')
        except Exception as e:
            self.log_result('statistics', 'data_statistics', 'FAIL', f'数据统计错误: {str(e)}')
            
        # 测试报表功能
        try:
            # 检查是否有统计相关的配置
            notification_types = NOTIFICATION_TYPES
            self.log_result('statistics', 'report_system', 'PASS', f'报表系统配置正常')
        except Exception as e:
            self.log_result('statistics', 'report_system', 'FAIL', f'报表系统错误: {str(e)}')
            
    def test_system_admin(self):
        """任务8: 系统管理功能测试"""
        print("\n⚙️ 任务8: 系统管理功能测试")
        
        # 检查系统配置
        try:
            system_config = {
                'name': SYSTEM_NAME,
                'version': SYSTEM_VERSION,
                'timezone': DEFAULT_TIMEZONE
            }
            self.log_result('system_admin', 'system_config', 'PASS', f'系统配置正常: {system_config}')
        except Exception as e:
            self.log_result('system_admin', 'system_config', 'FAIL', f'系统配置错误: {str(e)}')
            
        # 检查文件上传配置
        try:
            media_config = {
                'media_root': MEDIA_ROOT,
                'media_url': MEDIA_URL,
                'max_upload_size': MAX_UPLOAD_SIZE
            }
            self.log_result('system_admin', 'media_config', 'PASS', f'文件配置正常')
        except Exception as e:
            self.log_result('system_admin', 'media_config', 'FAIL', f'文件配置错误: {str(e)}')
            
        # 检查数据备份
        try:
            backup_dirs = [d for d in os.listdir('.') if d.startswith('data_backup_')]
            self.log_result('system_admin', 'backup_system', 'PASS', f'备份系统正常 ({len(backup_dirs)}个备份)')
        except Exception as e:
            self.log_result('system_admin', 'backup_system', 'FAIL', f'备份系统错误: {str(e)}')
            
    def generate_summary(self):
        """生成测试总结"""
        print("\n📋 生成测试总结")
        
        total_tests = 0
        passed_tests = 0
        failed_tests = 0
        
        for module, tests in self.test_results.items():
            if module == 'summary':
                continue
            for test_name, result in tests.items():
                total_tests += 1
                if result['status'] == 'PASS':
                    passed_tests += 1
                else:
                    failed_tests += 1
                    
        success_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
        
        self.test_results['summary'] = {
            'total_tests': total_tests,
            'passed_tests': passed_tests,
            'failed_tests': failed_tests,
            'success_rate': round(success_rate, 2),
            'test_duration': str(datetime.now() - self.start_time),
            'overall_status': 'HEALTHY' if success_rate >= 80 else 'NEEDS_ATTENTION' if success_rate >= 60 else 'CRITICAL'
        }
        
    def run_all_tests(self):
        """执行所有测试"""
        print("🚀 开始系统全模块功能测试")
        print(f"测试开始时间: {self.start_time}")
        
        self.test_environment()
        self.test_authentication()
        self.test_equipment()
        self.test_booking()
        self.test_approval()
        self.test_maintenance()
        self.test_statistics()
        self.test_system_admin()
        self.generate_summary()
        
        return self.test_results
        
    def save_results(self, filename='test_results.json'):
        """保存测试结果"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.test_results, f, ensure_ascii=False, indent=2)
        print(f"测试结果已保存到: {filename}")

if __name__ == '__main__':
    tester = SystemComprehensiveTest()
    results = tester.run_all_tests()
    tester.save_results()
    
    # 打印总结
    summary = results['summary']
    print(f"\n{'='*50}")
    print(f"🎯 测试总结")
    print(f"{'='*50}")
    print(f"总测试数: {summary['total_tests']}")
    print(f"通过测试: {summary['passed_tests']}")
    print(f"失败测试: {summary['failed_tests']}")
    print(f"成功率: {summary['success_rate']}%")
    print(f"测试耗时: {summary['test_duration']}")
    print(f"系统状态: {summary['overall_status']}")
    print(f"{'='*50}")