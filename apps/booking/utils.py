# 预约工具函数
from django.utils import timezone
from .models import AutoApprovalRule
from apps.system_admin.models import SystemLog

def check_auto_approval(booking):
    """检查是否符合自动审批条件"""
    if not booking.equipment:
        return False  # 实验室预约不自动审批
    
    # 获取适用的自动审批规则
    rules = AutoApprovalRule.objects.filter(
        is_active=True,
        equipment_category=booking.equipment.category
    )
    
    for rule in rules:
        if _check_rule_conditions(booking, rule):
            return True
    
    return False

def _check_rule_conditions(booking, rule):
    """检查单个规则条件"""
    # 检查时间段
    if rule.time_range_start and rule.time_range_end:
        booking_start_time = booking.start_time.time()
        if not (rule.time_range_start <= booking_start_time <= rule.time_range_end):
            return False
    
    # 检查预约时长
    duration_hours = (booking.end_time - booking.start_time).total_seconds() / 3600
    if duration_hours > rule.max_duration_hours:
        return False
    
    # 检查用户评分
    user_score = getattr(booking.user.profile, 'score', 100)
    if user_score < rule.user_score_threshold:
        return False
    
    return True

def check_laboratory_capacity(laboratory, start_time, end_time, participant_count):
    """检查实验室容量是否充足"""
    from .models import BookingRequest

    # 查找同时间段的预约
    overlapping_bookings = BookingRequest.objects.filter(
        laboratory=laboratory,
        status__in=['APPROVED', 'PENDING'],
        start_time__lt=end_time,
        end_time__gt=start_time
    ).select_related().prefetch_related('usage')

    # 计算已预约的总人数，但排除已完成的预约
    total_participants = 0
    for booking in overlapping_bookings:
        # 检查预约是否已经完成使用（包括提前归还）
        is_booking_finished = False
        if hasattr(booking, 'usage') and booking.usage:
            # 如果使用记录存在且已完成，则该预约不再占用实验室
            if booking.usage.is_completed:
                is_booking_finished = True
            # 如果是提前归还，也认为已完成
            elif booking.usage.is_early_return:
                is_booking_finished = True

        # 如果预约未完成，则计入总人数
        if not is_booking_finished:
            total_participants += booking.participant_count

    # 检查是否超过容量
    return (total_participants + participant_count) <= laboratory.capacity

def send_booking_notification(booking):
    """发送预约通知"""
    # 这里可以集成邮件或短信通知
    # 暂时只记录日志
    SystemLog.objects.create(
        user=booking.user,
        action='BOOKING_NOTIFICATION',
        description=f'预约通知已发送: {booking.booking_id}',
        target_model='BookingRequest',
        target_id=str(booking.id)
    )

def send_cancellation_notification(booking, cancelled_by, reason=''):
    """发送取消预约通知"""
    from apps.system_admin.models import SystemMessage
    from apps.authentication.models import User
    
    # 确定通知对象
    recipients = []
    
    # 如果是管理员取消，通知预约用户
    if cancelled_by != booking.user:
        recipients.append(booking.user)
    
    # 通知指导教师
    if booking.supervisor and booking.supervisor != cancelled_by:
        recipients.append(booking.supervisor)
    
    # 通知实验室管理员
    if booking.laboratory and booking.laboratory.manager and booking.laboratory.manager != cancelled_by:
        recipients.append(booking.laboratory.manager)
    elif booking.equipment and booking.equipment.laboratory and booking.equipment.laboratory.manager and booking.equipment.laboratory.manager != cancelled_by:
        recipients.append(booking.equipment.laboratory.manager)
    
    # 去重
    recipients = list(set(recipients))
    
    # 构建通知内容
    target_name = booking.equipment.name if booking.equipment else booking.laboratory.name
    canceller_name = cancelled_by.real_name
    
    if cancelled_by == booking.user:
        title = f"预约取消通知 - {target_name}"
        content = f"用户 {canceller_name} 取消了预约。\n\n" \
                 f"预约编号：{booking.booking_id}\n" \
                 f"预约时间：{booking.start_time.strftime('%Y-%m-%d %H:%M')} - {booking.end_time.strftime('%H:%M')}\n"
    else:
        title = f"预约被取消通知 - {target_name}"
        content = f"您的预约已被 {canceller_name} 取消。\n\n" \
                 f"预约编号：{booking.booking_id}\n" \
                 f"预约时间：{booking.start_time.strftime('%Y-%m-%d %H:%M')} - {booking.end_time.strftime('%H:%M')}\n"
    
    if reason:
        content += f"取消原因：{reason}\n"
    
    content += f"取消时间：{timezone.now().strftime('%Y-%m-%d %H:%M:%S')}"
    
    # 发送通知
    for recipient in recipients:
        SystemMessage.objects.create(
            recipient=recipient,
            title=title,
            content=content,
            message_type='BOOKING_CANCELLED'
        )
    
    # 记录系统日志
    SystemLog.objects.create(
        user=cancelled_by,
        action='CANCELLATION_NOTIFICATION',
        description=f'取消通知已发送: {booking.booking_id}',
        target_model='BookingRequest',
        target_id=str(booking.id)
    )

def check_booking_timeout():
    """检查预约超时（定时任务）"""
    from .models import BookingRequest, BookingUsage
    
    now = timezone.now()
    
    # 查找超时的预约
    timeout_bookings = BookingRequest.objects.filter(
        status='APPROVED',
        end_time__lt=now
    ).exclude(
        usage__is_completed=True
    )
    
    for booking in timeout_bookings:
        # 创建或更新使用记录
        usage, created = BookingUsage.objects.get_or_create(
            booking=booking,
            defaults={
                'actual_start_time': booking.start_time,
                'actual_end_time': now,
                'usage_status': 'OVERTIME',
                'usage_notes': '系统自动标记为超时',
                'is_completed': True
            }
        )
        
        if not created and not usage.is_completed:
            usage.actual_end_time = now
            usage.usage_status = 'OVERTIME'
            usage.usage_notes += ' (超时)'
            usage.is_completed = True
            usage.save()
        
        # 更新预约状态
        booking.status = 'COMPLETED'
        booking.save()
        
        # 释放设备
        if booking.equipment:
            booking.equipment.status = 'AVAILABLE'
            booking.equipment.save()
        
        # 记录日志
        SystemLog.objects.create(
            user=booking.user,
            action='BOOKING_TIMEOUT',
            description=f'预约超时: {booking.booking_id}',
            target_model='BookingRequest',
            target_id=str(booking.id)
        )

def notify_lab_admins_for_repair(repair_request, feedback=None):
    """通知实验室管理员有新的维修请求"""
    from apps.authentication.models import User
    from apps.maintenance.models import MaintenanceNotification
    
    # 获取实验室管理员
    lab_admins = User.objects.filter(role='LAB_ADMIN')
    
    # 构建通知内容
    equipment_name = repair_request.equipment.name
    reporter_name = repair_request.reporter.real_name
    
    if feedback:
        title = f"用户反馈维修请求: {equipment_name}"
        content = f"用户 {reporter_name} 在归还设备时反馈需要维修。\n\n" \
                 f"设备: {equipment_name}\n" \
                 f"问题描述: {repair_request.fault_description}\n" \
                 f"优先级: {repair_request.get_priority_display()}\n" \
                 f"反馈时间: {feedback.created_at.strftime('%Y-%m-%d %H:%M')}"
    else:
        title = f"新维修请求: {equipment_name}"
        content = f"用户 {reporter_name} 提交了维修请求。\n\n" \
                 f"设备: {equipment_name}\n" \
                 f"问题描述: {repair_request.fault_description}\n" \
                 f"优先级: {repair_request.get_priority_display()}\n" \
                 f"报修时间: {repair_request.created_at.strftime('%Y-%m-%d %H:%M')}"
    
    # 为每个管理员创建通知
    for admin in lab_admins:
        MaintenanceNotification.objects.create(
            repair_request=repair_request,
            recipient=admin,
            notification_type='NEW_REPAIR',
            title=title,
            content=content
        )
    
    # 记录系统日志
    SystemLog.objects.create(
        user=repair_request.reporter,
        action='REPAIR_NOTIFICATION',
        description=f'维修通知已发送给实验室管理员: {repair_request.equipment.name}',
        target_model='RepairRequest',
        target_id=str(repair_request.id)
    )

def notify_repair_completion(repair_request, operator):
    """通知维修完成"""
    from apps.maintenance.models import MaintenanceNotification
    
    equipment_name = repair_request.equipment.name
    reporter_name = repair_request.reporter.real_name
    
    title = f"维修完成通知: {equipment_name}"
    content = f"您报修的设备已完成维修。\n\n" \
             f"设备: {equipment_name}\n" \
             f"维修员: {operator.real_name}\n" \
             f"维修记录: {repair_request.repair_notes}\n" \
             f"完成时间: {repair_request.completed_at.strftime('%Y-%m-%d %H:%M')}"
    
    # 通知报修人
    MaintenanceNotification.objects.create(
        repair_request=repair_request,
        recipient=repair_request.reporter,
        notification_type='REPAIR_COMPLETED',
        title=title,
        content=content
    )
    
    # 记录系统日志
    SystemLog.objects.create(
        user=operator,
        action='REPAIR_COMPLETED_NOTIFICATION',
        description=f'维修完成通知已发送: {equipment_name}',
        target_model='RepairRequest',
        target_id=str(repair_request.id)
    )

def log_audit_action(user, action, description, details=None):
    """记录审计日志"""
    from .models import AuditLog
    import json
    
    AuditLog.objects.create(
        user=user,
        action=action,
        description=description,
        details=json.dumps(details, ensure_ascii=False) if details else None,
        ip_address=getattr(user, '_current_ip', None),  # 如果有IP信息
        user_agent=getattr(user, '_current_user_agent', None)  # 如果有用户代理信息
    )

def check_booking_conflicts(equipment=None, laboratory=None, start_time=None, end_time=None, exclude_booking_id=None):
    """检查预约冲突"""
    from .models import BookingRequest, BookingUsage
    from django.db.models import Q

    if not start_time or not end_time:
        return {'has_conflict': False, 'conflicts': []}

    # 构建查询条件
    query = Q(
        status__in=['PENDING', 'APPROVED'],  # 只检查待审批和已批准的预约
        start_time__lt=end_time,  # 开始时间小于新预约结束时间
        end_time__gt=start_time   # 结束时间大于新预约开始时间
    )

    # 排除当前预约（用于编辑时）
    if exclude_booking_id:
        query &= ~Q(id=exclude_booking_id)

    # 设备或实验室筛选
    if equipment:
        query &= Q(equipment=equipment)
    elif laboratory:
        query &= Q(laboratory=laboratory)
    else:
        return {'has_conflict': False, 'conflicts': []}

    # 查找冲突预约，排除已完成使用的预约
    conflicts = BookingRequest.objects.filter(query).select_related('user', 'equipment', 'laboratory').prefetch_related('usage')

    conflict_list = []
    for conflict in conflicts:
        # 检查是否已经完成使用（包括提前归还）
        is_booking_finished = False
        if hasattr(conflict, 'usage') and conflict.usage:
            # 如果使用记录存在且已完成，则该预约不再占用设备
            if conflict.usage.is_completed:
                is_booking_finished = True
            # 如果是提前归还，也认为已完成
            elif conflict.usage.is_early_return:
                is_booking_finished = True

        # 跳过已完成的预约
        if is_booking_finished:
            continue

        conflict_info = {
            'booking_id': conflict.booking_id,
            'user_name': conflict.user.real_name,
            'start_time': conflict.start_time,
            'end_time': conflict.end_time,
            'status': conflict.status,
            'project_name': conflict.project_name
        }

        if conflict.equipment:
            conflict_info['resource_name'] = conflict.equipment.name
            conflict_info['resource_type'] = 'equipment'
        elif conflict.laboratory:
            conflict_info['resource_name'] = conflict.laboratory.name
            conflict_info['resource_type'] = 'laboratory'

        conflict_list.append(conflict_info)

    return {
        'has_conflict': len(conflict_list) > 0,
        'conflicts': conflict_list,
        'conflict_count': len(conflict_list)
    }

def check_laboratory_capacity(laboratory, start_time, end_time, participant_count, exclude_booking_id=None):
    """检查实验室容量是否足够"""
    from .models import BookingRequest
    from django.db.models import Q, Sum

    if not laboratory or not laboratory.capacity:
        return True  # 如果没有容量限制，则允许

    # 查找同时段的其他预约
    query = Q(
        laboratory=laboratory,
        status__in=['PENDING', 'APPROVED'],
        start_time__lt=end_time,
        end_time__gt=start_time
    )

    if exclude_booking_id:
        query &= ~Q(id=exclude_booking_id)

    # 计算同时段总人数，但排除已完成的预约
    existing_bookings = BookingRequest.objects.filter(query).select_related().prefetch_related('usage')
    total_participants = 0

    for booking in existing_bookings:
        # 检查预约是否已经完成使用（包括提前归还）
        is_booking_finished = False
        if hasattr(booking, 'usage') and booking.usage:
            # 如果使用记录存在且已完成，则该预约不再占用实验室
            if booking.usage.is_completed:
                is_booking_finished = True
            # 如果是提前归还，也认为已完成
            elif booking.usage.is_early_return:
                is_booking_finished = True

        # 如果预约未完成，则计入总人数
        if not is_booking_finished:
            total_participants += booking.participant_count

    # 检查是否超过容量
    return (total_participants + participant_count) <= laboratory.capacity

def get_available_time_slots(equipment=None, laboratory=None, date=None, duration_hours=2):
    """获取可用时间段"""
    from .models import BookingRequest
    from django.db.models import Q
    from datetime import datetime, timedelta
    import pytz

    if not date:
        return []

    # 设置时区
    tz = pytz.timezone('Asia/Shanghai')

    # 工作时间：8:00-18:00
    work_start = datetime.combine(date, datetime.min.time().replace(hour=8))
    work_end = datetime.combine(date, datetime.min.time().replace(hour=18))

    work_start = tz.localize(work_start)
    work_end = tz.localize(work_end)

    # 获取当天的预约
    query = Q(
        status__in=['PENDING', 'APPROVED'],
        start_time__date=date
    )

    if equipment:
        query &= Q(equipment=equipment)
    elif laboratory:
        query &= Q(laboratory=laboratory)
    else:
        return []

    bookings = BookingRequest.objects.filter(query).order_by('start_time').select_related('user', 'equipment', 'laboratory').prefetch_related('usage')

    # 生成可用时间段
    available_slots = []
    current_time = work_start

    for booking in bookings:
        # 获取实际的结束时间（考虑提前归还）
        actual_end_time = booking.end_time
        if hasattr(booking, 'usage') and booking.usage:
            # 如果使用记录存在且已完成，使用实际结束时间
            if booking.usage.is_completed and booking.usage.actual_end_time:
                actual_end_time = booking.usage.actual_end_time
            # 如果是提前归还，使用提前归还时间
            elif booking.usage.is_early_return and booking.usage.early_return_time:
                actual_end_time = booking.usage.early_return_time

        # 如果当前时间到预约开始时间有足够的空隙
        if (booking.start_time - current_time).total_seconds() >= duration_hours * 3600:
            available_slots.append({
                'start_time': current_time,
                'end_time': booking.start_time,
                'duration_hours': (booking.start_time - current_time).total_seconds() / 3600
            })

        # 更新当前时间到实际结束时间
        current_time = max(current_time, actual_end_time)

    # 检查最后一个预约到工作结束时间的空隙
    if (work_end - current_time).total_seconds() >= duration_hours * 3600:
        available_slots.append({
            'start_time': current_time,
            'end_time': work_end,
            'duration_hours': (work_end - current_time).total_seconds() / 3600
        })

    return available_slots

def validate_booking_time(start_time, end_time, equipment=None, laboratory=None):
    """验证预约时间的合理性"""
    from datetime import timedelta
    from django.utils import timezone
    
    errors = []
    
    # 基本时间验证
    if start_time >= end_time:
        errors.append('结束时间必须晚于开始时间')
    
    # 不能预约过去的时间
    if start_time <= timezone.now():
        errors.append('不能预约过去的时间')
    
    # 预约时长限制
    duration = end_time - start_time
    if duration.total_seconds() < 3600:  # 最少1小时
        errors.append('预约时长不能少于1小时')
    
    if duration.total_seconds() > 24 * 3600:  # 最多24小时
        errors.append('预约时长不能超过24小时')
    
    # 工作时间检查（8:00-18:00）
    start_hour = start_time.hour
    end_hour = end_time.hour
    
    if start_hour < 8 or start_hour >= 18:
        errors.append('预约开始时间必须在工作时间内（8:00-18:00）')
    
    if end_hour > 18 or (end_hour == 18 and end_time.minute > 0):
        errors.append('预约结束时间不能超过18:00')
    
    # 跨天检查
    if start_time.date() != end_time.date():
        errors.append('预约不能跨天')
    
    # 提前预约时间限制
    advance_time = start_time - timezone.now()
    if advance_time.total_seconds() > 30 * 24 * 3600:  # 最多提前30天
        errors.append('不能提前超过30天预约')
    
    return {
        'is_valid': len(errors) == 0,
        'errors': errors
    }

def get_booking_statistics(equipment=None, laboratory=None, start_date=None, end_date=None):
    """获取预约统计信息"""
    from .models import BookingRequest
    from django.db.models import Q, Count
    from django.utils import timezone
    from datetime import timedelta
    
    # 默认统计最近30天
    if not end_date:
        end_date = timezone.now().date()
    if not start_date:
        start_date = end_date - timedelta(days=30)
    
    query = Q(
        start_time__date__gte=start_date,
        start_time__date__lte=end_date
    )
    
    if equipment:
        query &= Q(equipment=equipment)
    elif laboratory:
        query &= Q(laboratory=laboratory)
    
    bookings = BookingRequest.objects.filter(query)
    
    # 状态统计
    status_stats = bookings.values('status').annotate(count=Count('id'))
    
    # 用户统计
    user_stats = bookings.values('user__real_name').annotate(count=Count('id')).order_by('-count')[:10]
    
    # 时间段统计
    hour_stats = {}
    for booking in bookings:
        hour = booking.start_time.hour
        hour_stats[hour] = hour_stats.get(hour, 0) + 1
    
    return {
        'total_bookings': bookings.count(),
        'status_distribution': {item['status']: item['count'] for item in status_stats},
        'top_users': list(user_stats),
        'hourly_distribution': hour_stats,
        'date_range': {
            'start_date': start_date,
            'end_date': end_date
        }
    }

def send_approval_notification(booking, status, approver, reason=None):
    """发送审批通知"""
    from apps.system_admin.models import SystemMessage
    
    # 通知预约用户
    if status == 'APPROVED':
        title = f"预约审批通过 - {booking.equipment.name if booking.equipment else booking.laboratory.name}"
        content = f"您的预约已被审批通过。\n\n" \
                 f"预约编号：{booking.booking_id}\n" \
                 f"审批人：{approver.real_name}\n" \
                 f"审批时间：{timezone.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        if booking.approval_notes:
            content += f"审批备注：{booking.approval_notes}\n"
    else:
        title = f"预约审批拒绝 - {booking.equipment.name if booking.equipment else booking.laboratory.name}"
        content = f"您的预约已被拒绝。\n\n" \
                 f"预约编号：{booking.booking_id}\n" \
                 f"审批人：{approver.real_name}\n" \
                 f"拒绝原因：{reason or '未提供'}\n" \
                 f"审批时间：{timezone.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
    
    # 发送给预约用户
    SystemMessage.objects.create(
        recipient=booking.user,
        title=title,
        content=content,
        message_type='BOOKING_APPROVAL'
    )
    
    # 如果有指导教师且不是审批人，也发送通知
    if booking.supervisor and booking.supervisor != approver:
        SystemMessage.objects.create(
            recipient=booking.supervisor,
            title=f"学生预约审批结果 - {booking.user.real_name}",
            content=f"您指导的学生预约已被{status}。\n\n" + content,
            message_type='BOOKING_APPROVAL'
        )

def get_approval_workflow(booking):
    """获取预约的审批工作流"""
    workflow = []
    
    # 基础审批流程
    if booking.equipment:
        # 设备预约流程
        if booking.equipment.category.is_high_risk:
            workflow.append({
                'step': 1,
                'name': '风险同意书签署',
                'required': True,
                'completed': hasattr(booking, 'risk_signature') and booking.risk_signature is not None
            })
        
        # 指导教师审批
        if booking.supervisor:
            workflow.append({
                'step': len(workflow) + 1,
                'name': '指导教师审批',
                'approver_role': 'TEACHER',
                'approver_id': booking.supervisor.id,
                'approver_name': booking.supervisor.real_name,
                'required': True,
                'completed': False
            })
        
        # 实验室管理员审批
        if booking.equipment.laboratory:
            workflow.append({
                'step': len(workflow) + 1,
                'name': '实验室管理员审批',
                'approver_role': 'LAB_ADMIN',
                'laboratory_id': booking.equipment.laboratory.id,
                'laboratory_name': booking.equipment.laboratory.name,
                'required': True,
                'completed': False
            })
    
    elif booking.laboratory:
        # 实验室预约流程
        if booking.supervisor:
            workflow.append({
                'step': len(workflow) + 1,
                'name': '指导教师审批',
                'approver_role': 'TEACHER',
                'approver_id': booking.supervisor.id,
                'approver_name': booking.supervisor.real_name,
                'required': True,
                'completed': False
            })
        
        # 实验室管理员审批
        workflow.append({
            'step': len(workflow) + 1,
            'name': '实验室管理员审批',
            'approver_role': 'LAB_ADMIN',
            'laboratory_id': booking.laboratory.id,
            'laboratory_name': booking.laboratory.name,
            'required': True,
            'completed': False
        })
    
    # 检查已完成的审批
    approvals = booking.approvals.all().order_by('created_at')
    for approval in approvals:
        for step in workflow:
            if (step.get('approver_id') == approval.approver.id or 
                step.get('approver_role') == approval.approver.role):
                step['completed'] = True
                step['approval_time'] = approval.approved_at
                step['approval_notes'] = approval.notes
                step['approval_status'] = approval.status
                break
    
    return workflow

def check_approval_permissions(user, booking):
    """检查用户是否有审批权限"""
    permissions = {
        'can_approve': False,
        'can_reject': False,
        'approval_level': None,
        'reason': ''
    }
    
    if user.role == 'SYS_ADMIN':
        permissions.update({
            'can_approve': True,
            'can_reject': True,
            'approval_level': 'ADMIN',
            'reason': '系统管理员权限'
        })
    elif user.role == 'LAB_ADMIN':
        # 检查是否管理相关实验室
        manages_lab = False
        if booking.laboratory and booking.laboratory.manager == user:
            manages_lab = True
        elif booking.equipment and booking.equipment.laboratory and booking.equipment.laboratory.manager == user:
            manages_lab = True
        
        if manages_lab:
            permissions.update({
                'can_approve': True,
                'can_reject': True,
                'approval_level': 'LAB_ADMIN',
                'reason': '实验室管理员权限'
            })
        else:
            permissions['reason'] = '不管理相关实验室'
    elif user.role == 'TEACHER':
        if booking.supervisor == user:
            permissions.update({
                'can_approve': True,
                'can_reject': True,
                'approval_level': 'TEACHER',
                'reason': '指导教师权限'
            })
        else:
            permissions['reason'] = '非指导教师'
    else:
        permissions['reason'] = '角色权限不足'
    
    return permissions