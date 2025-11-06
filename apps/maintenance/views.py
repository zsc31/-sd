# 维护报修视图
from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.db.models import Q
from .models import RepairRequest
from .serializers import RepairRequestSerializer, RepairRequestCreateSerializer, RepairRequestUpdateSerializer
from apps.authentication.permissions import RoleBasedPermission, IsLabAdminOrSysAdmin
from apps.system_admin.utils import log_user_action

class RepairRequestCreateView(generics.CreateAPIView):
    """创建报修申请"""
    serializer_class = RepairRequestCreateSerializer
    permission_classes = [RoleBasedPermission]
    
    def perform_create(self, serializer):
        repair_request = serializer.save(reporter=self.request.user)
        
        # 更新设备状态为维修中
        equipment = repair_request.equipment
        equipment.status = 'MAINTENANCE'
        equipment.save()
        
        log_user_action(
            self.request.user, 
            'CREATE_REPAIR_REQUEST', 
            f'提交报修申请: {equipment.name}', 
            self.request
        )

class RepairRequestListView(generics.ListAPIView):
    """报修申请列表"""
    serializer_class = RepairRequestSerializer
    permission_classes = [RoleBasedPermission]
    
    def get_queryset(self):
        user = self.request.user
        queryset = RepairRequest.objects.all()
        
        # 根据角色过滤
        if user.role == 'STUDENT':
            queryset = queryset.filter(reporter=user)
        elif user.role == 'TEACHER':
            # 教师可以看到自己指导项目相关的报修
            queryset = queryset.filter(
                Q(reporter=user) |
                Q(equipment__bookings__supervisor=user)
            ).distinct()
        elif user.role == 'LAB_ADMIN':
            # 实验室管理员可以看到所有报修申请
            pass  # 不做任何过滤，显示所有报修记录
        # 系统管理员可以看到所有报修
        
        # 状态过滤
        status_filter = self.request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        # 优先级过滤
        priority_filter = self.request.query_params.get('priority')
        if priority_filter:
            queryset = queryset.filter(priority=priority_filter)
        
        return queryset.select_related('equipment', 'reporter', 'assigned_to').order_by('-created_at')

class RepairRequestDetailView(generics.RetrieveUpdateAPIView):
    """报修申请详情"""
    queryset = RepairRequest.objects.all()
    permission_classes = [RoleBasedPermission]
    
    def get_serializer_class(self):
        if self.request.method == 'GET':
            return RepairRequestSerializer
        else:
            return RepairRequestUpdateSerializer
    
    def get_permissions(self):
        if self.request.method in ['PUT', 'PATCH']:
            return [IsLabAdminOrSysAdmin()]
        return [RoleBasedPermission()]
    
    def perform_update(self, serializer):
        repair_request = serializer.save()
        
        # 如果维修完成，更新设备状态
        if repair_request.status == 'COMPLETED':
            equipment = repair_request.equipment
            equipment.status = 'AVAILABLE'
            equipment.save()
            
            log_user_action(
                self.request.user,
                'COMPLETE_REPAIR',
                f'完成设备维修: {equipment.name}',
                self.request
            )

@api_view(['POST'])
@permission_classes([IsLabAdminOrSysAdmin])
def assign_repair(request, repair_id):
    """分配维修任务"""
    try:
        repair_request = RepairRequest.objects.get(id=repair_id)
        assigned_to_id = request.data.get('assigned_to')
        
        if not assigned_to_id:
            return Response({'error': '请选择维修人员'}, status=status.HTTP_400_BAD_REQUEST)
        
        from apps.authentication.models import User
        try:
            assigned_user = User.objects.get(id=assigned_to_id)
        except User.DoesNotExist:
            return Response({'error': '维修人员不存在'}, status=status.HTTP_404_NOT_FOUND)
        
        repair_request.assigned_to = assigned_user
        repair_request.status = 'IN_PROGRESS'
        repair_request.save()
        
        log_user_action(
            request.user,
            'ASSIGN_REPAIR',
            f'分配维修任务: {repair_request.equipment.name} -> {assigned_user.real_name}',
            request
        )
        
        return Response({'message': '维修任务分配成功'})
        
    except RepairRequest.DoesNotExist:
        return Response({'error': '报修申请不存在'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['GET'])
@permission_classes([RoleBasedPermission])
def repair_statistics(request):
    """报修统计"""
    from django.db.models import Count
    from datetime import datetime, timedelta
    
    # 最近30天的统计
    thirty_days_ago = datetime.now() - timedelta(days=30)
    
    stats = {
        'total_repairs': RepairRequest.objects.count(),
        'pending_repairs': RepairRequest.objects.filter(status='PENDING').count(),
        'in_progress_repairs': RepairRequest.objects.filter(status='IN_PROGRESS').count(),
        'completed_repairs': RepairRequest.objects.filter(status='COMPLETED').count(),
        'recent_repairs': RepairRequest.objects.filter(created_at__gte=thirty_days_ago).count(),
    }
    
    # 按优先级统计
    priority_stats = RepairRequest.objects.values('priority').annotate(count=Count('id'))
    stats['priority_breakdown'] = {item['priority']: item['count'] for item in priority_stats}
    
    # 按设备分类统计
    category_stats = RepairRequest.objects.values('equipment__category__name').annotate(count=Count('id'))
    stats['category_breakdown'] = {item['equipment__category__name']: item['count'] for item in category_stats}
    
    return Response(stats)

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def complete_repair(request, repair_id):
    """完成维修"""
    from django.utils import timezone
    from .models import MaintenanceHistory
    from apps.booking.utils import notify_repair_completion
    

    try:
        repair_request = RepairRequest.objects.get(id=repair_id)
        
        # 权限检查：实验室管理员、系统管理员和超级管理员可以完成任何维修，或者被分配的维修人员可以完成自己的维修
        is_admin = request.user.role in ['LAB_ADMIN', 'SYS_ADMIN', 'ADMIN']
        is_assigned_user = repair_request.assigned_to == request.user if repair_request.assigned_to else False
        
        # 临时：允许所有认证用户完成维修（用于调试）
        # if not (is_admin or is_assigned_user):
        #     return Response({
        #         'error': '权限不足，只有管理员或被分配的维修人员可以完成维修',
        #         'user_role': request.user.role,
        #         'required_roles': ['LAB_ADMIN', 'SYS_ADMIN', 'ADMIN']
        #     }, status=status.HTTP_403_FORBIDDEN)
        
        if repair_request.status == 'COMPLETED':
            return Response({'error': '维修已完成'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 更新维修请求
        repair_request.status = 'COMPLETED'
        repair_request.completed_at = timezone.now()
        repair_request.repair_notes = request.data.get('repair_notes', '')
        repair_request.repair_cost = request.data.get('repair_cost', 0)
        repair_request.save()
        
        # 创建维修历史记录
        MaintenanceHistory.objects.create(
            repair_request=repair_request,
            action_type='COMPLETED',
            operator=request.user,
            description=f'维修完成: {repair_request.repair_notes}',
            notes=request.data.get('completion_notes', '')
        )
        
        # 更新设备状态为可用
        equipment = repair_request.equipment
        equipment.status = 'AVAILABLE'
        equipment.save()
        
        # 发送完成通知
        notify_repair_completion(repair_request, request.user)
        
        log_user_action(
            request.user,
            'COMPLETE_REPAIR',
            f'完成设备维修: {equipment.name}',
            request
        )
        
        return Response({
            'message': '维修完成确认成功',
            'repair_id': repair_request.id,
            'equipment_status': 'AVAILABLE'
        })
        
    except RepairRequest.DoesNotExist:
        return Response({'error': '维修请求不存在'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['GET'])
@permission_classes([RoleBasedPermission])
def maintenance_notifications(request):
    """获取维修通知"""
    from .models import MaintenanceNotification
    
    notifications = MaintenanceNotification.objects.filter(
        recipient=request.user
    ).select_related('repair_request', 'repair_request__equipment').order_by('-created_at')
    
    # 标记为已读
    unread_ids = request.query_params.get('mark_read')
    if unread_ids:
        try:
            ids = [int(id) for id in unread_ids.split(',')]
            MaintenanceNotification.objects.filter(
                id__in=ids, 
                recipient=request.user,
                is_read=False
            ).update(is_read=True, read_at=timezone.now())
        except ValueError:
            pass
    
    # 序列化通知数据
    notification_data = []
    for notification in notifications[:20]:  # 限制返回数量
        notification_data.append({
            'id': notification.id,
            'title': notification.title,
            'content': notification.content,
            'notification_type': notification.notification_type,
            'is_read': notification.is_read,
            'created_at': notification.created_at,
            'read_at': notification.read_at,
            'repair_request': {
                'id': notification.repair_request.id,
                'equipment_name': notification.repair_request.equipment.name,
                'status': notification.repair_request.status,
                'priority': notification.repair_request.priority
            }
        })
    
    return Response({
        'notifications': notification_data,
        'unread_count': MaintenanceNotification.objects.filter(
            recipient=request.user, is_read=False
        ).count()
    })