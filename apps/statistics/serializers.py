# 统计报表序列化器
from rest_framework import serializers
from .models import UsageStatistics, UserStatistics

class UsageStatisticsSerializer(serializers.ModelSerializer):
    equipment_name = serializers.CharField(source='equipment.name', read_only=True)
    
    class Meta:
        model = UsageStatistics
        fields = ['id', 'equipment', 'equipment_name', 'date', 'total_bookings', 
                 'total_usage_hours', 'utilization_rate', 'fault_count']

class UserStatisticsSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    completion_rate = serializers.SerializerMethodField()
    
    class Meta:
        model = UserStatistics
        fields = ['id', 'user', 'user_name', 'month', 'total_bookings', 
                 'completed_bookings', 'cancelled_bookings', 'completion_rate',
                 'total_usage_hours', 'fault_reports']
    
    def get_completion_rate(self, obj):
        if obj.total_bookings > 0:
            return round((obj.completed_bookings / obj.total_bookings) * 100, 2)
        return 0