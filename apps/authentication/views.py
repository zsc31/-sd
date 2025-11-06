# 认证视图
from rest_framework import status, permissions, generics
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.authtoken.models import Token
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django.db import models, IntegrityError
from django.utils import timezone
from .models import User, UserProfile, PendingUser
from .serializers import UserSerializer, UserProfileSerializer, LoginSerializer, ChangePasswordSerializer, RegisterSerializer, PendingUserSerializer, UserApprovalSerializer
from apps.system_admin.utils import log_user_action
from apps.authentication.permissions import IsSysAdmin
from apps.equipment.models import Laboratory

class LoginView(APIView):
    """登录视图"""
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            login(request, user)
            
            # 创建或获取Token
            token, created = Token.objects.get_or_create(user=user)
            
            # 更新用户档案
            profile, created = UserProfile.objects.get_or_create(user=user)
            profile.last_login_ip = self.get_client_ip(request)
            profile.save()
            
            # 记录登录日志
            log_user_action(user, 'LOGIN', '用户登录', request)
            
            return Response({
                'message': '登录成功',
                'user': UserSerializer(user).data,
                'token': token.key
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip

class LogoutView(APIView):
    """登出视图"""
    permission_classes = [permissions.AllowAny]  # 允许未认证用户访问登出接口
    
    def post(self, request):
        if request.user.is_authenticated:
            log_user_action(request.user, 'LOGOUT', '用户登出', request)
            logout(request)
        return Response({'message': '登出成功'})

class ProfileView(APIView):
    """用户档案视图"""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        profile, created = UserProfile.objects.get_or_create(user=request.user)
        serializer = UserProfileSerializer(profile)
        return Response(serializer.data)

    def put(self, request):
        profile, created = UserProfile.objects.get_or_create(user=request.user)

        # 检查是否是文件上传（multipart/form-data）
        if 'avatar' in request.FILES:
            # 只处理头像上传
            profile_serializer = UserProfileSerializer(
                profile,
                data={'avatar': request.FILES['avatar']},
                partial=True
            )
            if profile_serializer.is_valid():
                profile_serializer.save()
                log_user_action(request.user, 'UPDATE_PROFILE', '上传头像', request)
                # 返回完整的档案数据
                serializer = UserProfileSerializer(profile)
                return Response(serializer.data)
        else:
            # 处理文本数据（JSON格式）
            user_data = request.data.get('user', {})
            profile_data = {k: v for k, v in request.data.items() if k != 'user'}

            # 更新用户信息
            user_serializer = UserSerializer(request.user, data=user_data, partial=True)
            user_serializer.is_valid(raise_exception=True)
            user_serializer.save()

            # 更新档案信息（除了avatar）
            profile_data_without_avatar = {k: v for k, v in profile_data.items() if k != 'avatar'}
            if profile_data_without_avatar:
                profile_serializer = UserProfileSerializer(
                    profile,
                    data=profile_data_without_avatar,
                    partial=True
                )
                profile_serializer.is_valid(raise_exception=True)
                profile_serializer.save()
                log_user_action(request.user, 'UPDATE_PROFILE', '更新用户档案', request)

            # 返回完整的档案数据
            serializer = UserProfileSerializer(profile)
            return Response(serializer.data)

        return Response(profile_serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class ChangePasswordView(APIView):
    """修改密码视图"""
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        if serializer.is_valid():
            user = request.user
            if not user.check_password(serializer.validated_data['old_password']):
                return Response({'error': '原密码错误'}, status=status.HTTP_400_BAD_REQUEST)
            
            user.set_password(serializer.validated_data['new_password'])
            user.save()
            log_user_action(user, 'CHANGE_PASSWORD', '修改密码', request)
            
            return Response({'message': '密码修改成功'})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def current_user(request):
    """获取当前用户信息"""
    serializer = UserSerializer(request.user)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def teacher_list(request):
    """获取教师列表"""
    try:
        teachers = User.objects.filter(role__in=['TEACHER', 'LAB_ADMIN']).order_by('real_name')
        teacher_data = []
        for teacher in teachers:
            teacher_data.append({
                'id': teacher.id,
                'real_name': teacher.real_name,
                'username': teacher.username,
                'department': teacher.department,
                'role': teacher.role
            })
        return Response({'results': teacher_data})
    except Exception as error:
        return Response({'error': str(error)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def user_list(request):
    """获取用户列表（用于分配维修人员等）"""
    try:
        # 获取查询参数
        role = request.GET.get('role', '')
        search = request.GET.get('search', '')
        
        # 构建查询
        queryset = User.objects.all()
        
        # 角色筛选
        if role:
            if role == 'MAINTENANCE':
                # 获取维修人员（实验室管理员和系统管理员）
                queryset = queryset.filter(role__in=['LAB_ADMIN', 'SYS_ADMIN'])
            else:
                queryset = queryset.filter(role=role)
        
        # 搜索筛选
        if search:
            queryset = queryset.filter(
                models.Q(real_name__icontains=search) |
                models.Q(username__icontains=search) |
                models.Q(department__icontains=search)
            )
        
        # 排序
        queryset = queryset.order_by('real_name')
        
        # 构建返回数据
        user_data = []
        for user in queryset:
            user_data.append({
                'id': user.id,
                'real_name': user.real_name,
                'username': user.username,
                'department': user.department,
                'role': user.role,
                'role_display': user.get_role_display()
            })
        
        return Response({'results': user_data})
    except Exception as error:
        return Response({'error': str(error)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class RegisterView(APIView):
    """用户注册视图"""
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            pending_user = serializer.save()
            log_user_action(None, 'USER_REGISTER', f'用户注册申请: {pending_user.real_name}({pending_user.username})', request)
            return Response({'message': '注册申请已提交，请等待管理员审核', 'id': pending_user.id}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def check_registration_status(request, username):
    """查询注册状态"""
    try:
        pending_user = PendingUser.objects.get(username=username)
        return Response({
            'status': pending_user.status,
            'status_display': pending_user.get_status_display(),
            'created_at': pending_user.created_at,
            'processed_at': pending_user.processed_at,
            'rejection_reason': pending_user.rejection_reason if pending_user.status == 'REJECTED' else None
        })
    except PendingUser.DoesNotExist:
        return Response({'error': '未找到注册记录'}, status=status.HTTP_404_NOT_FOUND)

class PendingUserListView(generics.ListAPIView):
    """待审核用户列表"""
    queryset = PendingUser.objects.all()
    serializer_class = PendingUserSerializer
    permission_classes = [IsSysAdmin]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        status_filter = self.request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(models.Q(real_name__icontains=search) | models.Q(username__icontains=search))
        return queryset.order_by('-created_at')

@api_view(['POST'])
@permission_classes([IsSysAdmin])
def approve_user(request, pending_user_id):
    """审核用户"""
    try:
        pending_user = PendingUser.objects.get(id=pending_user_id)
        if pending_user.status != 'PENDING':
            return Response({'error': '该申请已被处理'}, status=status.HTTP_400_BAD_REQUEST)

        serializer = UserApprovalSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        action = serializer.validated_data['action']
        rejection_reason = serializer.validated_data.get('rejection_reason', '')

        if action == 'approve':
            # 检查是否已存在相同用户名或学号的用户
            username_exists = User.objects.filter(username=pending_user.username).exists()
            student_id_exists = User.objects.filter(student_id=pending_user.student_id).exists() if pending_user.student_id else False

            if username_exists or student_id_exists:
                error_msg = '用户已存在，'
                if username_exists:
                    error_msg += f'用户名 "{pending_user.username}" '  
                if student_id_exists:
                    error_msg += f'学号 "{pending_user.student_id}" '  
                error_msg += '已被使用'
                return Response({'error': error_msg}, status=status.HTTP_400_BAD_REQUEST)

            # 创建正式用户
            try:
                user = User.objects.create(
                    username=pending_user.username,
                    password=pending_user.password,  # 已加密的密码
                    real_name=pending_user.real_name,
                    phone=pending_user.phone,
                    department=pending_user.department,
                    role=pending_user.role,
                    student_id=pending_user.student_id,
                    email=pending_user.email,
                    is_active=True
                )
                # 创建用户档案
                UserProfile.objects.create(user=user)

                # 关联管理的实验室
                if pending_user.managed_labs:
                    for lab_id in pending_user.managed_labs:
                        try:
                            lab = Laboratory.objects.get(id=lab_id)
                            lab.manager.add(user)
                        except Laboratory.DoesNotExist:
                            pass  # 跳过不存在的实验室

                pending_user.status = 'APPROVED'
                pending_user.approved_by = request.user
                pending_user.processed_at = timezone.now()
                pending_user.save()

                log_user_action(request.user, 'APPROVE_USER', f'审核通过用户: {pending_user.real_name}({pending_user.username})', request)
                return Response({'message': '用户审核通过，账户已创建'})

            except IntegrityError as e:
                error_msg = '创建用户失败：'
                if 'username' in str(e).lower():
                    error_msg += f'用户名 "{pending_user.username}" 已被使用'
                elif 'student_id' in str(e).lower():
                    error_msg += f'学号 "{pending_user.student_id}" 已被使用'
                else:
                    error_msg += '用户信息已存在'
                return Response({'error': error_msg}, status=status.HTTP_400_BAD_REQUEST)

            except IntegrityError as e:
                error_msg = '创建用户失败：'
                if 'username' in str(e).lower():
                    error_msg += f'用户名 "{pending_user.username}" 已被使用'
                elif 'student_id' in str(e).lower():
                    error_msg += f'学号 "{pending_user.student_id}" 已被使用'
                else:
                    error_msg += '用户信息已存在'
                return Response({'error': error_msg}, status=status.HTTP_400_BAD_REQUEST)
            return Response({'message': '用户审核通过，账户已创建'})

        elif action == 'reject':
            pending_user.status = 'REJECTED'
            pending_user.rejection_reason = rejection_reason
            pending_user.approved_by = request.user
            pending_user.processed_at = timezone.now()
            pending_user.save()

            log_user_action(request.user, 'REJECT_USER', f'审核拒绝用户: {pending_user.real_name}({pending_user.username}) 原因:{rejection_reason}', request)
            return Response({'message': '用户审核已拒绝'})

    except PendingUser.DoesNotExist:
        return Response({'error': '待审核用户不存在'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['GET'])
@permission_classes([IsSysAdmin])
def pending_users_count(request):
    """获取待审核用户数量"""
    count = PendingUser.objects.filter(status='PENDING').count()
    return Response({'count': count})