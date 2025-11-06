# 管理后台自定义视图
from django.http import JsonResponse
from django.contrib.admin.views.decorators import staff_member_required
from django.utils import timezone
from django.db.models import Count, Q
from datetime import date, timedelta

from apps.authentication.models import User
from apps.equipment.models import Equipment
from apps.booking.models import BookingRequest
from apps.maintenance.models import RepairRequest

@staff_member_required
def dashboard_stats(request):
    """管理后台首页统计数据API"""
    try:
        # 设备统计
        equipment_count = Equipment.objects.count()
        
        # 今日预约统计
        today = date.today()
        today_bookings = BookingRequest.objects.filter(
            start_time__date=today
        ).count()
        
        # 待维修设备统计
        pending_repairs = RepairRequest.objects.filter(
            status='PENDING'
        ).count()
        
        # 用户统计
        user_count = User.objects.count()
        
        # 额外统计数据
        active_equipment = Equipment.objects.filter(status='AVAILABLE').count()
        pending_bookings = BookingRequest.objects.filter(status='PENDING').count()
        in_progress_repairs = RepairRequest.objects.filter(status='IN_PROGRESS').count()
        
        return JsonResponse({
            'equipment_count': equipment_count,
            'today_bookings': today_bookings,
            'pending_repairs': pending_repairs,
            'user_count': user_count,
            'active_equipment': active_equipment,
            'pending_bookings': pending_bookings,
            'in_progress_repairs': in_progress_repairs,
            'status': 'success'
        })
        
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': str(e)
        }, status=500)