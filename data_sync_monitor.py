#!/usr/bin/env python3
"""
数据同步监控系统
监控数据质量、同步状态和异常情况
"""
import os
import sys
import django
import json
from datetime import datetime, timedelta
from collections import defaultdict

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lab_system.settings')
django.setup()

from apps.maintenance.models import RepairRequest
from apps.equipment.models import Equipment, Laboratory, EquipmentCategory
from django.contrib.auth import get_user_model
from django.db.models import Count, Avg, Sum, Q
from django.utils import timezone

User = get_user_model()

class DataSyncMonitor:
    """数据同步监控器"""
    
    def __init__(self):
        self.report = {
            'timestamp': datetime.now().isoformat(),
            'data_quality': {},
            'sync_status': {},
            'anomalies': [],
            'recommendations': []
        }
    
    def check_data_quality(self):
        """检查数据质量"""
        print("🔍 检查数据质量...")
        
        quality_report = {}
        
        # 1. 检查设备数据完整性
        equipment_stats = self._check_equipment_quality()
        quality_report['equipment'] = equipment_stats
        
        # 2. 检查报修数据完整性
        repair_stats = self._check_repair_quality()
        quality_report['repair_requests'] = repair_stats
        
        # 3. 检查用户数据
        user_stats = self._check_user_quality()
        quality_report['users'] = user_stats
        
        # 4. 检查关联数据一致性
        consistency_stats = self._check_data_consistency()
        quality_report['consistency'] = consistency_stats
        
        self.report['data_quality'] = quality_report
        return quality_report
    
    def _check_equipment_quality(self):
        """检查设备数据质量"""
        total_equipment = Equipment.objects.count()
        
        # 检查必填字段完整性
        missing_name = Equipment.objects.filter(Q(name='') | Q(name__isnull=True)).count()
        missing_model = Equipment.objects.filter(Q(model='') | Q(model__isnull=True)).count()
        missing_category = Equipment.objects.filter(category__isnull=True).count()
        missing_laboratory = Equipment.objects.filter(laboratory__isnull=True).count()
        
        # 检查数据异常
        duplicate_names = Equipment.objects.values('name').annotate(
            count=Count('name')
        ).filter(count__gt=1).count()
        
        # 检查测试数据比例
        test_equipment = Equipment.objects.filter(
            Q(name__icontains='测试') | Q(name__icontains='test')
        ).count()
        
        return {
            'total_count': total_equipment,
            'completeness': {
                'missing_name': missing_name,
                'missing_model': missing_model,
                'missing_category': missing_category,
                'missing_laboratory': missing_laboratory
            },
            'anomalies': {
                'duplicate_names': duplicate_names
            },
            'test_data_ratio': test_equipment / total_equipment if total_equipment > 0 else 0,
            'quality_score': self._calculate_equipment_quality_score(total_equipment, missing_name, missing_model, missing_category, missing_laboratory, duplicate_names)
        }
    
    def _check_repair_quality(self):
        """检查报修数据质量"""
        total_repairs = RepairRequest.objects.count()
        
        # 检查必填字段完整性
        missing_description = RepairRequest.objects.filter(
            Q(fault_description='') | Q(fault_description__isnull=True)
        ).count()
        missing_equipment = RepairRequest.objects.filter(equipment__isnull=True).count()
        missing_reporter = RepairRequest.objects.filter(reporter__isnull=True).count()
        
        # 检查状态分布
        status_distribution = RepairRequest.objects.values('status').annotate(
            count=Count('status')
        )
        
        # 检查优先级分布
        priority_distribution = RepairRequest.objects.values('priority').annotate(
            count=Count('priority')
        )
        
        # 检查处理时间异常
        long_pending = RepairRequest.objects.filter(
            status='PENDING',
            created_at__lt=timezone.now() - timedelta(days=7)
        ).count()
        
        # 检查测试数据比例
        test_repairs = RepairRequest.objects.filter(
            reporter__username__icontains='test'
        ).count()
        
        return {
            'total_count': total_repairs,
            'completeness': {
                'missing_description': missing_description,
                'missing_equipment': missing_equipment,
                'missing_reporter': missing_reporter
            },
            'distributions': {
                'status': list(status_distribution),
                'priority': list(priority_distribution)
            },
            'anomalies': {
                'long_pending': long_pending
            },
            'test_data_ratio': test_repairs / total_repairs if total_repairs > 0 else 0,
            'quality_score': self._calculate_repair_quality_score(total_repairs, missing_description, missing_equipment, missing_reporter, long_pending)
        }
    
    def _check_user_quality(self):
        """检查用户数据质量"""
        total_users = User.objects.count()
        
        # 检查测试用户
        test_users = User.objects.filter(username__icontains='test').count()
        
        # 检查活跃用户
        active_users = User.objects.filter(is_active=True).count()
        
        # 检查用户角色分布
        role_distribution = User.objects.values('role').annotate(
            count=Count('role')
        ) if hasattr(User, 'role') else []
        
        return {
            'total_count': total_users,
            'active_count': active_users,
            'test_user_ratio': test_users / total_users if total_users > 0 else 0,
            'role_distribution': list(role_distribution)
        }
    
    def _check_data_consistency(self):
        """检查数据一致性"""
        inconsistencies = []
        
        # 检查设备状态与报修记录的一致性
        maintenance_equipment = Equipment.objects.filter(status='MAINTENANCE')
        for equipment in maintenance_equipment:
            active_repairs = RepairRequest.objects.filter(
                equipment=equipment,
                status__in=['PENDING', 'IN_PROGRESS']
            ).count()
            if active_repairs == 0:
                inconsistencies.append({
                    'type': 'equipment_status_mismatch',
                    'description': f'设备 {equipment.name} 状态为维修中，但无活跃报修记录'
                })
        
        # 检查已完成报修但设备仍在维修状态
        completed_repairs = RepairRequest.objects.filter(status='COMPLETED')
        for repair in completed_repairs:
            if repair.equipment.status == 'MAINTENANCE':
                other_active_repairs = RepairRequest.objects.filter(
                    equipment=repair.equipment,
                    status__in=['PENDING', 'IN_PROGRESS']
                ).exclude(id=repair.id).count()
                if other_active_repairs == 0:
                    inconsistencies.append({
                        'type': 'repair_status_mismatch',
                        'description': f'报修 {repair.id} 已完成，但设备 {repair.equipment.name} 仍为维修状态'
                    })
        
        return {
            'inconsistency_count': len(inconsistencies),
            'inconsistencies': inconsistencies
        }
    
    def _calculate_equipment_quality_score(self, total, missing_name, missing_model, missing_category, missing_laboratory, duplicates):
        """计算设备数据质量分数"""
        if total == 0:
            return 0
        
        completeness_score = (total - missing_name - missing_model - missing_category - missing_laboratory) / total * 100
        uniqueness_score = (total - duplicates) / total * 100
        
        return (completeness_score * 0.7 + uniqueness_score * 0.3)
    
    def _calculate_repair_quality_score(self, total, missing_description, missing_equipment, missing_reporter, long_pending):
        """计算报修数据质量分数"""
        if total == 0:
            return 0
        
        completeness_score = (total - missing_description - missing_equipment - missing_reporter) / total * 100
        timeliness_score = (total - long_pending) / total * 100
        
        return (completeness_score * 0.8 + timeliness_score * 0.2)
    
    def check_sync_status(self):
        """检查同步状态"""
        print("🔄 检查同步状态...")
        
        sync_status = {
            'last_sync_time': None,  # 实际项目中从配置或日志中获取
            'sync_frequency': 'manual',  # 同步频率
            'data_sources': {
                'external_maintenance_system': 'disconnected',
                'equipment_management_system': 'disconnected',
                'user_directory': 'connected'
            },
            'sync_health': 'warning'  # healthy, warning, error
        }
        
        # 检查数据新鲜度
        latest_repair = RepairRequest.objects.order_by('-created_at').first()
        if latest_repair:
            days_since_last_repair = (timezone.now() - latest_repair.created_at).days
            if days_since_last_repair > 30:
                sync_status['sync_health'] = 'warning'
                self.report['anomalies'].append({
                    'type': 'data_staleness',
                    'description': f'最新报修记录已有 {days_since_last_repair} 天，数据可能不够新鲜'
                })
        
        self.report['sync_status'] = sync_status
        return sync_status
    
    def detect_anomalies(self):
        """检测数据异常"""
        print("🚨 检测数据异常...")
        
        anomalies = []
        
        # 1. 检测异常高的报修频率
        recent_repairs = RepairRequest.objects.filter(
            created_at__gte=timezone.now() - timedelta(days=7)
        ).count()
        
        if recent_repairs > 20:  # 阈值可配置
            anomalies.append({
                'type': 'high_repair_frequency',
                'severity': 'warning',
                'description': f'最近7天报修数量异常高: {recent_repairs} 条',
                'recommendation': '检查是否有设备批量故障或数据录入错误'
            })
        
        # 2. 检测长期未处理的报修
        old_pending = RepairRequest.objects.filter(
            status='PENDING',
            created_at__lt=timezone.now() - timedelta(days=14)
        )
        
        if old_pending.exists():
            anomalies.append({
                'type': 'overdue_repairs',
                'severity': 'high',
                'description': f'有 {old_pending.count()} 条报修超过14天未处理',
                'recommendation': '及时分配维修人员处理积压的报修请求'
            })
        
        # 3. 检测设备故障率异常
        equipment_failure_rates = {}
        for equipment in Equipment.objects.all():
            repair_count = RepairRequest.objects.filter(equipment=equipment).count()
            if repair_count > 5:  # 阈值可配置
                equipment_failure_rates[equipment.name] = repair_count
        
        if equipment_failure_rates:
            anomalies.append({
                'type': 'high_failure_rate_equipment',
                'severity': 'warning',
                'description': f'发现 {len(equipment_failure_rates)} 台设备故障率异常高',
                'details': equipment_failure_rates,
                'recommendation': '考虑对高故障率设备进行预防性维护或更换'
            })
        
        # 4. 检测维修成本异常
        high_cost_repairs = RepairRequest.objects.filter(
            repair_cost__gt=1000,  # 阈值可配置
            status='COMPLETED'
        )
        
        if high_cost_repairs.exists():
            total_high_cost = high_cost_repairs.aggregate(Sum('repair_cost'))['repair_cost__sum']
            anomalies.append({
                'type': 'high_repair_costs',
                'severity': 'warning',
                'description': f'发现 {high_cost_repairs.count()} 条高成本维修，总计 ¥{total_high_cost}',
                'recommendation': '审查高成本维修的合理性，考虑设备更换策略'
            })
        
        self.report['anomalies'].extend(anomalies)
        return anomalies
    
    def generate_recommendations(self):
        """生成改进建议"""
        print("💡 生成改进建议...")
        
        recommendations = []
        
        # 基于数据质量生成建议
        equipment_quality = self.report['data_quality']['equipment']['quality_score']
        if equipment_quality < 80:
            recommendations.append({
                'category': 'data_quality',
                'priority': 'high',
                'title': '提升设备数据质量',
                'description': f'设备数据质量分数为 {equipment_quality:.1f}，建议完善缺失字段和清理重复数据'
            })
        
        repair_quality = self.report['data_quality']['repair_requests']['quality_score']
        if repair_quality < 80:
            recommendations.append({
                'category': 'data_quality',
                'priority': 'high',
                'title': '提升报修数据质量',
                'description': f'报修数据质量分数为 {repair_quality:.1f}，建议完善故障描述和及时处理积压报修'
            })
        
        # 基于测试数据比例生成建议
        test_repair_ratio = self.report['data_quality']['repair_requests']['test_data_ratio']
        if test_repair_ratio > 0.5:
            recommendations.append({
                'category': 'data_cleanup',
                'priority': 'high',
                'title': '清理测试数据',
                'description': f'测试数据占比 {test_repair_ratio:.1%}，建议清理测试数据并导入真实数据'
            })
        
        # 基于同步状态生成建议
        if self.report['sync_status']['sync_health'] != 'healthy':
            recommendations.append({
                'category': 'data_sync',
                'priority': 'medium',
                'title': '建立数据同步机制',
                'description': '当前缺乏自动数据同步，建议建立与外部系统的数据同步机制'
            })
        
        self.report['recommendations'] = recommendations
        return recommendations
    
    def generate_report(self):
        """生成完整的监控报告"""
        print("\n📊 生成数据监控报告...")
        print("=" * 60)
        
        # 执行所有检查
        self.check_data_quality()
        self.check_sync_status()
        self.detect_anomalies()
        self.generate_recommendations()
        
        # 打印报告摘要
        print(f"\n📈 数据质量评估:")
        print(f"  设备数据质量分数: {self.report['data_quality']['equipment']['quality_score']:.1f}/100")
        print(f"  报修数据质量分数: {self.report['data_quality']['repair_requests']['quality_score']:.1f}/100")
        
        print(f"\n🔄 同步状态: {self.report['sync_status']['sync_health'].upper()}")
        
        print(f"\n🚨 发现异常: {len(self.report['anomalies'])} 项")
        for anomaly in self.report['anomalies']:
            print(f"  - {anomaly['description']}")
        
        print(f"\n💡 改进建议: {len(self.report['recommendations'])} 项")
        for rec in self.report['recommendations']:
            print(f"  - [{rec['priority'].upper()}] {rec['title']}")
        
        # 保存详细报告
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = f"data_monitor_report_{timestamp}.json"
        
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(self.report, f, ensure_ascii=False, indent=2, default=str)
        
        print(f"\n📄 详细报告已保存: {report_file}")
        print("=" * 60)
        
        return self.report

def main():
    """主函数"""
    monitor = DataSyncMonitor()
    monitor.generate_report()

if __name__ == '__main__':
    main()