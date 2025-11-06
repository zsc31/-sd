# 快速修复建议脚本
import os
import sys
import django
import subprocess
from datetime import datetime

# 添加项目路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lab_system.settings')

class QuickFixManager:
    def __init__(self):
        self.fixes_applied = []
        self.fixes_failed = []
        
    def log_fix(self, fix_name, status, message):
        """记录修复结果"""
        fix_info = {
            'name': fix_name,
            'status': status,
            'message': message,
            'timestamp': datetime.now().isoformat()
        }
        
        if status == 'SUCCESS':
            self.fixes_applied.append(fix_info)
            print(f"✅ {fix_name}: {message}")
        else:
            self.fixes_failed.append(fix_info)
            print(f"❌ {fix_name}: {message}")
    
    def fix_database_tables(self):
        """修复数据库表问题"""
        print("🔧 修复数据库表问题...")
        
        try:
            # 检查是否需要创建迁移
            result = subprocess.run(['python', 'manage.py', 'makemigrations'], 
                                  capture_output=True, text=True, cwd='.')
            if result.returncode == 0:
                self.log_fix('makemigrations', 'SUCCESS', '迁移文件创建成功')
            else:
                self.log_fix('makemigrations', 'WARNING', f'迁移文件创建警告: {result.stderr}')
            
            # 执行迁移
            result = subprocess.run(['python', 'manage.py', 'migrate'], 
                                  capture_output=True, text=True, cwd='.')
            if result.returncode == 0:
                self.log_fix('migrate', 'SUCCESS', '数据库迁移成功')
            else:
                self.log_fix('migrate', 'FAILED', f'数据库迁移失败: {result.stderr}')
                
        except Exception as e:
            self.log_fix('database_migration', 'FAILED', f'数据库修复异常: {str(e)}')
    
    def setup_basic_approval_workflow(self):
        """设置基础审批工作流"""
        print("🔧 设置基础审批工作流...")
        
        try:
            django.setup()
            from apps.approval.models import ApprovalWorkflow, ApprovalStep
            
            # 创建基础审批工作流
            workflow, created = ApprovalWorkflow.objects.get_or_create(
                name='设备预约审批',
                defaults={
                    'description': '设备预约的标准审批流程',
                    'is_active': True
                }
            )
            
            if created:
                # 创建审批步骤
                steps = [
                    {'step_order': 1, 'step_name': '指导教师审批', 'approver_role': 'TEACHER'},
                    {'step_order': 2, 'step_name': '实验室管理员审批', 'approver_role': 'LAB_ADMIN'}
                ]
                
                for step_data in steps:
                    ApprovalStep.objects.create(
                        workflow=workflow,
                        **step_data
                    )
                
                self.log_fix('approval_workflow', 'SUCCESS', f'创建基础审批工作流: {workflow.name}')
            else:
                self.log_fix('approval_workflow', 'INFO', '审批工作流已存在')
                
        except Exception as e:
            self.log_fix('approval_workflow', 'FAILED', f'审批工作流设置失败: {str(e)}')
    
    def verify_system_health(self):
        """验证系统健康状态"""
        print("🔧 验证系统健康状态...")
        
        try:
            django.setup()
            from django.db import connection
            from apps.authentication.models import User
            from apps.equipment.models import Equipment
            from apps.booking.models import BookingRequest
            
            # 检查数据库连接
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                self.log_fix('database_connection', 'SUCCESS', '数据库连接正常')
            
            # 检查基础数据
            user_count = User.objects.count()
            equipment_count = Equipment.objects.count()
            booking_count = BookingRequest.objects.count()
            
            self.log_fix('data_integrity', 'SUCCESS', 
                        f'数据完整性检查通过 (用户:{user_count}, 设备:{equipment_count}, 预约:{booking_count})')
            
        except Exception as e:
            self.log_fix('system_verification', 'FAILED', f'系统验证失败: {str(e)}')
    
    def create_test_data_if_needed(self):
        """如果需要，创建测试数据"""
        print("🔧 检查测试数据...")
        
        try:
            django.setup()
            from apps.authentication.models import User
            from apps.equipment.models import Equipment, EquipmentCategory, Laboratory
            
            # 检查是否有足够的测试数据
            if User.objects.count() < 3:
                self.log_fix('test_data', 'INFO', '用户数据较少，建议运行 create_test_data.py 创建测试数据')
            
            if Equipment.objects.count() < 5:
                self.log_fix('test_data', 'INFO', '设备数据较少，建议添加更多测试设备')
            
            if Laboratory.objects.count() < 3:
                self.log_fix('test_data', 'INFO', '实验室数据较少，建议添加更多实验室')
            
            self.log_fix('test_data_check', 'SUCCESS', '测试数据检查完成')
            
        except Exception as e:
            self.log_fix('test_data_check', 'FAILED', f'测试数据检查失败: {str(e)}')
    
    def optimize_system_performance(self):
        """系统性能优化建议"""
        print("🔧 系统性能优化建议...")
        
        suggestions = [
            "建议定期清理过期的预约记录",
            "建议为常用查询添加数据库索引",
            "建议启用Django的缓存机制",
            "建议定期备份数据库",
            "建议监控系统日志文件大小"
        ]
        
        for suggestion in suggestions:
            self.log_fix('performance_optimization', 'INFO', suggestion)
    
    def run_all_fixes(self):
        """执行所有修复"""
        print("🚀 开始执行系统修复...")
        print(f"修复开始时间: {datetime.now()}")
        print("=" * 60)
        
        # 执行各种修复
        self.fix_database_tables()
        self.setup_basic_approval_workflow()
        self.verify_system_health()
        self.create_test_data_if_needed()
        self.optimize_system_performance()
        
        # 生成修复报告
        self.generate_fix_report()
    
    def generate_fix_report(self):
        """生成修复报告"""
        print("\n" + "=" * 60)
        print("📋 修复执行报告")
        print("=" * 60)
        
        total_fixes = len(self.fixes_applied) + len(self.fixes_failed)
        success_count = len(self.fixes_applied)
        
        print(f"总修复项目: {total_fixes}")
        print(f"成功修复: {success_count}")
        print(f"修复失败: {len(self.fixes_failed)}")
        
        if self.fixes_applied:
            print("\n✅ 成功修复的项目:")
            for fix in self.fixes_applied:
                print(f"  • {fix['name']}: {fix['message']}")
        
        if self.fixes_failed:
            print("\n❌ 修复失败的项目:")
            for fix in self.fixes_failed:
                print(f"  • {fix['name']}: {fix['message']}")
        
        print("\n🎯 后续建议:")
        print("1. 重新运行 system_comprehensive_test.py 验证修复效果")
        print("2. 检查系统日志确保没有新的错误")
        print("3. 定期运行测试脚本监控系统健康状态")
        print("4. 考虑设置自动化监控和报警机制")

if __name__ == '__main__':
    fixer = QuickFixManager()
    fixer.run_all_fixes()