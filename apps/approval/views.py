# 审批流程视图
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django.db.models import Q, Count
from django.utils import timezone
from datetime import datetime, timedelta
from apps.booking.models import BookingRequest, BookingApproval
from apps.booking.serializers import BookingRequestSerializer, BookingApprovalSerializer
from apps.authentication.permissions import IsTeacherOrLabAdmin, RoleBasedPermission
from apps.system_admin.utils import log_user_action

class ApprovalPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100

class PendingApprovalsView(generics.ListAPIView):
    """待审批列表"""
    serializer_class = BookingRequestSerializer
    permission_classes = [IsTeacherOrLabAdmin]
    pagination_class = ApprovalPagination
    
    def get_queryset(self):
        user = self.request.user
        queryset = BookingRequest.objects.filter(status='PENDING')
        
        # 老师和管理员可以审批所有的预约申请
        if user.role == 'TEACHER':
            # 教师可以审批所有待审批的预约
            pass  # 不添加额外过滤条件
        elif user.role == 'LAB_ADMIN':
            # 实验室管理员可以审批所有待审批的预约
            pass  # 不添加额外过滤条件
        
        # 添加搜索功能
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(equipment__name__icontains=search) |
                Q(laboratory__name__icontains=search) |
                Q(project_name__icontains=search)
            )
        
        # 申请人筛选
        applicant = self.request.query_params.get('user__real_name__icontains')
        if applicant:
            queryset = queryset.filter(user__real_name__icontains=applicant)
        
        # 日期范围筛选
        date_gte = self.request.query_params.get('created_at__gte')
        date_lte = self.request.query_params.get('created_at__lte')
        if date_gte:
            queryset = queryset.filter(created_at__gte=date_gte)
        if date_lte:
            queryset = queryset.filter(created_at__lte=date_lte)
        
        return queryset.select_related('user', 'equipment', 'laboratory', 'supervisor').order_by('created_at')

class ApprovalHistoryView(generics.ListAPIView):
    """审批历史"""
    serializer_class = BookingApprovalSerializer
    permission_classes = [IsTeacherOrLabAdmin]
    
    def get_queryset(self):
        user = self.request.user
        return BookingApproval.objects.filter(approver=user).order_by('-created_at')

@api_view(['GET'])
@permission_classes([IsTeacherOrLabAdmin])
def approval_stats(request):
    """获取审批统计数据"""
    user = request.user
    today = timezone.now().date()
    
    # 基础查询集 - 老师和管理员可以看到所有预约的统计
    base_queryset = BookingRequest.objects.all()
    
    if user.role == 'TEACHER':
        # 教师可以看到所有预约的统计
        pass  # 不添加额外过滤条件
    elif user.role == 'LAB_ADMIN':
        # 实验室管理员可以看到所有预约的统计
        pass  # 不添加额外过滤条件
    
    # 统计数据
    stats = {
        'pending': base_queryset.filter(status='PENDING').count(),
        'approved': base_queryset.filter(
            status='APPROVED',
            updated_at__date=today
        ).count(),
        'rejected': base_queryset.filter(
            status='REJECTED',
            updated_at__date=today
        ).count(),
        'total': base_queryset.exclude(status='PENDING').count()
    }
    
    return Response(stats)

@api_view(['POST'])
@permission_classes([IsTeacherOrLabAdmin])
def approve_booking(request, booking_id):
    """审批预约"""
    try:
        booking = BookingRequest.objects.get(id=booking_id, status='PENDING')
        user = request.user
        
        # 确定审批级别
        approval_level = 1 if user.role == 'TEACHER' else 2
        
        # 检查审批权限
        if not _check_approval_permission(booking, user, approval_level):
            return Response({'error': '无权限审批此预约'}, status=status.HTTP_403_FORBIDDEN)
        
        # 检查是否已审批
        existing_approval = BookingApproval.objects.filter(
            booking=booking,
            approval_level=approval_level
        ).first()
        
        if existing_approval:
            return Response({'error': '已经审批过此预约'}, status=status.HTTP_400_BAD_REQUEST)
        
        action = request.data.get('action')  # APPROVE, REJECT, RETURN
        comment = request.data.get('comment', '')
        
        if action not in ['APPROVE', 'REJECT', 'RETURN']:
            return Response({'error': '无效的审批操作'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 创建审批记录
        approval = BookingApproval.objects.create(
            booking=booking,
            approver=user,
            approval_level=approval_level,
            action=action,
            comment=comment
        )
        
        # 更新预约状态
        if action == 'REJECT':
            booking.status = 'REJECTED'
            booking.save()
        elif action == 'APPROVE':
            if approval_level == 1:
                # 教师审批后，需要实验室管理员审批
                if _needs_lab_admin_approval(booking):
                    # 保持PENDING状态，等待实验室管理员审批
                    pass
                else:
                    # 不需要实验室管理员审批，直接通过
                    booking.status = 'APPROVED'
                    booking.save()
            elif approval_level == 2:
                # 实验室管理员审批通过
                booking.status = 'APPROVED'
                booking.save()
        elif action == 'RETURN':
            # 退回给申请人修改
            booking.status = 'PENDING'
            booking.save()
        
        log_user_action(user, 'APPROVE_BOOKING', f'{action} 预约 {booking.booking_id}', request)
        
        return Response({
            'message': f'审批操作完成: {action}',
            'approval': BookingApprovalSerializer(approval).data
        })
        
    except BookingRequest.DoesNotExist:
        return Response({'error': '预约不存在'}, status=status.HTTP_404_NOT_FOUND)

def _check_approval_permission(booking, user, approval_level):
    """检查审批权限"""
    if approval_level == 1:  # 教师审批
        # 教师可以审批所有预约申请
        return user.role == 'TEACHER'
    elif approval_level == 2:  # 实验室管理员审批
        # 实验室管理员可以审批所有预约申请
        return user.role == 'LAB_ADMIN'
    return False

def _needs_lab_admin_approval(booking):
    """判断是否需要实验室管理员审批"""
    # 高风险设备或特定实验室需要实验室管理员审批
    if booking.equipment and booking.equipment.category.is_high_risk:
        return True
    if booking.laboratory and not booking.laboratory.is_open_lab:
        return True
    return False

@api_view(['GET'])
@permission_classes([RoleBasedPermission])
def booking_approval_status(request, booking_id):
    """获取预约审批状态"""
    try:
        booking = BookingRequest.objects.get(id=booking_id)
        
        # 检查查看权限
        if not _can_view_booking(booking, request.user):
            return Response({'error': '无权限查看此预约'}, status=status.HTTP_403_FORBIDDEN)
        
        approvals = BookingApproval.objects.filter(booking=booking).order_by('approval_level')
        
        approval_flow = []
        for approval in approvals:
            approval_flow.append({
                'level': approval.approval_level,
                'level_name': '指导教师审批' if approval.approval_level == 1 else '实验室管理员审批',
                'approver': approval.approver.real_name,
                'action': approval.get_action_display(),
                'comment': approval.comment,
                'created_at': approval.created_at
            })
        
        return Response({
            'booking_id': booking.booking_id,
            'status': booking.get_status_display(),
            'approval_flow': approval_flow
        })
        
    except BookingRequest.DoesNotExist:
        return Response({'error': '预约不存在'}, status=status.HTTP_404_NOT_FOUND)

def _can_view_booking(booking, user):
    """检查是否可以查看预约"""
    if user.role == 'STUDENT':
        return booking.user == user
    elif user.role == 'TEACHER':
        # 教师可以查看指导的预约（外键关联）和姓名匹配的预约
        return (booking.supervisor == user or 
                (booking.supervisor_name and user.real_name in booking.supervisor_name))
    elif user.role == 'LAB_ADMIN':
        managed_labs = user.managed_labs.all()
        if booking.laboratory:
            return booking.laboratory in managed_labs
        elif booking.equipment:
            return booking.equipment.laboratory in managed_labs
    elif user.role == 'SYS_ADMIN':
        return True
    return False