"""
数据监控API
提供数据质量检查、同步状态监控等功能
"""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Count, Q, Avg, Sum
from django.utils import timezone
from datetime import timedelta
import json

from .models import RepairRequest
from apps.equipment.models import Equipment
from django.contrib.auth import get_user_model

User = get_user_model()

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def check_data_quality(request):
    """检查数据质量"""
    try:
        # 1. 检查报修数据质量
        total_repairs = RepairRequest.objects.count()
        
        # 检查必填字段完整性
        missing_description = RepairRequest.objects.filter(
            Q(fault_description='') | Q(fault_description__isnull=True)
        ).count()
        missing_equipment = RepairRequest.objects.filter(equipment__isnull=True).count()
        missing_reporter = RepairRequest.objects.filter(reporter__isnull=True).count()
        
        # 检查测试数据比例
        test_repairs = RepairRequest.objects.filter(
            reporter__username__icontains='test'
        ).count()
        
        # 检查长期未处理的报修
        old_pending = RepairRequest.objects.filter(
            status='PENDING',
            created_at__lt=timezone.now() - timedelta(days=14)
        ).count()
        
        # 计算质量分数
        completeness_score = 0
        if total_repairs > 0:
            completeness_score = (total_repairs - missing_description - missing_equipment - missing_reporter) / total_repairs * 100
        
        timeliness_score = 0
        if total_repairs > 0:
            timeliness_score = (total_repairs - old_pending) / total_repairs * 100
        
        repair_quality_score = completeness_score * 0.8 + timeliness_score * 0.2
        
        # 2. 检查设备数据质量
        total_equipment = Equipment.objects.count()
        
        missing_name = Equipment.objects.filter(Q(name='') | Q(name__isnull=True)).count()
        missing_model = Equipment.objects.filter(Q(model='') | Q(model__isnull=True)).count()
        missing_category = Equipment.objects.filter(category__isnull=True).count()
        missing_laboratory = Equipment.objects.filter(laboratory__isnull=True).count()
        
        test_equipment = Equipment.objects.filter(
            Q(name__icontains='测试') | Q(name__icontains='test')
        ).count()
        
        equipment_completeness_score = 0
        if total_equipment > 0:
            equipment_completeness_score = (total_equipment - missing_name - missing_model - missing_category - missing_laboratory) / total_equipment * 100
        
        # 3. 检查数据一致性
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
        
        # 综合质量分数
        overall_quality_score = (repair_quality_score + equipment_completeness_score) / 2
        
        return Response({
            'overall_quality_score': round(overall_quality_score, 1),
            'repair_data': {
                'total_count': total_repairs,
                'quality_score': round(repair_quality_score, 1),
                'completeness_score': round(completeness_score, 1),
                'timeliness_score': round(timeliness_score, 1),
                'test_data_ratio': test_repairs / total_repairs if total_repairs > 0 else 0,
                'issues': {
                    'missing_description': missing_description,
                    'missing_equipment': missing_equipment,
                    'missing_reporter': missing_reporter,
                    'old_pending': old_pending
                }
            },
            'equipment_data': {
                'total_count': total_equipment,
                'quality_score': round(equipment_completeness_score, 1),
                'test_data_ratio': test_equipment / total_equipment if total_equipment > 0 else 0,
                'issues': {
                    'missing_name': missing_name,
                    'missing_model': missing_model,
                    'missing_category': missing_category,
                    'missing_laboratory': missing_laboratory
                }
            },
            'consistency': {
                'inconsistency_count': len(inconsistencies),
                'inconsistencies': inconsistencies
            }
        })
        
    except Exception as e:
        return Response(
            {'error': f'检查数据质量失败: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def check_sync_status(request):
    """检查数据同步状态"""
    try:
        # 检查数据新鲜度
        latest_repair = RepairRequest.objects.order_by('-created_at').first()
        days_since_last_repair = 0
        if latest_repair:
            days_since_last_repair = (timezone.now() - latest_repair.created_at).days
        
        # 确定同步状态
        sync_health = 'healthy'
        sync_description = '数据同步正常'
        
        if days_since_last_repair > 30:
            sync_health = 'warning'
            sync_description = f'最新报修记录已有 {days_since_last_repair} 天，数据可能不够新鲜'
        elif days_since_last_repair > 60:
            sync_health = 'error'
            sync_description = f'数据严重过期，最新记录已有 {days_since_last_repair} 天'
        
        # 检查测试数据比例
        total_repairs = RepairRequest.objects.count()
        test_repairs = RepairRequest.objects.filter(
            reporter__username__icontains='test'
        ).count()
        
        if total_repairs > 0 and test_repairs / total_repairs > 0.5:
            sync_health = 'warning'
            sync_description = '系统中测试数据比例过高，建议清理并导入真实数据'
        
        return Response({
            'sync_health': sync_health,
            'sync_description': sync_description,
            'last_sync_time': None,  # 实际项目中从配置或日志中获取
            'data_freshness': {
                'latest_repair_date': latest_repair.created_at if latest_repair else None,
                'days_since_last_repair': days_since_last_repair
            },
            'data_sources': {
                'external_maintenance_system': 'disconnected',
                'equipment_management_system': 'disconnected',
                'user_directory': 'connected'
            },
            'test_data_ratio': test_repairs / total_repairs if total_repairs > 0 else 0
        })
        
    except Exception as e:
        return Response(
            {'error': f'检查同步状态失败: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def detect_anomalies(request):
    """检测数据异常"""
    try:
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
        
        return Response({
            'anomaly_count': len(anomalies),
            'anomalies': anomalies
        })
        
    except Exception as e:
        return Response(
            {'error': f'检测异常失败: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def generate_recommendations(request):
    """生成改进建议"""
    try:
        recommendations = []
        
        # 获取数据质量信息
        quality_response = check_data_quality(request)
        if quality_response.status_code == 200:
            quality_data = quality_response.data
            
            # 基于数据质量生成建议
            overall_score = quality_data['overall_quality_score']
            if overall_score < 80:
                recommendations.append({
                    'category': 'data_quality',
                    'priority': 'high',
                    'title': '提升数据质量',
                    'description': f'整体数据质量分数为 {overall_score}，建议完善缺失字段和清理异常数据'
                })
            
            # 基于测试数据比例生成建议
            test_repair_ratio = quality_data['repair_data']['test_data_ratio']
            if test_repair_ratio > 0.5:
                recommendations.append({
                    'category': 'data_cleanup',
                    'priority': 'high',
                    'title': '清理测试数据',
                    'description': f'测试数据占比 {test_repair_ratio:.1%}，建议清理测试数据并导入真实数据'
                })
        
        # 获取同步状态信息
        sync_response = check_sync_status(request)
        if sync_response.status_code == 200:
            sync_data = sync_response.data
            
            if sync_data['sync_health'] != 'healthy':
                recommendations.append({
                    'category': 'data_sync',
                    'priority': 'medium',
                    'title': '建立数据同步机制',
                    'description': '当前缺乏自动数据同步，建议建立与外部系统的数据同步机制'
                })
        
        # 基于异常检测生成建议
        anomaly_response = detect_anomalies(request)
        if anomaly_response.status_code == 200:
            anomaly_data = anomaly_response.data
            
            for anomaly in anomaly_data['anomalies']:
                if anomaly['severity'] == 'high':
                    recommendations.append({
                        'category': 'anomaly_fix',
                        'priority': 'high',
                        'title': f'处理{anomaly["type"]}异常',
                        'description': anomaly['recommendation']
                    })
        
        return Response({
            'recommendation_count': len(recommendations),
            'recommendations': recommendations
        })
        
    except Exception as e:
        return Response(
            {'error': f'生成建议失败: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def data_monitor_report(request):
    """生成完整的数据监控报告"""
    try:
        # 获取所有监控数据
        quality_response = check_data_quality(request)
        sync_response = check_sync_status(request)
        anomaly_response = detect_anomalies(request)
        recommendation_response = generate_recommendations(request)
        
        report = {
            'timestamp': timezone.now().isoformat(),
            'data_quality': quality_response.data if quality_response.status_code == 200 else {},
            'sync_status': sync_response.data if sync_response.status_code == 200 else {},
            'anomalies': anomaly_response.data if anomaly_response.status_code == 200 else {},
            'recommendations': recommendation_response.data if recommendation_response.status_code == 200 else {}
        }
        
        return Response(report)
        
    except Exception as e:
        return Response(
            {'error': f'生成监控报告失败: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )