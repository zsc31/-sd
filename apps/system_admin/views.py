# 系统管理视图
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from django.db.models import Q
from .models import SystemLog, SystemConfig
from .serializers import SystemLogSerializer, SystemConfigSerializer, UserManagementSerializer, UserScoreUpdateSerializer
from apps.authentication.permissions import IsSysAdmin
from apps.authentication.models import UserProfile
from .utils import log_user_action

User = get_user_model()

class SystemLogListView(generics.ListAPIView):
    """系统日志列表"""
    queryset = SystemLog.objects.all()
    serializer_class = SystemLogSerializer
    permission_classes = [IsSysAdmin]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # 用户过滤
        user_id = self.request.query_params.get('user_id')
        if user_id:
            queryset = queryset.filter(user_id=user_id)
        
        # 操作类型过滤
        action = self.request.query_params.get('action')
        if action:
            queryset = queryset.filter(action__icontains=action)
        
        # 时间范围过滤
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        if start_date:
            queryset = queryset.filter(created_at__date__gte=start_date)
        if end_date:
            queryset = queryset.filter(created_at__date__lte=end_date)
        
        # 关键词搜索
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(description__icontains=search) |
                Q(user__real_name__icontains=search)
            )
        
        return queryset.select_related('user').order_by('-created_at')

class SystemConfigListView(generics.ListCreateAPIView):
    """系统配置管理"""
    queryset = SystemConfig.objects.all()
    serializer_class = SystemConfigSerializer
    permission_classes = [IsSysAdmin]
    
    def perform_create(self, serializer):
        config = serializer.save()
        log_user_action(
            self.request.user,
            'CREATE_CONFIG',
            f'创建系统配置: {config.key}',
            self.request
        )

class SystemConfigDetailView(generics.RetrieveUpdateDestroyAPIView):
    """系统配置详情"""
    queryset = SystemConfig.objects.all()
    serializer_class = SystemConfigSerializer
    permission_classes = [IsSysAdmin]
    
    def perform_update(self, serializer):
        config = serializer.save()
        log_user_action(
            self.request.user,
            'UPDATE_CONFIG',
            f'更新系统配置: {config.key}',
            self.request
        )
    
    def perform_destroy(self, instance):
        log_user_action(
            self.request.user,
            'DELETE_CONFIG',
            f'删除系统配置: {instance.key}',
            self.request
        )
        instance.delete()

class UserManagementListView(generics.ListCreateAPIView):
    """用户管理列表"""
    queryset = User.objects.all()
    serializer_class = UserManagementSerializer
    permission_classes = [IsSysAdmin]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # 角色过滤
        role = self.request.query_params.get('role')
        if role:
            queryset = queryset.filter(role=role)
        
        # 状态过滤
        is_active = self.request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')
        
        # 院系过滤
        department = self.request.query_params.get('department')
        if department:
            queryset = queryset.filter(department__icontains=department)
        
        # 搜索
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(real_name__icontains=search) |
                Q(username__icontains=search) |
                Q(student_id__icontains=search) |
                Q(email__icontains=search)
            )
        
        return queryset.select_related('profile').order_by('-date_joined')
    
    def perform_create(self, serializer):
        user = serializer.save()
        log_user_action(
            self.request.user,
            'CREATE_USER',
            f'创建用户: {user.real_name}',
            self.request
        )

class UserManagementDetailView(generics.RetrieveUpdateAPIView):
    """用户管理详情"""
    queryset = User.objects.all()
    serializer_class = UserManagementSerializer
    permission_classes = [IsSysAdmin]
    
    def perform_update(self, serializer):
        user = serializer.save()
        log_user_action(
            self.request.user,
            'UPDATE_USER',
            f'更新用户信息: {user.real_name}',
            self.request
        )

@api_view(['POST'])
@permission_classes([IsSysAdmin])
def toggle_user_status(request, user_id):
    """启用/禁用用户"""
    try:
        user = User.objects.get(id=user_id)
        user.is_active = not user.is_active
        user.save()
        
        action = '启用' if user.is_active else '禁用'
        log_user_action(
            request.user,
            'TOGGLE_USER_STATUS',
            f'{action}用户: {user.real_name}',
            request
        )
        
        return Response({
            'message': f'用户已{action}',
            'is_active': user.is_active
        })
    except User.DoesNotExist:
        return Response({'error': '用户不存在'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['POST'])
@permission_classes([IsSysAdmin])
def reset_user_password(request, user_id):
    """重置用户密码"""
    try:
        user = User.objects.get(id=user_id)
        new_password = request.data.get('new_password', '123456')  # 默认密码
        
        user.set_password(new_password)
        user.save()
        
        log_user_action(
            request.user,
            'RESET_PASSWORD',
            f'重置用户密码: {user.real_name}',
            request
        )
        
        return Response({'message': '密码重置成功'})
    except User.DoesNotExist:
        return Response({'error': '用户不存在'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['POST'])
@permission_classes([IsSysAdmin])
def update_user_score(request):
    """更新用户评分"""
    serializer = UserScoreUpdateSerializer(data=request.data)
    if serializer.is_valid():
        user_id = serializer.validated_data['user_id']
        score = serializer.validated_data['score']
        reason = serializer.validated_data['reason']
        
        try:
            user = User.objects.get(id=user_id)
            profile, created = UserProfile.objects.get_or_create(user=user)
            old_score = profile.score
            profile.score = score
            profile.save()
            
            log_user_action(
                request.user,
                'UPDATE_USER_SCORE',
                f'更新用户评分: {user.real_name} {old_score}->{score} 原因:{reason}',
                request
            )
            
            return Response({'message': '用户评分更新成功'})
        except User.DoesNotExist:
            return Response({'error': '用户不存在'}, status=status.HTTP_404_NOT_FOUND)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([IsSysAdmin])
def system_statistics(request):
    """系统统计信息"""
    from datetime import datetime, timedelta
    from apps.booking.models import BookingRequest
    from apps.maintenance.models import RepairRequest
    from apps.equipment.models import Equipment
    
    # 用户统计
    user_stats = {
        'total_users': User.objects.count(),
        'active_users': User.objects.filter(is_active=True).count(),
        'students': User.objects.filter(role='STUDENT').count(),
        'teachers': User.objects.filter(role='TEACHER').count(),
        'lab_admins': User.objects.filter(role='LAB_ADMIN').count(),
        'sys_admins': User.objects.filter(role='SYS_ADMIN').count(),
    }
    
    # 设备统计
    equipment_stats = {
        'total_equipment': Equipment.objects.count(),
        'available_equipment': Equipment.objects.filter(status='AVAILABLE').count(),
        'occupied_equipment': Equipment.objects.filter(status='OCCUPIED').count(),
        'maintenance_equipment': Equipment.objects.filter(status='MAINTENANCE').count(),
    }
    
    # 预约统计
    booking_stats = {
        'total_bookings': BookingRequest.objects.count(),
        'pending_bookings': BookingRequest.objects.filter(status='PENDING').count(),
        'approved_bookings': BookingRequest.objects.filter(status='APPROVED').count(),
        'completed_bookings': BookingRequest.objects.filter(status='COMPLETED').count(),
    }
    
    # 维修统计
    repair_stats = {
        'total_repairs': RepairRequest.objects.count(),
        'pending_repairs': RepairRequest.objects.filter(status='PENDING').count(),
        'in_progress_repairs': RepairRequest.objects.filter(status='IN_PROGRESS').count(),
        'completed_repairs': RepairRequest.objects.filter(status='COMPLETED').count(),
    }
    
    # 最近7天的活动统计
    seven_days_ago = datetime.now() - timedelta(days=7)
    recent_activity = {
        'new_users': User.objects.filter(date_joined__gte=seven_days_ago).count(),
        'new_bookings': BookingRequest.objects.filter(created_at__gte=seven_days_ago).count(),
        'new_repairs': RepairRequest.objects.filter(created_at__gte=seven_days_ago).count(),
        'login_count': SystemLog.objects.filter(
            action='LOGIN',
            created_at__gte=seven_days_ago
        ).count(),
    }
    
    return Response({
        'user_stats': user_stats,
        'equipment_stats': equipment_stats,
        'booking_stats': booking_stats,
        'repair_stats': repair_stats,
        'recent_activity': recent_activity
    })

@api_view(['DELETE'])
@permission_classes([IsSysAdmin])
def delete_user(request, user_id):
    """删除用户（仅系统管理员）"""
    try:
        user = User.objects.get(id=user_id)
        
        # 检查是否为系统管理员自己
        if user.id == request.user.id:
            return Response({'error': '不能删除自己的账户'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 检查用户是否有未完成的预约
        from apps.booking.models import BookingRequest
        active_bookings = BookingRequest.objects.filter(
            user=user, 
            status__in=['PENDING', 'APPROVED']
        ).count()
        
        if active_bookings > 0:
            return Response({
                'error': f'用户有{active_bookings}个未完成的预约，无法删除'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        user_name = user.real_name
        user.delete()
        
        log_user_action(
            request.user,
            'DELETE_USER',
            f'删除用户: {user_name}',
            request
        )
        
        return Response({'message': f'用户 {user_name} 删除成功'})
    except User.DoesNotExist:
        return Response({'error': '用户不存在'}, status=status.HTTP_404_NOT_FOUND)