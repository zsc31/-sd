# 审批管理序列化器
from rest_framework import serializers
from .models import ApprovalFlow, ApprovalStep

class ApprovalStepSerializer(serializers.ModelSerializer):
    approver_name = serializers.CharField(source='approver.get_full_name', read_only=True)
    
    class Meta:
        model = ApprovalStep
        fields = ['id', 'approver', 'approver_name', 'status', 'comment', 'approved_at', 'step_order']

class ApprovalFlowSerializer(serializers.ModelSerializer):
    steps = ApprovalStepSerializer(many=True, read_only=True)
    booking_info = serializers.SerializerMethodField()
    
    class Meta:
        model = ApprovalFlow
        fields = ['id', 'booking', 'booking_info', 'status', 'created_at', 'completed_at', 'steps']
    
    def get_booking_info(self, obj):
        return {
            'id': obj.booking.id,
            'equipment_name': obj.booking.equipment.name,
            'user_name': obj.booking.user.get_full_name(),
            'start_time': obj.booking.start_time,
            'end_time': obj.booking.end_time
        }