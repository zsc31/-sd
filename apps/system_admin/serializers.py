# 系统管理序列化器
from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import SystemLog, SystemConfig

User = get_user_model()

class SystemLogSerializer(serializers.ModelSerializer):
    """系统日志序列化器"""
    user_name = serializers.CharField(source='user.real_name', read_only=True)
    
    class Meta:
        model = SystemLog
        fields = ['id', 'user', 'user_name', 'action', 'target_model', 'target_id', 
                 'description', 'ip_address', 'user_agent', 'created_at']
        read_only_fields = ['id', 'created_at']

class SystemConfigSerializer(serializers.ModelSerializer):
    """系统配置序列化器"""
    class Meta:
        model = SystemConfig
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']

class UserManagementSerializer(serializers.ModelSerializer):
    """用户管理序列化器"""
    profile_score = serializers.CharField(source='profile.score', read_only=True)
    last_login_display = serializers.SerializerMethodField()
    password = serializers.CharField(write_only=True, required=False)
    
    class Meta:
        model = User
        fields = ['id', 'username', 'real_name', 'email', 'student_id', 'phone', 
                 'department', 'role', 'is_active', 'last_login', 'last_login_display',
                 'profile_score', 'date_joined', 'password']
        read_only_fields = ['id', 'date_joined', 'last_login']
        extra_kwargs = {
            'password': {'write_only': True}
        }
    
    def get_last_login_display(self, obj):
        if obj.last_login:
            return obj.last_login.strftime('%Y-%m-%d %H:%M:%S')
        return '从未登录'
    
    def create(self, validated_data):
        password = validated_data.pop('password', None)
        user = User.objects.create(**validated_data)
        if password:
            user.set_password(password)
            user.save()
        return user
    
    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance

class UserScoreUpdateSerializer(serializers.Serializer):
    """用户评分更新序列化器"""
    user_id = serializers.IntegerField()
    score = serializers.IntegerField(min_value=0, max_value=100)
    reason = serializers.CharField(max_length=200)