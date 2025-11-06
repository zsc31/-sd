# 预约管理视图
from rest_framework import generics, status, permissions, serializers
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django.utils import timezone
from django.db.models import Q
from django.db import models
from datetime import timedelta
from .models import BookingRequest, BookingApproval, BookingUsage, RiskAgreement, RiskAgreementSignature, AuditLog, LaboratoryFeedback
from .serializers import BookingRequestSerializer, BookingApprovalSerializer, BookingUsageSerializer, RiskAgreementSerializer, RiskAgreementSignatureSerializer, AuditLogSerializer, LaboratoryFeedbackSerializer
from apps.equipment.models import Laboratory
from apps.authentication.permissions import IsStudent, IsTeacherOrLabAdmin, RoleBasedPermission, CanCancelBooking
from apps.system_admin.utils import log_user_action
from .utils import check_auto_approval, send_booking_notification, log_audit_action

class StandardResultsSetPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100

class BookingCreateView(generics.CreateAPIView):
    """创建预约申请"""
    serializer_class = BookingRequestSerializer
    permission_classes = [RoleBasedPermission]  # 允许所有认证用户创建预约
    
    def create(self, request, *args, **kwargs):
        """重写create方法以添加调试信息"""
        import logging
        logger = logging.getLogger(__name__)
        
        logger.info("=== 预约创建请求调试信息 ===")
        logger.info(f"用户: {request.user}")
        logger.info(f"用户角色: {getattr(request.user, 'role', 'None')}")
        logger.info(f"请求数据: {request.data}")
        logger.info(f"请求方法: {request.method}")
        logger.info(f"请求头: {dict(request.headers)}")
        
        try:
            return super().create(request, *args, **kwargs)
        except Exception as e:
            logger.error(f"创建预约时发生错误: {str(e)}")
            logger.error(f"错误类型: {type(e)}")
            import traceback
            logger.error(f"错误堆栈: {traceback.format_exc()}")
            raise
    
    def perform_create(self, serializer):
        booking = serializer.save(user=self.request.user)
        
        # 检查是否为高风险设备，设置风险同意书要求
        if booking.equipment and booking.equipment.category.is_high_risk:
            booking.requires_risk_agreement = True
            booking.save()
            # 高风险设备需要先签署风险同意书才能继续审批流程
            log_user_action(self.request.user, 'CREATE_HIGH_RISK_BOOKING', f'创建高风险设备预约 {booking.booking_id}', self.request)
            return  # 等待风险同意书签署
        
        # 实验室预约特殊处理
        if booking.laboratory:
            # 检查实验室容量（仅对开放实验室）
            if booking.laboratory.is_open_lab:
                from .utils import check_laboratory_capacity
                if not check_laboratory_capacity(booking.laboratory, booking.start_time, booking.end_time, booking.participant_count):
                    booking.status = 'REJECTED'
                    booking.save()
                    log_user_action(self.request.user, 'REJECT_BOOKING_CAPACITY', f'实验室容量不足，拒绝预约 {booking.booking_id}', self.request)
                    return
            
            # 实验室预约通常需要审批（除非是开放实验室且容量充足）
            if booking.laboratory.is_open_lab:
                booking.status = 'APPROVED'
                booking.save()
                log_user_action(self.request.user, 'AUTO_APPROVE_LAB_BOOKING', f'自动审批开放实验室预约 {booking.booking_id}', self.request)
            else:
                # 发送审批通知
                send_booking_notification(booking)
                log_user_action(self.request.user, 'CREATE_LAB_BOOKING', f'创建实验室预约 {booking.booking_id}', self.request)
            return
        
        # 设备预约处理
        # 检查自动审批
        if check_auto_approval(booking):
            booking.status = 'APPROVED'
            booking.save()
            log_user_action(self.request.user, 'AUTO_APPROVE_BOOKING', f'自动审批预约 {booking.booking_id}', self.request)
        else:
            # 发送审批通知
            send_booking_notification(booking)
        
        log_user_action(self.request.user, 'CREATE_BOOKING', f'创建预约 {booking.booking_id}', self.request)

class BookingListView(generics.ListAPIView):
    """预约列表视图"""
    serializer_class = BookingRequestSerializer
    permission_classes = [RoleBasedPermission]
    
    def get_queryset(self):
        user = self.request.user
        queryset = BookingRequest.objects.all()
        
        # 根据角色过滤
        if user.role == 'STUDENT':
            queryset = queryset.filter(user=user)
        elif user.role == 'TEACHER':
            # 教师可以看到指导的预约（外键关联）和姓名匹配的预约
            queryset = queryset.filter(
                Q(supervisor=user) | 
                Q(supervisor_name__icontains=user.real_name)
            )
        elif user.role == 'LAB_ADMIN':
            # 实验室管理员可以看到所管理实验室的预约
            from apps.equipment.models import Laboratory
            managed_labs = Laboratory.objects.filter(manager=user)
            queryset = queryset.filter(
                Q(laboratory__in=managed_labs) | 
                Q(equipment__laboratory__in=managed_labs)
            )
        # 系统管理员可以看到所有预约
        
        # 状态过滤
        status_filter = self.request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        # 时间过滤
        time_filter = self.request.query_params.get('time_filter')
        if time_filter == 'current':
            queryset = queryset.filter(
                start_time__lte=timezone.now(),
                end_time__gte=timezone.now(),
                status='APPROVED'
            )
        elif time_filter == 'upcoming':
            queryset = queryset.filter(start_time__gt=timezone.now())
        elif time_filter == 'history':
            queryset = queryset.filter(end_time__lt=timezone.now())
        
        return queryset.select_related('user', 'equipment', 'equipment__category', 'laboratory', 'supervisor').order_by('-created_at')

class BookingDetailView(generics.RetrieveUpdateAPIView):
    """预约详情视图"""
    serializer_class = BookingRequestSerializer
    permission_classes = [RoleBasedPermission]
    
    def get_queryset(self):
        user = self.request.user
        if user.role == 'STUDENT':
            return BookingRequest.objects.filter(user=user).select_related('user', 'equipment', 'equipment__category', 'laboratory', 'supervisor')
        elif user.role in ['TEACHER', 'LAB_ADMIN', 'SYS_ADMIN']:
            return BookingRequest.objects.all().select_related('user', 'equipment', 'equipment__category', 'laboratory', 'supervisor')
        return BookingRequest.objects.none()

@api_view(['POST'])
@permission_classes([CanCancelBooking])
def cancel_booking(request, booking_id):
    """取消预约"""
    try:
        # 根据用户角色获取预约
        if request.user.role == 'ADMIN':
            # admin可以取消所有用户的预约
            booking = BookingRequest.objects.get(id=booking_id)
        else:
            # 其他用户只能取消自己的预约
            booking = BookingRequest.objects.get(id=booking_id, user=request.user)
        
        # 检查权限（使用权限类的对象级权限检查）
        permission = CanCancelBooking()
        if not permission.has_object_permission(request, None, booking):
            return Response({'error': '权限不足'}, status=status.HTTP_403_FORBIDDEN)
        
        if booking.status not in ['PENDING', 'APPROVED']:
            return Response({'error': '该预约无法取消'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 检查取消时间限制（admin可以跳过时间限制）
        if request.user.role != 'ADMIN' and booking.start_time <= timezone.now() + timezone.timedelta(hours=2):
            return Response({'error': '开始前2小时内无法取消预约'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 获取取消原因
        cancel_reason = request.data.get('cancel_reason', '')
        
        # 更新预约状态
        booking.status = 'CANCELLED'
        booking.save()
        
        # 记录取消原因到审计日志
        AuditLog.objects.create(
            booking=booking,
            user=request.user,
            action='CANCEL',
            details=f'取消预约原因: {cancel_reason}' if cancel_reason else '用户取消预约'
        )
        
        # 发送取消通知
        send_cancellation_notification(booking, request.user, cancel_reason)
        
        # 记录操作日志
        if request.user == booking.user:
            log_user_action(request.user, 'CANCEL_BOOKING', f'取消预约 {booking.booking_id}', request)
        else:
            log_user_action(request.user, 'ADMIN_CANCEL_BOOKING', f'管理员取消用户 {booking.user.username} 的预约 {booking.booking_id}', request)
        
        return Response({'message': '预约已取消'})
    except BookingRequest.DoesNotExist:
        return Response({'error': '预约不存在'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['POST'])
@permission_classes([RoleBasedPermission])
def sign_safety_agreement(request, booking_id):
    """签署安全协议"""
    try:
        booking = BookingRequest.objects.get(id=booking_id)
        
        # 检查权限
        if request.user.role == 'STUDENT' and booking.user != request.user:
            return Response({'error': '权限不足'}, status=status.HTTP_403_FORBIDDEN)
        
        signature_data = request.data.get('signature')
        if not signature_data:
            return Response({'error': '缺少签名数据'}, status=status.HTTP_400_BAD_REQUEST)
        
        booking.safety_agreement_signed = True
        booking.safety_signature = signature_data
        booking.save()
        
        log_user_action(request.user, 'SIGN_SAFETY', f'签署安全协议 {booking.booking_id}', request)
        
        return Response({'message': '安全协议签署成功'})
    except BookingRequest.DoesNotExist:
        return Response({'error': '预约不存在'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['POST'])
@permission_classes([RoleBasedPermission])
def start_usage(request, booking_id):
    """开始使用设备"""
    try:
        booking = BookingRequest.objects.get(id=booking_id, status='APPROVED')
        
        # 检查时间
        now = timezone.now()
        if now < booking.start_time or now > booking.end_time:
            return Response({'error': '不在预约时间范围内'}, status=status.HTTP_400_BAD_REQUEST)
        
        usage, created = BookingUsage.objects.get_or_create(
            booking=booking,
            defaults={'actual_start_time': now}
        )
        
        if not created and usage.actual_start_time:
            return Response({'error': '已经开始使用'}, status=status.HTTP_400_BAD_REQUEST)
        
        usage.actual_start_time = now
        usage.save()
        
        # 更新设备状态
        if booking.equipment:
            booking.equipment.status = 'OCCUPIED'
            booking.equipment.save()
        
        log_user_action(request.user, 'START_USAGE', f'开始使用 {booking.booking_id}', request)
        
        # 返回更新后的预约数据
        serializer = BookingRequestSerializer(booking, context={'request': request})
        return Response(serializer.data)
    except BookingRequest.DoesNotExist:
        return Response({'error': '预约不存在或未审批'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['POST'])
@permission_classes([RoleBasedPermission])
def end_usage(request, booking_id):
    """结束使用设备"""
    try:
        booking = BookingRequest.objects.get(id=booking_id, status='APPROVED')
        usage = BookingUsage.objects.get(booking=booking)
        
        if not usage.actual_start_time:
            return Response({'error': '尚未开始使用'}, status=status.HTTP_400_BAD_REQUEST)
        
        if usage.actual_end_time:
            return Response({'error': '已经结束使用'}, status=status.HTTP_400_BAD_REQUEST)
        
        usage.actual_end_time = timezone.now()
        usage.usage_notes = request.data.get('usage_notes', '')
        usage.usage_status = request.data.get('usage_status', 'NORMAL')
        usage.fault_description = request.data.get('fault_description', '')
        usage.is_completed = True
        usage.save()
        
        # 更新设备状态
        if booking.equipment:
            if usage.usage_status == 'FAULT':
                booking.equipment.status = 'MAINTENANCE'
            else:
                booking.equipment.status = 'AVAILABLE'
            booking.equipment.save()
        
        # 更新预约状态
        booking.status = 'COMPLETED'
        booking.save()
        
        log_user_action(request.user, 'END_USAGE', f'结束使用 {booking.booking_id}', request)
        
        return Response({'message': '使用记录已提交'})
    except (BookingRequest.DoesNotExist, BookingUsage.DoesNotExist):
        return Response({'error': '预约或使用记录不存在'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['POST'])
@permission_classes([RoleBasedPermission])
def early_return_equipment(request, booking_id):
    """提前归还设备"""
    try:
        booking = BookingRequest.objects.get(id=booking_id, status='APPROVED', user=request.user)
        current_time = timezone.now()
        
        # 尝试获取使用记录
        try:
            usage = BookingUsage.objects.get(booking=booking)
            has_usage = True
        except BookingUsage.DoesNotExist:
            has_usage = False
        
        # 情况1：未开始使用（没有使用记录或未开始）
        if not has_usage or not usage.actual_start_time:
            # 直接取消预约
            booking.status = 'CANCELLED'
            booking.save()
            
            # 记录审计日志
            AuditLog.objects.create(
                booking=booking,
                user=request.user,
                action='CANCEL',
                details=f'用户提前取消预约: {request.data.get("usage_notes", "")}'
            )
            
            serializer = BookingRequestSerializer(booking)
            return Response(serializer.data)
        
        # 情况2：已开始使用但未结束
        if usage.actual_end_time:
            return Response({'error': '设备已归还'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 检查是否在预约时间内
        if current_time >= booking.end_time:
            return Response({'error': '已超过预约时间，请使用正常归还'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 标记为提前归还
        usage.is_early_return = True
        usage.early_return_time = current_time
        usage.actual_end_time = current_time
        usage.usage_notes = request.data.get('usage_notes', '')
        usage.usage_status = request.data.get('usage_status', 'NORMAL')
        usage.fault_description = request.data.get('fault_description', '')
        usage.is_completed = True
        usage.save()
        
        # 处理反馈数据
        feedback_created = False
        repair_created = False
        
        # 如果有反馈数据，创建反馈记录
        if any(key in request.data for key in ['equipment_condition', 'usage_experience', 'feedback_content']):
            from .models import EquipmentFeedback
            from apps.maintenance.models import RepairRequest, MaintenanceHistory
            
            feedback_data = {
                'booking': booking,
                'user': request.user,
                'equipment_condition': request.data.get('equipment_condition', 'GOOD'),
                'usage_experience': request.data.get('usage_experience', 'SATISFIED'),
                'feedback_content': request.data.get('feedback_content', ''),
                'needs_maintenance': request.data.get('needs_maintenance', False),
                'maintenance_description': request.data.get('maintenance_description', ''),
                'maintenance_priority': request.data.get('maintenance_priority', 'MEDIUM'),
                'images': request.data.get('images', []),
                'is_anonymous': request.data.get('is_anonymous', False)
            }
            
            feedback = EquipmentFeedback.objects.create(**feedback_data)
            feedback_created = True
            
            # 如果需要维修，自动创建维修请求
            if feedback.needs_maintenance and feedback.maintenance_description:
                repair_request = RepairRequest.objects.create(
                    equipment=booking.equipment,
                    reporter=request.user,
                    fault_description=feedback.maintenance_description,
                    priority=feedback.maintenance_priority,
                    status='PENDING'
                )
                
                # 创建维修历史记录
                MaintenanceHistory.objects.create(
                    repair_request=repair_request,
                    action_type='FEEDBACK',
                    operator=request.user,
                    description=f'用户反馈创建维修请求: {feedback.maintenance_description[:100]}'
                )
                
                # 更新设备状态为维修中
                booking.equipment.status = 'MAINTENANCE'
                repair_created = True
                
                # 通知实验室管理员
                from .utils import notify_lab_admins_for_repair
                notify_lab_admins_for_repair(repair_request, feedback)
        
        # 更新设备状态
        if booking.equipment and not repair_created:
            if usage.usage_status == 'FAULT':
                booking.equipment.status = 'MAINTENANCE'
            else:
                booking.equipment.status = 'AVAILABLE'
            booking.equipment.save()
        elif booking.equipment and repair_created:
            booking.equipment.save()  # 状态已在上面设置为MAINTENANCE
        
        # 更新预约状态
        booking.status = 'COMPLETED'
        booking.save()
        
        log_user_action(request.user, 'EARLY_RETURN', f'提前归还设备 {booking.booking_id}', request)
        
        response_data = {
            'message': '设备已提前归还',
            'early_return_time': current_time,
            'saved_time_minutes': int((booking.end_time - current_time).total_seconds() / 60),
            'feedback_created': feedback_created,
            'repair_created': repair_created
        }
        
        return Response(response_data)
    except BookingRequest.DoesNotExist:
        return Response({'error': '预约不存在'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['POST'])
@permission_classes([RoleBasedPermission])
def submit_equipment_feedback(request, booking_id):
    """提交设备使用反馈"""
    from .models import EquipmentFeedback
    from apps.maintenance.models import RepairRequest, MaintenanceHistory
    
    try:
        booking = BookingRequest.objects.get(id=booking_id, user=request.user, status='COMPLETED')
        
        # 检查是否已提交反馈
        if hasattr(booking, 'feedback'):
            return Response({'error': '已提交过反馈'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 创建反馈记录
        feedback_data = {
            'booking': booking,
            'user': request.user,
            'equipment_condition': request.data.get('equipment_condition', 'GOOD'),
            'usage_experience': request.data.get('usage_experience', 'SATISFIED'),
            'feedback_content': request.data.get('feedback_content', ''),
            'needs_maintenance': request.data.get('needs_maintenance', False),
            'maintenance_description': request.data.get('maintenance_description', ''),
            'maintenance_priority': request.data.get('maintenance_priority', 'MEDIUM'),
            'images': request.data.get('images', []),
            'is_anonymous': request.data.get('is_anonymous', False)
        }
        
        feedback = EquipmentFeedback.objects.create(**feedback_data)
        
        # 如果需要维修，自动创建维修请求
        if feedback.needs_maintenance and feedback.maintenance_description:
            repair_request = RepairRequest.objects.create(
                equipment=booking.equipment,
                reporter=request.user,
                fault_description=feedback.maintenance_description,
                priority=feedback.maintenance_priority,
                status='PENDING'
            )
            
            # 创建维修历史记录
            MaintenanceHistory.objects.create(
                repair_request=repair_request,
                action_type='FEEDBACK',
                operator=request.user,
                description=f'用户反馈创建维修请求: {feedback.maintenance_description[:100]}'
            )
            
            # 更新设备状态为维修中
            if booking.equipment:
                booking.equipment.status = 'MAINTENANCE'
                booking.equipment.save()
            
            # 通知实验室管理员
            from .utils import notify_lab_admins_for_repair
            notify_lab_admins_for_repair(repair_request, feedback)
        
        log_user_action(request.user, 'SUBMIT_FEEDBACK', f'提交设备反馈 {booking.booking_id}', request)
        
        return Response({
            'message': '反馈提交成功',
            'feedback_id': feedback.id,
            'repair_created': feedback.needs_maintenance
        })
    except BookingRequest.DoesNotExist:
        return Response({'error': '预约记录不存在或无权限'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['GET'])
@permission_classes([RoleBasedPermission])
def recent_bookings(request):
    """获取最近预约"""
    try:
        # 获取最近10条预约记录
        bookings = BookingRequest.objects.select_related(
            'user', 'equipment', 'laboratory'
        ).order_by('-created_at')[:10]
        
        serializer = BookingRequestSerializer(bookings, many=True)
        return Response({'results': serializer.data})
    except Exception as error:
        return Response({'error': str(error)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([RoleBasedPermission])
def approve_booking(request, booking_id):
    """审批通过预约"""
    try:
        booking = BookingRequest.objects.get(id=booking_id, status='PENDING')
        
        # 权限检查 - 更精细的权限控制
        can_approve = False
        approval_level = 'BASIC'
        
        if request.user.role in ['SYS_ADMIN']:
            can_approve = True
            approval_level = 'ADMIN'  # 管理员可以覆盖任何审批
        elif request.user.role == 'LAB_ADMIN':
            # 实验室管理员只能审批管理的实验室相关预约
            if booking.laboratory and booking.laboratory.manager == request.user:
                can_approve = True
                approval_level = 'LAB_ADMIN'
            elif booking.equipment and booking.equipment.laboratory and booking.equipment.laboratory.manager == request.user:
                can_approve = True
                approval_level = 'LAB_ADMIN'
        elif request.user.role == 'TEACHER':
            # 教师可以审批指导的学生的预约
            if booking.supervisor == request.user:
                can_approve = True
                approval_level = 'TEACHER'
        
        if not can_approve:
            return Response({'error': '权限不足，无法审批此预约'}, status=status.HTTP_403_FORBIDDEN)
        
        # 检查是否存在冲突（最后检查）
        from .utils import check_booking_conflicts, check_laboratory_capacity
        
        conflicts = check_booking_conflicts(
            equipment=booking.equipment,
            laboratory=booking.laboratory,
            start_time=booking.start_time,
            end_time=booking.end_time,
            exclude_booking_id=booking.id
        )
        
        if conflicts['has_conflict']:
            return Response({
                'error': '存在时间冲突，无法审批通过',
                'conflicts': conflicts['conflicts']
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # 实验室容量检查
        if booking.laboratory:
            capacity_ok = check_laboratory_capacity(
                booking.laboratory, 
                booking.start_time, 
                booking.end_time, 
                booking.participant_count,
                booking.id
            )
            if not capacity_ok:
                return Response({
                    'error': f'实验室容量不足，当前容量：{booking.laboratory.capacity}人'
                }, status=status.HTTP_400_BAD_REQUEST)
        
        # 检查是否已有更高级别的审批
        existing_approval = BookingApproval.objects.filter(booking=booking).order_by('-created_at').first()
        if existing_approval and existing_approval.status == 'REJECTED' and approval_level != 'ADMIN':
            return Response({'error': '该预约已被拒绝，只有管理员可以覆盖'}, status=status.HTTP_403_FORBIDDEN)
        
        # 执行审批
        booking.status = 'APPROVED'
        booking.save()
        
        # 记录审批历史
        approval_level_num = 1 if approval_level == 'TEACHER' else 2 if approval_level == 'LAB_ADMIN' else 3
        BookingApproval.objects.create(
            booking=booking,
            approver=request.user,
            approval_level=approval_level_num,
            action='APPROVE',
            comment=request.data.get('comment', '')
        )
        
        # 创建使用记录
        BookingUsage.objects.create(
            booking=booking,
            usage_status='NORMAL'
        )
        
        # 发送通知
        from .utils import send_approval_notification
        send_approval_notification(booking, 'APPROVED', request.user)
        
        log_user_action(request.user, 'APPROVE_BOOKING', f'审批通过预约 {booking.booking_id} (级别:{approval_level})', request)
        
        return Response({
            'message': '预约审批通过',
            'approval_level': approval_level,
            'booking_id': booking.booking_id
        })
        
    except BookingRequest.DoesNotExist:
        return Response({'error': '预约不存在或状态不正确'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': f'审批失败: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([RoleBasedPermission])
def reject_booking(request, booking_id):
    """审批拒绝预约"""
    try:
        booking = BookingRequest.objects.get(id=booking_id, status='PENDING')
        
        # 权限检查 - 与审批通过相同的逻辑
        can_reject = False
        approval_level = 'BASIC'
        
        if request.user.role in ['SYS_ADMIN']:
            can_reject = True
            approval_level = 'ADMIN'
        elif request.user.role == 'LAB_ADMIN':
            if booking.laboratory and booking.laboratory.manager == request.user:
                can_reject = True
                approval_level = 'LAB_ADMIN'
            elif booking.equipment and booking.equipment.laboratory and booking.equipment.laboratory.manager == request.user:
                can_reject = True
                approval_level = 'LAB_ADMIN'
        elif request.user.role == 'TEACHER':
            if booking.supervisor == request.user:
                can_reject = True
                approval_level = 'TEACHER'
        
        if not can_reject:
            return Response({'error': '权限不足，无法拒绝此预约'}, status=status.HTTP_403_FORBIDDEN)
        
        rejection_reason = request.data.get('rejection_reason', '')
        if not rejection_reason:
            return Response({'error': '请提供拒绝原因'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 检查是否已有更高级别的审批通过
        existing_approval = BookingApproval.objects.filter(
            booking=booking, 
            status='APPROVED'
        ).order_by('-created_at').first()
        
        if existing_approval and approval_level != 'ADMIN':
            return Response({'error': '该预约已被审批通过，只有管理员可以覆盖'}, status=status.HTTP_403_FORBIDDEN)
        
        # 执行拒绝
        booking.status = 'REJECTED'
        booking.approved_by = request.user
        booking.approved_at = timezone.now()
        booking.approval_notes = rejection_reason
        booking.save()
        
        # 记录审批历史
        BookingApproval.objects.create(
            booking=booking,
            approver=request.user,
            status='REJECTED',
            approval_level=approval_level,
            notes=rejection_reason,
            approved_at=timezone.now()
        )
        
        # 发送通知
        from .utils import send_approval_notification
        send_approval_notification(booking, 'REJECTED', request.user, rejection_reason)
        
        log_user_action(request.user, 'REJECT_BOOKING', f'审批拒绝预约 {booking.booking_id} (级别:{approval_level})', request)
        
        return Response({
            'message': '预约已拒绝',
            'approval_level': approval_level,
            'booking_id': booking.booking_id,
            'rejection_reason': rejection_reason
        })
        
    except BookingRequest.DoesNotExist:
        return Response({'error': '预约不存在或状态不正确'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': f'拒绝失败: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# 风险同意书相关视图
class RiskAgreementListView(generics.ListCreateAPIView):
    """风险同意书列表和创建"""
    serializer_class = RiskAgreementSerializer
    permission_classes = [RoleBasedPermission]
    
    def get_queryset(self):
        return RiskAgreement.objects.filter(is_active=True).order_by('-created_at')
    
    def perform_create(self, serializer):
        # 只有管理员可以创建模板
        if self.request.user.role not in ['SYS_ADMIN', 'LAB_ADMIN']:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied('权限不足，需要管理员权限')
        serializer.save(created_by=self.request.user)

class RiskAgreementDetailView(generics.RetrieveUpdateAPIView):
    """风险同意书详情和更新"""
    serializer_class = RiskAgreementSerializer
    permission_classes = [RoleBasedPermission]
    queryset = RiskAgreement.objects.all()
    
    def perform_update(self, serializer):
        # 只有管理员可以更新模板
        if self.request.user.role not in ['SYS_ADMIN', 'LAB_ADMIN']:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied('权限不足，需要管理员权限')
        serializer.save()

@api_view(['GET'])
@permission_classes([RoleBasedPermission])
def get_active_risk_agreement(request):
    """获取当前有效的风险同意书"""
    try:
        agreement = RiskAgreement.objects.filter(is_active=True).first()
        if not agreement:
            return Response({'error': '未找到有效的风险同意书'}, status=status.HTTP_404_NOT_FOUND)
        
        serializer = RiskAgreementSerializer(agreement)
        return Response(serializer.data)
    except Exception as error:
        return Response({'error': str(error)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsStudent])
def sign_risk_agreement(request, booking_id):
    """签署风险同意书"""
    try:
        booking = BookingRequest.objects.get(id=booking_id, user=request.user)
        
        # 检查是否需要签署风险同意书
        if not booking.requires_risk_agreement:
            return Response({'error': '该预约不需要签署风险同意书'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 检查是否已经签署
        if hasattr(booking, 'risk_signature'):
            return Response({'error': '已经签署过风险同意书'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 获取当前有效的风险同意书
        agreement = RiskAgreement.objects.filter(is_active=True).first()
        if not agreement:
            return Response({'error': '未找到有效的风险同意书'}, status=status.HTTP_404_NOT_FOUND)
        
        # 验证签名图片
        signature_image = request.FILES.get('signature_image')
        if not signature_image:
            return Response({'error': '请上传签名图片'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 获取客户端信息
        ip_address = request.META.get('REMOTE_ADDR', '127.0.0.1')
        user_agent = request.META.get('HTTP_USER_AGENT', '')
        
        # 创建签名记录
        signature = RiskAgreementSignature.objects.create(
            booking=booking,
            agreement=agreement,
            user=request.user,
            signature_image=signature_image,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        # 更新预约状态
        booking.risk_agreement_signed = True
        booking.save()
        
        # 记录审计日志
        AuditLog.objects.create(
            user=request.user,
            action='SIGN',
            model_name='RiskAgreementSignature',
            object_id=str(signature.id),
            object_repr=str(signature),
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        # 发送通知给相关人员
        send_risk_agreement_notification(booking)
        
        # 签署完成后，继续审批流程
        from .utils import check_auto_approval, send_booking_notification
        if check_auto_approval(booking):
            booking.status = 'APPROVED'
            booking.save()
            log_user_action(request.user, 'AUTO_APPROVE_AFTER_RISK_SIGN', f'风险同意书签署后自动审批 {booking.booking_id}', request)
        else:
            # 发送审批通知
            send_booking_notification(booking)
        
        log_user_action(request.user, 'SIGN_RISK_AGREEMENT', f'签署风险同意书 {booking.booking_id}', request)
        
        return Response({'message': '风险同意书签署成功', 'signature_id': signature.id})
    except BookingRequest.DoesNotExist:
        return Response({'error': '预约不存在'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['POST'])
@permission_classes([RoleBasedPermission])
def upload_risk_signature(request):
    """上传风险同意书签名"""
    try:
        booking_id = request.data.get('booking')
        agreement_id = request.data.get('agreement')
        signature_image = request.FILES.get('signature_image')
        
        if not all([booking_id, agreement_id, signature_image]):
            return Response({'error': '缺少必要参数'}, status=status.HTTP_400_BAD_REQUEST)
        
        booking = BookingRequest.objects.get(id=booking_id, user=request.user)
        agreement = RiskAgreement.objects.get(id=agreement_id, is_active=True)
        
        # 检查是否需要签署风险同意书
        if not booking.requires_risk_agreement:
            return Response({'error': '该预约不需要签署风险同意书'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 获取客户端信息
        ip_address = request.META.get('REMOTE_ADDR', '127.0.0.1')
        user_agent = request.META.get('HTTP_USER_AGENT', '')
        
        # 创建或更新签名记录
        signature, created = RiskAgreementSignature.objects.get_or_create(
            booking=booking,
            defaults={
                'agreement': agreement,
                'user': request.user,
                'signature_image': signature_image,
                'ip_address': ip_address,
                'user_agent': user_agent
            }
        )
        
        if not created:
            signature.signature_image = signature_image
            signature.save()
        
        return Response({
            'message': '签名上传成功',
            'signature_image': signature.signature_image.url if signature.signature_image else None
        })
        
    except (BookingRequest.DoesNotExist, RiskAgreement.DoesNotExist):
        return Response({'error': '预约或协议不存在'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([RoleBasedPermission])
def confirm_risk_agreement(request, booking_id):
    """确认风险同意书签署"""
    import traceback
    try:
        print('=== confirm_risk_agreement called ===')
        print(f'booking_id: {booking_id}')
        print(f'user: {request.user}')

        booking = BookingRequest.objects.get(id=booking_id, user=request.user)
        print(f'booking found: {booking.booking_id}')
        print(f'requires_risk_agreement: {booking.requires_risk_agreement}')
        print(f'risk_agreement_signed: {booking.risk_agreement_signed}')

        # 检查是否需要签署风险同意书
        if not booking.requires_risk_agreement:
            print('Error: 预约不需要签署风险同意书')
            return Response({'error': '该预约不需要签署风险同意书'}, status=status.HTTP_400_BAD_REQUEST)

        # 检查是否已经签署
        if booking.risk_agreement_signed:
            print('Error: 已经签署过风险同意书')
            return Response({'error': '已经签署过风险同意书'}, status=status.HTTP_400_BAD_REQUEST)

        # 检查是否有签名记录（使用first()而不是get()，避免多条记录异常）
        signature = RiskAgreementSignature.objects.filter(booking=booking).first()
        print(f'signature found: {signature is not None}')

        if not signature:
            print('Error: 请先完成移动端签名')
            return Response({'error': '请先完成移动端签名'}, status=status.HTTP_400_BAD_REQUEST)

        print('All checks passed, updating booking...')
        # 更新预约状态
        booking.risk_agreement_signed = True
        booking.save()
        print('booking updated successfully')
        
        # 获取客户端信息
        ip_address = request.META.get('REMOTE_ADDR', '127.0.0.1')
        user_agent = request.META.get('HTTP_USER_AGENT', '')
        
        # 记录审计日志
        AuditLog.objects.create(
            user=request.user,
            action='CONFIRM_SIGN',
            model_name='RiskAgreementSignature',
            object_id=str(signature.id),
            object_repr=str(signature),
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        # 记录用户操作
        log_user_action(request.user, 'CONFIRM_RISK_AGREEMENT', f'确认风险同意书签署 - 预约ID: {booking_id}', request)
        
        # 签署完成后，继续审批流程
        try:
            if check_auto_approval(booking):
                booking.status = 'APPROVED'
                booking.save()
                log_user_action(request.user, 'AUTO_APPROVE_AFTER_RISK_CONFIRM', f'风险同意书确认后自动审批 {booking.booking_id}', request)
            else:
                send_booking_notification(booking)
        except Exception as e:
            # 如果审批流程出错，不影响签署成功
            print(f"审批流程处理出错: {e}")
        
        # 发送通知给相关人员
        try:
            send_risk_agreement_notification(booking)
        except Exception as e:
            # 如果通知发送出错，不影响签署成功
            print(f"通知发送出错: {e}")

        print('=== confirm_risk_agreement completed successfully ===')
        return Response({
            'message': '风险同意书签署成功',
            'signature_id': signature.id
        })
        
    except BookingRequest.DoesNotExist:
        print('Error: 预约不存在或无权限访问')
        return Response({'error': '预约不存在或无权限访问'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        print('=== Exception in confirm_risk_agreement ===')
        print('Error:', str(e))
        print('Traceback:', traceback.format_exc())
        return Response({'error': f'确认风险同意书失败: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class RiskAgreementSignatureListView(generics.ListAPIView):
    """签名记录列表"""
    serializer_class = RiskAgreementSignatureSerializer
    permission_classes = [RoleBasedPermission]
    pagination_class = StandardResultsSetPagination
    
    def get_queryset(self):
        user = self.request.user
        queryset = RiskAgreementSignature.objects.select_related('user', 'agreement', 'booking', 'booking__equipment')
        
        # 根据角色过滤
        if user.role == 'STUDENT':
            queryset = queryset.filter(user=user)
        elif user.role in ['LAB_ADMIN', 'SYS_ADMIN', 'ADMIN']:
            # 管理员可以查看所有记录
            pass
        else:
            # 教师只能查看自己指导的学生的签名记录
            queryset = queryset.filter(booking__supervisor=user)
        
        # 搜索过滤
        user_search = self.request.query_params.get('user', None)
        if user_search:
            queryset = queryset.filter(
                Q(user__username__icontains=user_search) |
                Q(user__first_name__icontains=user_search) |
                Q(user__last_name__icontains=user_search)
            )
        
        equipment_search = self.request.query_params.get('equipment', None)
        if equipment_search:
            queryset = queryset.filter(booking__equipment__name__icontains=equipment_search)
        
        # 日期范围过滤
        start_date = self.request.query_params.get('start_date', None)
        end_date = self.request.query_params.get('end_date', None)
        if start_date:
            queryset = queryset.filter(signed_at__date__gte=start_date)
        if end_date:
            queryset = queryset.filter(signed_at__date__lte=end_date)
        
        return queryset.order_by('-signed_at')

@api_view(['DELETE'])
@permission_classes([RoleBasedPermission])
def delete_signature(request, signature_id):
    """删除签名记录 - 需要双重管理员权限"""
    try:
        # 只有系统管理员和实验室管理员可以删除
        if request.user.role not in ['SYS_ADMIN', 'LAB_ADMIN']:
            return Response({'error': '权限不足，需要管理员权限'}, status=status.HTTP_403_FORBIDDEN)
        
        signature = RiskAgreementSignature.objects.get(id=signature_id)
        
        # 检查双重确认
        confirm_code = request.data.get('confirm_code')
        if not confirm_code or confirm_code != 'DELETE_SIGNATURE_CONFIRM':
            return Response({'error': '请提供确认码'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 记录删除操作
        ip_address = request.META.get('REMOTE_ADDR', '127.0.0.1')
        user_agent = request.META.get('HTTP_USER_AGENT', '')
        
        AuditLog.objects.create(
            user=request.user,
            action='DELETE',
            model_name='RiskAgreementSignature',
            object_id=str(signature.id),
            object_repr=str(signature),
            changes={'deleted_by': request.user.real_name, 'reason': request.data.get('reason', '')},
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        signature.delete()
        
        log_user_action(request.user, 'DELETE_SIGNATURE', f'删除签名记录 {signature_id}', request)
        
        return Response({'message': '签名记录已删除'})
    except RiskAgreementSignature.DoesNotExist:
        return Response({'error': '签名记录不存在'}, status=status.HTTP_404_NOT_FOUND)

class AuditLogListView(generics.ListAPIView):
    """审计日志列表"""
    serializer_class = AuditLogSerializer
    permission_classes = [RoleBasedPermission]
    
    def get_queryset(self):
        # 只有管理员可以查看审计日志
        if self.request.user.role not in ['SYS_ADMIN', 'LAB_ADMIN', 'ADMIN']:
            return AuditLog.objects.none()
        
        queryset = AuditLog.objects.select_related('user').order_by('-created_at')
        
        # 支持按模型名称过滤
        model_name = self.request.query_params.get('model_name')
        if model_name:
            queryset = queryset.filter(model_name=model_name)
        
        # 支持按操作类型过滤
        action = self.request.query_params.get('action')
        if action:
            queryset = queryset.filter(action=action)
        
        return queryset

def send_risk_agreement_notification(booking):
    """发送风险同意书签署通知"""
    from apps.system_admin.models import SystemMessage
    
    # 获取通知对象
    recipients = []
    
    # 添加指导教师
    if booking.supervisor:
        recipients.append(booking.supervisor)
    
    # 添加实验室管理员
    if booking.equipment and booking.equipment.laboratory.manager:
        recipients.append(booking.equipment.laboratory.manager)
    elif booking.laboratory and booking.laboratory.manager:
        recipients.append(booking.laboratory.manager)
    
    # 添加系统管理员
    from apps.authentication.models import User
    sys_admins = User.objects.filter(role='SYS_ADMIN', is_active=True)
    recipients.extend(sys_admins)
    
    # 去重
    recipients = list(set(recipients))
    
    # 发送消息
    message_content = f"学生 {booking.user.real_name} 已签署高风险设备使用风险同意书。\n预约编号：{booking.booking_id}\n设备：{booking.equipment.name if booking.equipment else booking.laboratory.name}\n签署时间：{timezone.now().strftime('%Y-%m-%d %H:%M:%S')}"
    
    for recipient in recipients:
        SystemMessage.objects.create(
            recipient=recipient,
            title='风险同意书签署通知',
            content=message_content,
            message_type='RISK_AGREEMENT'
        )

# 实验室预约相关API
@api_view(['GET'])
@permission_classes([RoleBasedPermission])
def laboratory_bookings(request):
    """获取实验室预约列表"""
    try:
        # 获取查询参数
        laboratory_id = request.GET.get('laboratory_id')
        status_filter = request.GET.get('status', '')
        date_filter = request.GET.get('date', '')
        
        # 构建查询
        queryset = BookingRequest.objects.filter(laboratory__isnull=False)
        
        # 根据角色过滤
        user = request.user
        if user.role == 'STUDENT':
            queryset = queryset.filter(user=user)
        elif user.role == 'LAB_ADMIN':
            # 实验室管理员只能看到管理的实验室
            managed_labs = user.managed_labs.all()
            queryset = queryset.filter(laboratory__in=managed_labs)
        # 教师和系统管理员可以看到所有实验室预约
        
        # 实验室过滤
        if laboratory_id:
            queryset = queryset.filter(laboratory_id=laboratory_id)
        
        # 状态过滤
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        # 日期过滤
        if date_filter:
            from datetime import datetime
            try:
                filter_date = datetime.strptime(date_filter, '%Y-%m-%d').date()
                queryset = queryset.filter(start_time__date=filter_date)
            except ValueError:
                pass
        
        # 排序和序列化
        queryset = queryset.select_related('user', 'laboratory', 'supervisor').order_by('-created_at')
        serializer = BookingRequestSerializer(queryset, many=True)
        
        return Response({'results': serializer.data})
    except Exception as error:
        return Response({'error': str(error)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([RoleBasedPermission])
def cancel_laboratory_booking(request, booking_id):
    """取消实验室预约"""
    try:
        # 获取预约
        booking = BookingRequest.objects.get(id=booking_id, laboratory__isnull=False)
        
        # 权限检查
        if request.user.role == 'STUDENT' and booking.user != request.user:
            return Response({'error': '只能取消自己的预约'}, status=status.HTTP_403_FORBIDDEN)
        elif request.user.role == 'LAB_ADMIN':
            # 实验室管理员只能取消管理实验室的预约
            if booking.laboratory not in request.user.managed_labs.all():
                return Response({'error': '权限不足'}, status=status.HTTP_403_FORBIDDEN)
        
        # 状态检查
        if booking.status not in ['PENDING', 'APPROVED']:
            return Response({'error': '该预约无法取消'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 时间检查（提前1小时取消）
        if booking.start_time <= timezone.now() + timezone.timedelta(hours=1):
            if request.user.role not in ['LAB_ADMIN', 'SYS_ADMIN']:
                return Response({'error': '开始前1小时内无法取消预约'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 取消预约
        booking.status = 'CANCELLED'
        booking.save()
        
        # 记录日志
        log_user_action(request.user, 'CANCEL_LAB_BOOKING', f'取消实验室预约 {booking.booking_id}', request)
        
        return Response({'message': '实验室预约已取消'})
    except BookingRequest.DoesNotExist:
        return Response({'error': '预约不存在'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['GET'])
@permission_classes([RoleBasedPermission])
def laboratory_schedule(request, laboratory_id):
    """获取实验室预约时间表"""
    try:
        from apps.equipment.models import Laboratory
        from datetime import datetime, timedelta
        
        # 获取实验室
        laboratory = Laboratory.objects.get(id=laboratory_id, is_active=True)
        
        # 获取日期范围（默认未来7天）
        start_date = request.GET.get('start_date')
        end_date = request.GET.get('end_date')
        
        if start_date:
            start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
        else:
            start_date = timezone.now().date()
        
        if end_date:
            end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
        else:
            end_date = start_date + timedelta(days=7)
        
        # 获取预约记录
        bookings = BookingRequest.objects.filter(
            laboratory=laboratory,
            status__in=['APPROVED', 'PENDING'],
            start_time__date__gte=start_date,
            start_time__date__lte=end_date
        ).select_related('user').order_by('start_time')
        
        # 构建时间表数据
        schedule_data = []
        for booking in bookings:
            schedule_data.append({
                'id': booking.id,
                'booking_id': booking.booking_id,
                'user_name': booking.user.real_name,
                'project_name': booking.project_name,
                'start_time': booking.start_time,
                'end_time': booking.end_time,
                'participant_count': booking.participant_count,
                'status': booking.status,
                'status_display': booking.get_status_display()
            })
        
        return Response({
            'laboratory': {
                'id': laboratory.id,
                'name': laboratory.name,
                'capacity': laboratory.capacity,
                'lab_type': laboratory.lab_type
            },
            'schedule': schedule_data,
            'date_range': {
                'start_date': start_date,
                'end_date': end_date
            }
        })
    except Laboratory.DoesNotExist:
        return Response({'error': '实验室不存在'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def check_booking_conflict(request):
    """检查预约冲突"""
    from .utils import check_booking_conflicts, validate_booking_time
    from datetime import datetime
    from django.utils import timezone
    import pytz
    
    try:
        data = request.data
        equipment_id = data.get('equipment')
        laboratory_id = data.get('laboratory')
        start_time_str = data.get('start_time')
        end_time_str = data.get('end_time')
        exclude_booking_id = data.get('exclude_booking_id')
        
        if not start_time_str or not end_time_str:
            return Response({'error': '请提供开始时间和结束时间'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 解析时间
        tz = pytz.timezone('Asia/Shanghai')
        start_time = datetime.fromisoformat(start_time_str.replace('Z', '+00:00'))
        end_time = datetime.fromisoformat(end_time_str.replace('Z', '+00:00'))
        
        # 转换为本地时区
        if start_time.tzinfo is None:
            start_time = tz.localize(start_time)
        if end_time.tzinfo is None:
            end_time = tz.localize(end_time)
        
        equipment = None
        laboratory = None
        
        # 获取设备或实验室对象
        if equipment_id:
            from apps.equipment.models import Equipment
            try:
                equipment = Equipment.objects.get(id=equipment_id)
            except Equipment.DoesNotExist:
                return Response({'error': '设备不存在'}, status=status.HTTP_404_NOT_FOUND)
        
        if laboratory_id:
            try:
                laboratory = Laboratory.objects.get(id=laboratory_id)
            except Laboratory.DoesNotExist:
                return Response({'error': '实验室不存在'}, status=status.HTTP_404_NOT_FOUND)
        
        # 验证时间合理性
        time_validation = validate_booking_time(start_time, end_time, equipment, laboratory)
        
        # 检查冲突
        conflict_result = check_booking_conflicts(
            equipment=equipment,
            laboratory=laboratory,
            start_time=start_time,
            end_time=end_time,
            exclude_booking_id=exclude_booking_id
        )
        
        # 如果是实验室预约，还要检查容量
        capacity_ok = True
        capacity_info = {}
        if laboratory:
            from .utils import check_laboratory_capacity
            participant_count = data.get('participant_count', 1)
            capacity_ok = check_laboratory_capacity(
                laboratory, start_time, end_time, participant_count, exclude_booking_id
            )
            capacity_info = {
                'capacity_sufficient': capacity_ok,
                'laboratory_capacity': laboratory.capacity,
                'requested_participants': participant_count
            }
        
        return Response({
            'time_validation': time_validation,
            'conflict_check': conflict_result,
            'capacity_check': capacity_info,
            'can_book': time_validation['is_valid'] and not conflict_result['has_conflict'] and capacity_ok
        })
        
    except Exception as e:
        return Response({'error': f'检查失败: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_available_slots(request):
    """获取可用时间段"""
    from .utils import get_available_time_slots
    from datetime import datetime
    
    try:
        equipment_id = request.GET.get('equipment')
        laboratory_id = request.GET.get('laboratory')
        date_str = request.GET.get('date')
        duration_hours = float(request.GET.get('duration_hours', 2))
        
        if not date_str:
            return Response({'error': '请提供日期'}, status=status.HTTP_400_BAD_REQUEST)
        
        date = datetime.strptime(date_str, '%Y-%m-%d').date()
        
        equipment = None
        laboratory = None
        
        if equipment_id:
            from apps.equipment.models import Equipment
            try:
                equipment = Equipment.objects.get(id=equipment_id)
            except Equipment.DoesNotExist:
                return Response({'error': '设备不存在'}, status=status.HTTP_404_NOT_FOUND)
        
        if laboratory_id:
            try:
                laboratory = Laboratory.objects.get(id=laboratory_id)
            except Laboratory.DoesNotExist:
                return Response({'error': '实验室不存在'}, status=status.HTTP_404_NOT_FOUND)
        
        slots = get_available_time_slots(equipment, laboratory, date, duration_hours)
        
        return Response({
            'date': date,
            'duration_hours': duration_hours,
            'available_slots': slots,
            'total_slots': len(slots)
        })
        
    except Exception as e:
        return Response({'error': f'获取可用时间段失败: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_booking_stats(request):
    """获取预约统计"""
    from .utils import get_booking_statistics
    from datetime import datetime
    
    try:
        equipment_id = request.GET.get('equipment')
        laboratory_id = request.GET.get('laboratory')
        start_date_str = request.GET.get('start_date')
        end_date_str = request.GET.get('end_date')
        
        equipment = None
        laboratory = None
        start_date = None
        end_date = None
        
        if equipment_id:
            from apps.equipment.models import Equipment
            try:
                equipment = Equipment.objects.get(id=equipment_id)
            except Equipment.DoesNotExist:
                return Response({'error': '设备不存在'}, status=status.HTTP_404_NOT_FOUND)
        
        if laboratory_id:
            try:
                laboratory = Laboratory.objects.get(id=laboratory_id)
            except Laboratory.DoesNotExist:
                return Response({'error': '实验室不存在'}, status=status.HTTP_404_NOT_FOUND)
        
        if start_date_str:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
        
        if end_date_str:
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
        
        stats = get_booking_statistics(equipment, laboratory, start_date, end_date)
        
        return Response(stats)
        
    except Exception as e:
        return Response({'error': f'获取统计失败: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class LaboratoryFeedbackListCreateView(generics.ListCreateAPIView):
    """实验室反馈列表和创建视图"""
    serializer_class = LaboratoryFeedbackSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = LaboratoryFeedback.objects.select_related('booking', 'booking__laboratory', 'user')
        
        # 权限过滤
        if self.request.user.role == 'STUDENT':
            queryset = queryset.filter(user=self.request.user)  # 学生只能看自己的反馈
        elif self.request.user.role == 'TEACHER':
            # 教师可以看指导的学生的反馈
            queryset = queryset.filter(
                models.Q(user=self.request.user) |
                models.Q(booking__supervisor=self.request.user)
            )
        elif self.request.user.role == 'LAB_ADMIN':
            # 实验室管理员可以看管理实验室的反馈
            managed_labs = Laboratory.objects.filter(manager=self.request.user)
            queryset = queryset.filter(booking__laboratory__in=managed_labs)
        # SYS_ADMIN可以看所有反馈
        
        # 筛选参数
        laboratory_id = self.request.query_params.get('laboratory')
        if laboratory_id:
            queryset = queryset.filter(booking__laboratory_id=laboratory_id)
        
        rating_filter = self.request.query_params.get('rating')
        if rating_filter:
            queryset = queryset.filter(overall_satisfaction=rating_filter)
        
        needs_maintenance = self.request.query_params.get('needs_maintenance')
        if needs_maintenance == 'true':
            queryset = queryset.filter(needs_maintenance=True)
        
        return queryset.order_by('-created_at')
    
    def perform_create(self, serializer):
        booking = serializer.validated_data['booking']
        
        # 验证预约是否属于当前用户
        if booking.user != self.request.user:
            raise serializers.ValidationError('只能为自己的预约提交反馈')
        
        # 验证预约是否已完成
        if booking.status != 'COMPLETED':
            raise serializers.ValidationError('只能为已完成的预约提交反馈')
        
        # 验证是否已提交过反馈
        if LaboratoryFeedback.objects.filter(booking=booking).exists():
            raise serializers.ValidationError('该预约已提交过反馈')
        
        serializer.save(user=self.request.user)
        
        # 记录审计日志
        log_audit_action(
            self.request.user, 'CREATE_LAB_FEEDBACK',
            f'提交实验室反馈 - 预约:{booking.booking_id}',
            {'booking_id': booking.booking_id, 'laboratory': booking.laboratory.name if booking.laboratory else None}
        )

class LaboratoryFeedbackDetailView(generics.RetrieveUpdateDestroyAPIView):
    """实验室反馈详情视图"""
    serializer_class = LaboratoryFeedbackSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = LaboratoryFeedback.objects.select_related('booking', 'booking__laboratory', 'user')
        
        # 权限过滤
        if self.request.user.role == 'STUDENT':
            queryset = queryset.filter(user=self.request.user)
        elif self.request.user.role == 'TEACHER':
            queryset = queryset.filter(
                models.Q(user=self.request.user) |
                models.Q(booking__supervisor=self.request.user)
            )
        elif self.request.user.role == 'LAB_ADMIN':
            managed_labs = Laboratory.objects.filter(manager=self.request.user)
            queryset = queryset.filter(booking__laboratory__in=managed_labs)
        
        return queryset
    
    def perform_update(self, serializer):
        # 只有反馈提交者可以修改
        if serializer.instance.user != self.request.user:
            raise serializers.ValidationError('只能修改自己提交的反馈')
        
        serializer.save()
        
        # 记录审计日志
        log_audit_action(
            self.request.user, 'UPDATE_LAB_FEEDBACK',
            f'更新实验室反馈 - ID:{serializer.instance.id}',
            {'feedback_id': serializer.instance.id}
        )
    
    def perform_destroy(self, instance):
        # 只有反馈提交者或管理员可以删除
        if instance.user != self.request.user and self.request.user.role != 'SYS_ADMIN':
            raise serializers.ValidationError('无权删除此反馈')
        
        # 记录审计日志
        log_audit_action(
            self.request.user, 'DELETE_LAB_FEEDBACK',
            f'删除实验室反馈 - ID:{instance.id}',
            {'feedback_id': instance.id, 'booking_id': instance.booking.booking_id}
        )
        
        instance.delete()

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def laboratory_feedback_stats(request, laboratory_id):
    """实验室反馈统计"""
    try:
        laboratory = Laboratory.objects.get(id=laboratory_id)
        
        # 权限检查
        if request.user.role == 'LAB_ADMIN':
            if laboratory.manager != request.user:
                return Response({'error': '无权查看此实验室统计'}, status=status.HTTP_403_FORBIDDEN)
        elif request.user.role not in ['SYS_ADMIN']:
            return Response({'error': '无权查看统计信息'}, status=status.HTTP_403_FORBIDDEN)
        
        # 获取反馈数据
        feedbacks = LaboratoryFeedback.objects.filter(booking__laboratory=laboratory)
        
        if not feedbacks.exists():
            return Response({
                'laboratory': {'id': laboratory.id, 'name': laboratory.name},
                'total_feedbacks': 0,
                'average_ratings': {},
                'maintenance_requests': 0,
                'recent_feedbacks': []
            })
        
        # 计算平均评分
        avg_ratings = feedbacks.aggregate(
            environment=models.Avg('environment_rating'),
            equipment_availability=models.Avg('equipment_availability'),
            cleanliness=models.Avg('cleanliness_rating'),
            safety=models.Avg('safety_rating'),
            overall=models.Avg('overall_satisfaction')
        )
        
        # 维护请求统计
        maintenance_requests = feedbacks.filter(needs_maintenance=True).count()
        
        # 最近反馈
        recent_feedbacks = feedbacks.order_by('-created_at')[:5]
        recent_data = []
        for feedback in recent_feedbacks:
            recent_data.append({
                'id': feedback.id,
                'user_name': feedback.user.real_name if not feedback.is_anonymous else '匿名用户',
                'overall_satisfaction': feedback.overall_satisfaction,
                'overall_satisfaction_display': feedback.get_overall_satisfaction_display(),
                'feedback_content': feedback.feedback_content[:100] + '...' if len(feedback.feedback_content) > 100 else feedback.feedback_content,
                'needs_maintenance': feedback.needs_maintenance,
                'created_at': feedback.created_at
            })
        
        return Response({
            'laboratory': {'id': laboratory.id, 'name': laboratory.name},
            'total_feedbacks': feedbacks.count(),
            'average_ratings': {
                'environment': round(avg_ratings['environment'] or 0, 1),
                'equipment_availability': round(avg_ratings['equipment_availability'] or 0, 1),
                'cleanliness': round(avg_ratings['cleanliness'] or 0, 1),
                'safety': round(avg_ratings['safety'] or 0, 1),
                'overall': round(avg_ratings['overall'] or 0, 1)
            },
            'maintenance_requests': maintenance_requests,
            'recent_feedbacks': recent_data
        })
    
    except Laboratory.DoesNotExist:
        return Response({'error': '实验室不存在'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def check_booking_conflict(request):
    """检查预约冲突"""
    from .utils import check_booking_conflicts, validate_booking_time
    from datetime import datetime
    from django.utils import timezone
    import pytz
    
    try:
        data = request.data
        equipment_id = data.get('equipment')
        laboratory_id = data.get('laboratory')
        start_time_str = data.get('start_time')
        end_time_str = data.get('end_time')
        exclude_booking_id = data.get('exclude_booking_id')
        
        if not start_time_str or not end_time_str:
            return Response({'error': '请提供开始时间和结束时间'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 解析时间
        tz = pytz.timezone('Asia/Shanghai')
        start_time = datetime.fromisoformat(start_time_str.replace('Z', '+00:00'))
        end_time = datetime.fromisoformat(end_time_str.replace('Z', '+00:00'))
        
        # 转换为本地时区
        if start_time.tzinfo is None:
            start_time = tz.localize(start_time)
        if end_time.tzinfo is None:
            end_time = tz.localize(end_time)
        
        equipment = None
        laboratory = None
        
        # 获取设备或实验室对象
        if equipment_id:
            from apps.equipment.models import Equipment
            try:
                equipment = Equipment.objects.get(id=equipment_id)
            except Equipment.DoesNotExist:
                return Response({'error': '设备不存在'}, status=status.HTTP_404_NOT_FOUND)
        
        if laboratory_id:
            try:
                laboratory = Laboratory.objects.get(id=laboratory_id)
            except Laboratory.DoesNotExist:
                return Response({'error': '实验室不存在'}, status=status.HTTP_404_NOT_FOUND)
        
        # 验证时间合理性
        time_validation = validate_booking_time(start_time, end_time, equipment, laboratory)
        
        # 检查冲突
        conflict_result = check_booking_conflicts(
            equipment=equipment,
            laboratory=laboratory,
            start_time=start_time,
            end_time=end_time,
            exclude_booking_id=exclude_booking_id
        )
        
        # 如果是实验室预约，还要检查容量
        capacity_ok = True
        capacity_info = {}
        if laboratory:
            from .utils import check_laboratory_capacity
            participant_count = data.get('participant_count', 1)
            capacity_ok = check_laboratory_capacity(
                laboratory, start_time, end_time, participant_count, exclude_booking_id
            )
            capacity_info = {
                'capacity_sufficient': capacity_ok,
                'laboratory_capacity': laboratory.capacity,
                'requested_participants': participant_count
            }
        
        return Response({
            'time_validation': time_validation,
            'conflict_check': conflict_result,
            'capacity_check': capacity_info,
            'can_book': time_validation['is_valid'] and not conflict_result['has_conflict'] and capacity_ok
        })
        
    except Exception as e:
        return Response({'error': f'检查失败: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_available_slots(request):
    """获取可用时间段"""
    from .utils import get_available_time_slots
    from datetime import datetime
    
    try:
        equipment_id = request.GET.get('equipment')
        laboratory_id = request.GET.get('laboratory')
        date_str = request.GET.get('date')
        duration_hours = float(request.GET.get('duration_hours', 2))
        
        if not date_str:
            return Response({'error': '请提供日期'}, status=status.HTTP_400_BAD_REQUEST)
        
        date = datetime.strptime(date_str, '%Y-%m-%d').date()
        
        equipment = None
        laboratory = None
        
        if equipment_id:
            from apps.equipment.models import Equipment
            try:
                equipment = Equipment.objects.get(id=equipment_id)
            except Equipment.DoesNotExist:
                return Response({'error': '设备不存在'}, status=status.HTTP_404_NOT_FOUND)
        
        if laboratory_id:
            try:
                laboratory = Laboratory.objects.get(id=laboratory_id)
            except Laboratory.DoesNotExist:
                return Response({'error': '实验室不存在'}, status=status.HTTP_404_NOT_FOUND)
        
        slots = get_available_time_slots(equipment, laboratory, date, duration_hours)
        
        return Response({
            'date': date,
            'duration_hours': duration_hours,
            'available_slots': slots,
            'total_slots': len(slots)
        })
        
    except Exception as e:
        return Response({'error': f'获取可用时间段失败: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_booking_stats(request):
    """获取预约统计"""
    from .utils import get_booking_statistics
    from datetime import datetime
    
    try:
        equipment_id = request.GET.get('equipment')
        laboratory_id = request.GET.get('laboratory')
        start_date_str = request.GET.get('start_date')
        end_date_str = request.GET.get('end_date')
        
        equipment = None
        laboratory = None
        start_date = None
        end_date = None
        
        if equipment_id:
            from apps.equipment.models import Equipment
            try:
                equipment = Equipment.objects.get(id=equipment_id)
            except Equipment.DoesNotExist:
                return Response({'error': '设备不存在'}, status=status.HTTP_404_NOT_FOUND)
        
        if laboratory_id:
            try:
                laboratory = Laboratory.objects.get(id=laboratory_id)
            except Laboratory.DoesNotExist:
                return Response({'error': '实验室不存在'}, status=status.HTTP_404_NOT_FOUND)
        
        if start_date_str:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
        
        if end_date_str:
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
        
        stats = get_booking_statistics(equipment, laboratory, start_date, end_date)
        
        return Response(stats)
        
    except Exception as e:
        return Response({'error': f'获取统计失败: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_approval_workflow(request, booking_id):
    """获取预约审批工作流"""
    from .utils import get_approval_workflow
    
    try:
        booking = BookingRequest.objects.get(id=booking_id)
        
        # 检查权限 - 只有相关用户可以查看工作流
        user = request.user
        if user.role == 'STUDENT' and booking.user != user:
            return Response({'error': '权限不足'}, status=status.HTTP_403_FORBIDDEN)
        elif user.role == 'TEACHER' and booking.supervisor != user:
            return Response({'error': '权限不足'}, status=status.HTTP_403_FORBIDDEN)
        elif user.role == 'LAB_ADMIN':
            # 实验室管理员只能查看管理实验室的预约
            can_view = False
            if booking.laboratory and booking.laboratory.manager == user:
                can_view = True
            elif booking.equipment and booking.equipment.laboratory and booking.equipment.laboratory.manager == user:
                can_view = True
            
            if not can_view:
                return Response({'error': '权限不足'}, status=status.HTTP_403_FORBIDDEN)
        
        workflow = get_approval_workflow(booking)
        return Response(workflow)
        
    except BookingRequest.DoesNotExist:
        return Response({'error': '预约不存在'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': f'获取审批工作流失败: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def check_approval_permissions(request, booking_id):
    """检查用户对预约的审批权限"""
    from .utils import check_approval_permissions
    
    try:
        booking = BookingRequest.objects.get(id=booking_id)
        permissions_info = check_approval_permissions(request.user, booking)
        return Response({'permissions': permissions_info})
        
    except BookingRequest.DoesNotExist:
        return Response({'error': '预约不存在'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': f'检查审批权限失败: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
def verify_booking_for_signature(request):
    """验证用户身份，用于高风险设备预约流程签名（只需要验证用户存在）"""
    from apps.equipment.models import Equipment
    from apps.authentication.models import User
    from .models import BookingRequest
    from django.utils import timezone

    qr_data = request.data.get('qr_data')
    real_name = request.data.get('real_name')

    if not qr_data or not real_name:
        return Response({'success': False, 'error': '缺少参数'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        # 解析设备信息
        parts = qr_data.split(':')
        if len(parts) != 3:
            return Response({'success': False, 'error': '二维码格式错误'}, status=status.HTTP_400_BAD_REQUEST)

        _, equipment_id, qr_code = parts
        equipment = Equipment.objects.get(id=equipment_id, qr_code=qr_code)

        # 调试：输出查询信息
        print(f"=== VERIFY FOR SIGNATURE ===")
        print(f"Real name: '{real_name}'")
        print(f"Equipment: {equipment.name} (ID: {equipment_id})")

        # 验证用户是否存在（只需要验证用户存在，不验证预约记录）
        matching_users = User.objects.filter(real_name=real_name)
        print(f"Found {matching_users.count()} users with real_name='{real_name}'")

        if matching_users.count() == 0:
            print(f"User not found")
            return Response({
                'success': False,
                'error': f'未找到姓名为 "{real_name}" 的用户。请检查输入的姓名是否正确。'
            }, status=status.HTTP_404_NOT_FOUND)

        # 尝试查找该用户的该设备的预约记录（可选）
        booking = BookingRequest.objects.filter(
            user__real_name=real_name,
            equipment=equipment
        ).order_by('-created_at').first()

        print(f"Booking found: {booking.booking_id if booking else 'None (user may not have booked yet)'}")

        # 重要：在预约流程中，不要求用户已有预约记录
        # 因为用户可能正在创建预约的过程中
        # 验证的目的是确认用户身份，设备信息从二维码获取

        # 构建返回数据（如果有预约记录则包含预约信息，否则只包含设备信息）
        equipment_data = {
            'id': equipment.id,
            'name': equipment.name,
            'model': equipment.model,
            'location': equipment.location,
            'status': equipment.status,
            'category': {
                'id': equipment.category.id,
                'name': equipment.category.name,
                'is_high_risk': equipment.category.is_high_risk
            },
            'safety_notice': equipment.safety_notice
        }

        booking_data = None
        if booking:
            booking_data = {
                'booking_id': booking.booking_id,
                'status': booking.status,
                'start_time': booking.start_time.isoformat(),
                'end_time': booking.end_time.isoformat(),
                'user_name': booking.user.real_name
            }

        # 判断是否可以开始使用和归还（预约流程中这些字段主要用于显示）
        now = timezone.now()
        can_start_use = False
        can_return = False

        if booking:
            can_start_use = (
                booking.status == 'APPROVED' and
                booking.start_time <= now <= booking.end_time
            )
            can_return = (
                booking.status == 'APPROVED' and
                booking.start_time <= now <= booking.end_time
            )

        return Response({
            'success': True,
            'equipment': equipment_data,
            'booking': booking_data,
            'can_start_use': can_start_use,
            'can_return': can_return
        })

    except Equipment.DoesNotExist:
        return Response({'success': False, 'error': '设备不存在或二维码无效'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        import traceback
        traceback.print_exc()
        return Response({'success': False, 'error': f'验证失败: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def generate_mobile_signature_qr(request, booking_id):
    """生成移动端签名二维码"""
    from .models import MobileSignatureSession, RiskAgreement
    import uuid
    from django.utils import timezone
    from datetime import timedelta
    from django.http import HttpRequest

    try:
        # 获取预约
        booking = BookingRequest.objects.get(id=booking_id)

        # 检查权限 - 只有预约用户或管理员可以生成二维码
        if request.user.role == 'STUDENT' and booking.user != request.user:
            return Response({'error': '权限不足'}, status=status.HTTP_403_FORBIDDEN)

        # 获取签名类型（风险同意书或归还确认）
        signature_type = request.data.get('signature_type', 'RISK_AGREEMENT')

        # 生成唯一token
        token = str(uuid.uuid4()).replace('-', '')

        # 设置过期时间（30分钟）
        expires_at = timezone.now() + timedelta(minutes=30)

        # 获取客户端IP
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip_address = x_forwarded_for.split(',')[0]
        else:
            ip_address = request.META.get('REMOTE_ADDR')

        # 创建签名会话
        session = MobileSignatureSession.objects.create(
            booking=booking,
            user=booking.user,
            token=token,
            signature_type=signature_type,
            expires_at=expires_at,
            ip_address=ip_address,
            user_agent=request.META.get('HTTP_USER_AGENT', '')[:500]  # 限制长度
        )

        # 构建二维码URL - 使用设备验证页面
        # 直接跳转到移动端验证页面，格式：/mobile-verify/?qr_data=equipment:{id}:{uuid}&type=booking
        if booking.equipment:
            # 使用设备二维码格式
            qr_data = f"equipment:{booking.equipment.id}:{booking.equipment.qr_code}"

            # 检查是否是localhost或127.0.0.1，如果是，尝试使用Referer或X-Forwarded-Host
            host = request.get_host()
            if 'localhost' in host or '127.0.0.1' in host:
                # 尝试从请求头中获取实际域名
                referer = request.META.get('HTTP_REFERER', '')
                if referer:
                    # 从Referer中提取域名
                    from urllib.parse import urlparse
                    parsed = urlparse(referer)
                    # 只取netloc（域名+端口），不包含协议
                    host = parsed.netloc
                    protocol = 'https' if parsed.scheme == 'https' else 'http'
                else:
                    # 使用X-Forwarded-Host头
                    forwarded_host = request.META.get('HTTP_X_FORWARDED_HOST')
                    if forwarded_host:
                        host = forwarded_host
                    protocol = 'https' if request.is_secure() else 'http'
            else:
                # 正常情况，使用当前请求的协议和主机
                protocol = 'https' if request.is_secure() else 'http'

            # 添加 type=booking 参数和 token 参数，token用于移动端签名时更新session状态
            qr_code_url = f"/mobile-verify/?qr_data={qr_data}&type=booking&token={token}"
        else:
            # 如果没有设备，使用原有的移动端签名URL
            qr_code_url = f"/booking/mobile-sign/{token}/"

        # 返回二维码信息
        return Response({
            'success': True,
            'token': token,
            'qr_code_url': qr_code_url,
            'expires_at': expires_at.isoformat(),
            'expires_in_minutes': 30,
            'equipment_id': booking.equipment.id if booking.equipment else None,
            'equipment_name': booking.equipment.name if booking.equipment else None,
            'is_booking_flow': True  # 标识这是预约流程
        })

    except BookingRequest.DoesNotExist:
        return Response({'error': '预约不存在'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        import traceback
        traceback.print_exc()
        return Response({'error': f'生成二维码失败: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
def submit_mobile_signature(request):
    """提交移动端签名"""
    from .models import MobileSignatureSession, RiskAgreement, RiskAgreementSignature
    from django.core.files.base import ContentFile
    from django.core.files.images import ImageFile
    from django.conf import settings
    import base64
    import uuid
    import json
    from io import BytesIO
    from PIL import Image

    try:
        # 获取token和签名数据
        token = request.data.get('token')
        signature_data = request.data.get('signature_data')  # 矢量数据
        signature_image_data = request.data.get('signature_image')  # base64图片数据
        user_name = request.data.get('user_name', '').strip()

        if not token:
            return Response({'error': '缺少token'}, status=status.HTTP_400_BAD_REQUEST)

        if not signature_data and not signature_image_data:
            return Response({'error': '缺少签名数据'}, status=status.HTTP_400_BAD_REQUEST)

        # 查找签名会话
        try:
            session = MobileSignatureSession.objects.get(token=token)
        except MobileSignatureSession.DoesNotExist:
            return Response({'error': '无效的二维码'}, status=status.HTTP_400_BAD_REQUEST)

        # 检查会话状态
        if session.status != 'PENDING':
            return Response({'error': f'二维码状态异常: {session.get_status_display()}'}, status=status.HTTP_400_BAD_REQUEST)

        # 检查是否过期
        if session.is_expired:
            session.status = 'EXPIRED'
            session.save()
            return Response({'error': '二维码已过期'}, status=status.HTTP_400_BAD_REQUEST)

        booking = session.booking
        user = session.user

        print('=== submit_mobile_signature ===')
        print(f'token: {token}')
        print(f'booking: {booking.booking_id if booking else None}')
        print(f'user from session: {user}')
        print(f'user_name: {user_name}')

        # 验证用户姓名（如果提供了）
        if user_name and user_name != user.real_name:
            return Response({'error': '姓名不匹配'}, status=status.HTTP_400_BAD_REQUEST)

        # 如果是风险同意书签名
        if session.signature_type == 'RISK_AGREEMENT':
            # 获取当前活跃的风险同意书
            agreement = RiskAgreement.objects.filter(is_active=True).order_by('-version').first()
            if not agreement:
                return Response({'error': '未找到有效的风险同意书'}, status=status.HTTP_404_NOT_FOUND)

            # 处理签名图片
            signature_image = None
            if signature_image_data:
                # 解析base64图片数据
                try:
                    # 移除data:image/png;base64,前缀
                    if ',' in signature_image_data:
                        header, data = signature_image_data.split(',', 1)
                        image_data = base64.b64decode(data)
                    else:
                        image_data = base64.b64decode(signature_image_data)

                    # 生成文件名
                    filename = f"signature_{booking.booking_id}_{int(timezone.now().timestamp())}.png"
                    signature_image = ContentFile(image_data, name=filename)
                except Exception as e:
                    return Response({'error': f'图片处理失败: {str(e)}'}, status=status.HTTP_400_BAD_REQUEST)

            # 检查是否已存在签名记录
            if hasattr(booking, 'risk_signature') and booking.risk_signature:
                # 更新现有签名
                signature = booking.risk_signature
                if signature_image:
                    signature.signature_image.save(filename, signature_image, save=False)
                if signature_data:
                    signature.signature_vector_data = json.loads(signature_data) if isinstance(signature_data, str) else signature_data
                signature.qr_code_token = token
                signature.signed_via_mobile = True
                signature.ip_address = session.ip_address
                signature.user_agent = session.user_agent
                signature.save()
            else:
                # 创建新签名记录
                signature = RiskAgreementSignature.objects.create(
                    booking=booking,
                    agreement=agreement,
                    user=user,
                    signature_vector_data=json.loads(signature_data) if signature_data else {},
                    qr_code_token=token,
                    signed_via_mobile=True,
                    ip_address=session.ip_address,
                    user_agent=session.user_agent
                )
                if signature_image:
                    signature.signature_image.save(filename, signature_image, save=False)

            # 注意：不在这里设置 booking.risk_agreement_signed = True
            # 只有用户点击"确认签署"按钮时，confirm_risk_agreement 函数才会设置这个标记
            # 这保证了用户必须手动确认才能完成整个流程

            # 更新会话状态
            session.status = 'SIGNED'
            session.signed_at = timezone.now()
            session.save()

            return Response({
                'success': True,
                'message': '签名提交成功',
                'signature_id': signature.id
            })

        # 如果是归还确认签名
        elif session.signature_type == 'RETURN_CONFIRM':
            # TODO: 实现归还确认签名的逻辑
            # 这里可以创建一个单独的ReturnConfirmation模型来存储归还确认信息

            # 更新会话状态
            session.status = 'SIGNED'
            session.signed_at = timezone.now()
            session.save()

            return Response({
                'success': True,
                'message': '归还确认签名提交成功'
            })

        else:
            return Response({'error': '不支持的签名类型'}, status=status.HTTP_400_BAD_REQUEST)

    except Exception as e:
        import traceback
        traceback.print_exc()
        return Response({'error': f'提交签名失败: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

def mobile_signature_page(request, token):
    """移动端签名页面"""
    from .models import MobileSignatureSession, RiskAgreement
    from django.shortcuts import render
    from django.http import HttpResponse, HttpResponseRedirect
    from django.urls import reverse

    try:
        # 查找签名会话
        session = MobileSignatureSession.objects.select_related('booking', 'user').get(token=token)

        # 检查是否过期
        if session.is_expired:
            session.status = 'EXPIRED'
            session.save()
            return render(request, 'booking/mobile_signature_expired.html', {
                'message': '二维码已过期，请重新生成'
            })

        # 检查状态
        if session.status == 'SIGNED':
            return render(request, 'booking/mobile_signature_success.html', {
                'message': '已经签名过了',
                'booking': session.booking
            })
        elif session.status == 'CANCELLED':
            return render(request, 'booking/mobile_signature_expired.html', {
                'message': '二维码已取消'
            })

        booking = session.booking
        user = session.user

        # 获取风险同意书内容（如果需要）
        agreement_content = ''
        if session.signature_type == 'RISK_AGREEMENT':
            agreement = RiskAgreement.objects.filter(is_active=True).order_by('-version').first()
            if agreement:
                agreement_content = agreement.content

        # 计算剩余时间（秒）
        from django.utils import timezone
        remaining_seconds = int((session.expires_at - timezone.now()).total_seconds())

        context = {
            'token': token,
            'booking': booking,
            'user': user,
            'signature_type': session.signature_type,
            'agreement_content': agreement_content,
            'remaining_seconds': remaining_seconds,
            'remaining_minutes': int(remaining_seconds / 60)
        }

        return render(request, 'booking/mobile_signature.html', context)

    except MobileSignatureSession.DoesNotExist:
        return render(request, 'booking/mobile_signature_error.html', {
            'error': '无效的二维码'
        })
    except Exception as e:
        import traceback
        traceback.print_exc()
        return render(request, 'booking/mobile_signature_error.html', {
            'error': f'加载失败: {str(e)}'
        })

def mobile_signature_success_page(request):
    """移动端签名成功页面"""
    from django.shortcuts import render
    from django.http import HttpResponse
    import datetime

    context = {
        'success_time': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'message': '风险同意书签署成功！'
    }

    return render(request, 'booking/mobile_signature_success.html', context)

@api_view(['GET'])
def check_signature_status(request, token):
    """检查签名状态"""
    try:
        from .models import MobileSignatureSession
        from django.utils import timezone

        # 查找签名会话
        session = MobileSignatureSession.objects.get(token=token)

        # 检查是否过期
        if session.is_expired:
            return Response({
                'expired': True,
                'signed': False,
                'message': '二维码已过期'
            })

        # 检查状态
        if session.status == 'SIGNED':
            return Response({
                'signed': True,
                'expired': False,
                'message': '已签名'
            })

        # 计算剩余时间
        remaining_seconds = int((session.expires_at - timezone.now()).total_seconds())

        return Response({
            'signed': False,
            'expired': False,
            'remaining_seconds': remaining_seconds,
            'message': '待签名'
        })

    except MobileSignatureSession.DoesNotExist:
        return Response({
            'error': '无效的二维码'
        }, status=404)
    except Exception as e:
        import traceback
        traceback.print_exc()
        return Response({
            'error': f'检查状态失败: {str(e)}'
        }, status=500)