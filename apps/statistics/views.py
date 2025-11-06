# 统计报表视图
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.db.models import Count, Sum, Avg, Q
from django.utils import timezone
from datetime import datetime, timedelta
from apps.authentication.permissions import IsLabAdminOrSysAdmin, RoleBasedPermission
from apps.equipment.models import Equipment
from apps.booking.models import BookingRequest, BookingUsage
from apps.maintenance.models import RepairRequest
from .models import UsageStatistics, UserStatistics

@api_view(['GET'])
@permission_classes([RoleBasedPermission])
def dashboard_overview(request):
    """仪表盘概览"""
    now = timezone.now()
    today = now.date()
    this_month = today.replace(day=1)
    
    # 基础统计
    stats = {
        'equipment_total': Equipment.objects.count(),
        'equipment_available': Equipment.objects.filter(status='AVAILABLE').count(),
        'equipment_occupied': Equipment.objects.filter(status='OCCUPIED').count(),
        'equipment_maintenance': Equipment.objects.filter(status='MAINTENANCE').count(),
        
        'bookings_today': BookingRequest.objects.filter(created_at__date=today).count(),
        'bookings_this_month': BookingRequest.objects.filter(created_at__gte=this_month).count(),
        'bookings_pending': BookingRequest.objects.filter(status='PENDING').count(),
        'bookings_approved': BookingRequest.objects.filter(status='APPROVED').count(),
        
        'repairs_pending': RepairRequest.objects.filter(status='PENDING').count(),
        'repairs_in_progress': RepairRequest.objects.filter(status='IN_PROGRESS').count(),
    }
    
    # 当前使用中的设备
    current_usage = BookingRequest.objects.filter(
        status='APPROVED',
        start_time__lte=now,
        end_time__gte=now
    ).select_related('equipment', 'user')[:10]
    
    stats['current_usage'] = [{
        'equipment_name': booking.equipment.name if booking.equipment else booking.laboratory.name,
        'user_name': booking.user.real_name,
        'end_time': booking.end_time
    } for booking in current_usage]
    
    # 最近的预约
    recent_bookings = BookingRequest.objects.filter(
        created_at__gte=now - timedelta(hours=24)
    ).select_related('user', 'equipment', 'laboratory').order_by('-created_at')[:10]
    
    stats['recent_bookings'] = [{
        'booking_id': booking.booking_id,
        'user_name': booking.user.real_name,
        'equipment_name': booking.equipment.name if booking.equipment else booking.laboratory.name,
        'status': booking.get_status_display(),
        'created_at': booking.created_at
    } for booking in recent_bookings]
    
    return Response(stats)

@api_view(['GET'])
@permission_classes([IsLabAdminOrSysAdmin])
def equipment_utilization(request):
    """设备利用率统计"""
    # 获取时间范围参数
    days = int(request.GET.get('days', 30))
    start_date = timezone.now().date() - timedelta(days=days)
    
    # 计算每个设备的利用率
    equipment_stats = []
    for equipment in Equipment.objects.all():
        # 总预约时长
        total_bookings = BookingRequest.objects.filter(
            equipment=equipment,
            status__in=['APPROVED', 'COMPLETED'],
            start_time__date__gte=start_date
        )
        
        total_hours = 0
        for booking in total_bookings:
            duration = (booking.end_time - booking.start_time).total_seconds() / 3600
            total_hours += duration
        
        # 可用时长（假设每天8小时工作时间）
        available_hours = days * 8
        utilization_rate = (total_hours / available_hours * 100) if available_hours > 0 else 0
        
        equipment_stats.append({
            'equipment_id': equipment.id,
            'equipment_name': equipment.name,
            'category': equipment.category.name,
            'laboratory': equipment.laboratory.name,
            'total_bookings': total_bookings.count(),
            'total_hours': round(total_hours, 2),
            'utilization_rate': round(utilization_rate, 2),
            'status': equipment.get_status_display()
        })
    
    # 按利用率排序
    equipment_stats.sort(key=lambda x: x['utilization_rate'], reverse=True)
    
    return Response({
        'period_days': days,
        'equipment_stats': equipment_stats
    })

@api_view(['GET'])
@permission_classes([IsLabAdminOrSysAdmin])
def booking_trends(request):
    """预约趋势统计"""
    # 获取最近30天的预约趋势
    days = 30
    end_date = timezone.now().date()
    start_date = end_date - timedelta(days=days)
    
    daily_stats = []
    current_date = start_date
    
    while current_date <= end_date:
        day_bookings = BookingRequest.objects.filter(created_at__date=current_date)
        
        daily_stats.append({
            'date': current_date,
            'total_bookings': day_bookings.count(),
            'approved_bookings': day_bookings.filter(status='APPROVED').count(),
            'rejected_bookings': day_bookings.filter(status='REJECTED').count(),
            'pending_bookings': day_bookings.filter(status='PENDING').count()
        })
        
        current_date += timedelta(days=1)
    
    # 按小时统计（最近7天）
    hourly_stats = []
    week_start = timezone.now() - timedelta(days=7)
    
    for hour in range(24):
        hour_bookings = BookingRequest.objects.filter(
            created_at__gte=week_start,
            created_at__hour=hour
        ).count()
        
        hourly_stats.append({
            'hour': hour,
            'bookings': hour_bookings
        })
    
    return Response({
        'daily_trends': daily_stats,
        'hourly_distribution': hourly_stats
    })

@api_view(['GET'])
@permission_classes([IsLabAdminOrSysAdmin])
def user_activity_report(request):
    """用户活动报告"""
    # 最活跃用户
    active_users = BookingRequest.objects.values('user__real_name', 'user__student_id').annotate(
        booking_count=Count('id'),
        completed_count=Count('id', filter=Q(status='COMPLETED'))
    ).order_by('-booking_count')[:20]
    
    # 按院系统计
    department_stats = BookingRequest.objects.values('user__department').annotate(
        booking_count=Count('id'),
        user_count=Count('user', distinct=True)
    ).order_by('-booking_count')
    
    # 按角色统计
    role_stats = BookingRequest.objects.values('user__role').annotate(
        booking_count=Count('id')
    )
    
    return Response({
        'active_users': list(active_users),
        'department_stats': list(department_stats),
        'role_stats': list(role_stats)
    })

@api_view(['GET'])
@permission_classes([IsLabAdminOrSysAdmin])
def export_usage_report(request):
    """导出使用记录"""
    # 获取查询参数
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    equipment_id = request.GET.get('equipment_id')
    user_id = request.GET.get('user_id')
    
    # 构建查询
    queryset = BookingUsage.objects.select_related(
        'booking__user', 'booking__equipment', 'booking__laboratory'
    ).filter(is_completed=True)
    
    if start_date:
        queryset = queryset.filter(actual_start_time__date__gte=start_date)
    if end_date:
        queryset = queryset.filter(actual_end_time__date__lte=end_date)
    if equipment_id:
        queryset = queryset.filter(booking__equipment_id=equipment_id)
    if user_id:
        queryset = queryset.filter(booking__user_id=user_id)
    
    # 生成报告数据
    usage_records = []
    for usage in queryset.order_by('-actual_start_time'):
        booking = usage.booking
        duration = 0
        if usage.actual_start_time and usage.actual_end_time:
            duration = (usage.actual_end_time - usage.actual_start_time).total_seconds() / 3600
        
        usage_records.append({
            'booking_id': booking.booking_id,
            'user_name': booking.user.real_name,
            'student_id': booking.user.student_id,
            'department': booking.user.department,
            'equipment_name': booking.equipment.name if booking.equipment else booking.laboratory.name,
            'project_name': booking.project_name,
            'start_time': usage.actual_start_time,
            'end_time': usage.actual_end_time,
            'duration_hours': round(duration, 2),
            'usage_status': usage.get_usage_status_display(),
            'usage_notes': usage.usage_notes
        })
    
    return Response({
        'total_records': len(usage_records),
        'usage_records': usage_records
    })

@api_view(['GET'])
@permission_classes([IsLabAdminOrSysAdmin])
def maintenance_report(request):
    """维护报告"""
    # 维护统计
    repair_stats = {
        'total_repairs': RepairRequest.objects.count(),
        'pending_repairs': RepairRequest.objects.filter(status='PENDING').count(),
        'in_progress_repairs': RepairRequest.objects.filter(status='IN_PROGRESS').count(),
        'completed_repairs': RepairRequest.objects.filter(status='COMPLETED').count(),
    }
    
    # 按设备分类统计故障
    category_faults = RepairRequest.objects.values(
        'equipment__category__name'
    ).annotate(
        fault_count=Count('id')
    ).order_by('-fault_count')
    
    # 维护成本统计
    cost_stats = RepairRequest.objects.filter(
        status='COMPLETED',
        repair_cost__gt=0
    ).aggregate(
        total_cost=Sum('repair_cost'),
        avg_cost=Avg('repair_cost'),
        max_cost=Sum('repair_cost')
    )
    
    # 最近的维护记录
    recent_repairs = RepairRequest.objects.select_related(
        'equipment', 'reporter', 'assigned_to'
    ).order_by('-created_at')[:20]
    
    recent_repair_list = [{
        'equipment_name': repair.equipment.name,
        'fault_description': repair.fault_description[:100],
        'priority': repair.get_priority_display(),
        'status': repair.get_status_display(),
        'reporter': repair.reporter.real_name,
        'created_at': repair.created_at,
        'repair_cost': repair.repair_cost
    } for repair in recent_repairs]
    
    return Response({
        'repair_stats': repair_stats,
        'category_faults': list(category_faults),
        'cost_stats': cost_stats,
        'recent_repairs': recent_repair_list
    })