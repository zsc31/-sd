# 认证序列化器
from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth.hashers import make_password
from django.core.exceptions import ValidationError
from config import ROLES
from apps.equipment.models import Laboratory
from .models import User, UserProfile, PendingUser

class UserSerializer(serializers.ModelSerializer):
    """用户序列化器"""
    class Meta:
        model = User
        fields = ['id', 'username', 'real_name', 'email', 'student_id', 'phone', 'department', 'role', 'is_active', 'created_at']
        read_only_fields = ['id', 'created_at']

class UserProfileSerializer(serializers.ModelSerializer):
    """用户档案序列化器"""
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = UserProfile
        fields = ['user', 'avatar', 'bio', 'score', 'last_login_ip']
        read_only_fields = ['score', 'last_login_ip']

class LoginSerializer(serializers.Serializer):
    """登录序列化器"""
    username = serializers.CharField()
    password = serializers.CharField()
    
    def validate(self, attrs):
        username = attrs.get('username')
        password = attrs.get('password')
        
        if username and password:
            user = authenticate(username=username, password=password)
            if not user:
                raise serializers.ValidationError('用户名或密码错误')
            if not user.is_active:
                raise serializers.ValidationError('用户账户已被禁用')
            attrs['user'] = user
        else:
            raise serializers.ValidationError('必须提供用户名和密码')
        return attrs

class ChangePasswordSerializer(serializers.Serializer):
    """修改密码序列化器"""
    old_password = serializers.CharField()
    new_password = serializers.CharField(min_length=8)
    confirm_password = serializers.CharField()
    
    def validate(self, attrs):
        if attrs['new_password'] != attrs['confirm_password']:
            raise serializers.ValidationError('两次输入的密码不一致')
        return attrs

class RegisterSerializer(serializers.ModelSerializer):
    """用户注册序列化器"""
    password = serializers.CharField(write_only=True, min_length=8)
    confirm_password = serializers.CharField(write_only=True)
    role = serializers.ListField(
        child=serializers.ChoiceField(choices=list(ROLES.keys())),
        required=True
    )
    managed_labs = serializers.ListField(
        child=serializers.IntegerField(),
        required=False,
        default=list
    )

    class Meta:
        model = PendingUser
        fields = ['username', 'real_name', 'password', 'confirm_password', 'phone', 'department', 'role', 'managed_labs', 'student_id', 'email']

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError('用户名已存在')
        if PendingUser.objects.filter(username=value, status='PENDING').exists():
            raise serializers.ValidationError('该用户名已提交注册申请，请等待审核')
        return value

    def validate_real_name(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError('请输入真实姓名')
        return value.strip()

    def validate_role(self, value):
        # 验证角色列表不为空
        if not value:
            raise serializers.ValidationError('请选择申请角色（不能为空）')

        # 验证必须是列表类型
        if not isinstance(value, list):
            raise serializers.ValidationError('角色必须是列表格式')

        # 验证角色列表不为空
        if len(value) == 0:
            raise serializers.ValidationError('请至少选择一个角色')

        # 验证角色有效性
        for role in value:
            if role not in ROLES:
                raise serializers.ValidationError(f'无效的角色: {role}')

        return value

    def validate_managed_labs(self, value):
        return value

    def validate(self, attrs):
        # 验证密码一致性
        if attrs['password'] != attrs['confirm_password']:
            raise serializers.ValidationError('两次输入的密码不一致')

        # 验证实验室管理员角色
        role_list = attrs.get('role', [])
        managed_labs = attrs.get('managed_labs', [])

        if 'LAB_ADMIN' in role_list:
            # 如果选择了LAB_ADMIN角色，必须选择实验室
            if not managed_labs:
                raise serializers.ValidationError({
                    'managed_labs': '选择实验室管理员角色必须选择管理实验室'
                })

            # 验证实验室ID是否存在
            for lab_id in managed_labs:
                if not Laboratory.objects.filter(id=lab_id).exists():
                    raise serializers.ValidationError({
                        'managed_labs': f'实验室ID {lab_id} 不存在'
                    })
        else:
            # 非实验室管理员角色不应选择实验室
            if managed_labs:
                attrs['managed_labs'] = []

        return attrs

    def create(self, validated_data):
        validated_data.pop('confirm_password')
        validated_data['password'] = make_password(validated_data['password'])
        return super().create(validated_data)

class PendingUserSerializer(serializers.ModelSerializer):
    """待审核用户序列化器"""
    approved_by_name = serializers.CharField(source='approved_by.real_name', read_only=True)
    role_display = serializers.SerializerMethodField()
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = PendingUser
        fields = ['id', 'username', 'real_name', 'phone', 'department', 'role', 'managed_labs', 'role_display', 'student_id', 'email', 'status', 'status_display', 'rejection_reason', 'approved_by_name', 'created_at', 'processed_at']
        read_only_fields = ['id', 'created_at', 'processed_at', 'approved_by_name', 'role_display', 'status_display']

    def get_role_display(self, obj):
        if isinstance(obj.role, list):
            return [ROLES.get(role, role) for role in obj.role]
        return obj.role

class UserApprovalSerializer(serializers.Serializer):
    """用户审核序列化器"""
    action = serializers.ChoiceField(choices=['approve', 'reject'])
    rejection_reason = serializers.CharField(required=False, allow_blank=True)