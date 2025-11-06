# 维护报修序列化器
from rest_framework import serializers
from .models import RepairRequest
from apps.equipment.models import Equipment

class RepairRequestSerializer(serializers.ModelSerializer):
    """报修申请序列化器"""
    equipment_name = serializers.CharField(source='equipment.name', read_only=True)
    reporter_name = serializers.CharField(source='reporter.real_name', read_only=True)
    assigned_to_name = serializers.CharField(source='assigned_to.real_name', read_only=True)
    
    class Meta:
        model = RepairRequest
        fields = ['id', 'equipment', 'equipment_name', 'reporter', 'reporter_name',
                 'fault_description', 'fault_images', 'priority', 'status',
                 'assigned_to', 'assigned_to_name', 'repair_notes', 'repair_cost',
                 'completed_at', 'created_at', 'updated_at']
        read_only_fields = ['id', 'reporter', 'created_at', 'updated_at']
    
    def validate_equipment(self, value):
        """验证设备状态"""
        if value.status == 'MAINTENANCE':
            # 检查是否已有未完成的报修
            existing_repair = RepairRequest.objects.filter(
                equipment=value,
                status__in=['PENDING', 'IN_PROGRESS']
            ).first()
            if existing_repair:
                raise serializers.ValidationError('该设备已有未完成的报修申请')
        return value

class RepairRequestCreateSerializer(RepairRequestSerializer):
    """创建报修申请序列化器"""
    class Meta(RepairRequestSerializer.Meta):
        fields = ['equipment', 'fault_description', 'fault_images', 'priority']

class RepairRequestUpdateSerializer(serializers.ModelSerializer):
    """更新报修申请序列化器（管理员用）"""
    class Meta:
        model = RepairRequest
        fields = ['status', 'assigned_to', 'repair_notes', 'repair_cost', 'completed_at']
    
    def validate(self, attrs):
        status = attrs.get('status')
        if status == 'COMPLETED' and not attrs.get('completed_at'):
            from django.utils import timezone
            attrs['completed_at'] = timezone.now()
        return attrs