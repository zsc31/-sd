# 设备序列化器
from rest_framework import serializers
from .models import Equipment, EquipmentCategory, Laboratory, EquipmentMaintenance
from apps.booking.models import BookingRequest

class EquipmentCategorySerializer(serializers.ModelSerializer):
    """设备分类序列化器"""
    class Meta:
        model = EquipmentCategory
        fields = '__all__'

class LaboratorySerializer(serializers.ModelSerializer):
    """实验室序列化器"""

    class Meta:
        model = Laboratory
        fields = ['id', 'name', 'location', 'capacity', 'is_open_lab', 'is_active', 'description', 'created_at']

class EquipmentSerializer(serializers.ModelSerializer):
    """设备序列化器"""
    category = EquipmentCategorySerializer(read_only=True)
    laboratory = LaboratorySerializer(read_only=True)
    category_id = serializers.IntegerField(write_only=True, required=False)
    laboratory_id = serializers.IntegerField(write_only=True, required=False)
    laboratory_name_input = serializers.CharField(write_only=True, required=False, help_text="实验室名称，如不存在将自动创建")
    is_available = serializers.SerializerMethodField()
    current_booking = serializers.SerializerMethodField()
    
    class Meta:
        model = Equipment
        fields = ['id', 'name', 'model', 'serial_number', 'category', 'category_id',
                 'laboratory', 'laboratory_id', 'laboratory_name_input', 'status', 'qr_code', 'purchase_date', 
                 'warranty_date', 'specifications', 'image', 'safety_notice', 'location', 'price',
                 'is_available', 'current_booking', 'created_at']
        extra_kwargs = {
            'laboratory_id': {'required': False}  # 当使用laboratory_name_input时，laboratory_id字段不是必填的
        }
    
    def create(self, validated_data):
        # 处理分类ID
        category_id = validated_data.pop('category_id', None)
        if category_id:
            try:
                category = EquipmentCategory.objects.get(id=category_id)
                validated_data['category'] = category
            except EquipmentCategory.DoesNotExist:
                raise serializers.ValidationError("指定的设备分类不存在")
        
        # 处理实验室
        laboratory_name = validated_data.pop('laboratory_name_input', None)
        laboratory_id = validated_data.pop('laboratory_id', None)
        
        if laboratory_name:
            # 查找或创建实验室
            laboratory, created = Laboratory.objects.get_or_create(
                name=laboratory_name,
                defaults={'location': laboratory_name, 'description': f'自动创建的实验室: {laboratory_name}'}
            )
            validated_data['laboratory'] = laboratory
        elif laboratory_id:
            try:
                laboratory = Laboratory.objects.get(id=laboratory_id)
                validated_data['laboratory'] = laboratory
            except Laboratory.DoesNotExist:
                raise serializers.ValidationError("指定的实验室不存在")
        else:
            raise serializers.ValidationError("必须提供实验室信息（laboratory_id或laboratory_name_input）")
        
        return super().create(validated_data)
    
    def update(self, instance, validated_data):
        # 处理分类ID
        category_id = validated_data.pop('category_id', None)
        if category_id:
            try:
                category = EquipmentCategory.objects.get(id=category_id)
                validated_data['category'] = category
            except EquipmentCategory.DoesNotExist:
                raise serializers.ValidationError("指定的设备分类不存在")
        
        # 处理实验室
        laboratory_name = validated_data.pop('laboratory_name_input', None)
        laboratory_id = validated_data.pop('laboratory_id', None)
        
        if laboratory_name:
            # 查找或创建实验室
            laboratory, created = Laboratory.objects.get_or_create(
                name=laboratory_name,
                defaults={'location': laboratory_name, 'description': f'自动创建的实验室: {laboratory_name}'}
            )
            validated_data['laboratory'] = laboratory
        elif laboratory_id:
            try:
                laboratory = Laboratory.objects.get(id=laboratory_id)
                validated_data['laboratory'] = laboratory
            except Laboratory.DoesNotExist:
                raise serializers.ValidationError("指定的实验室不存在")
        
        return super().update(instance, validated_data)
    
    def get_is_available(self, obj):
        return obj.status == 'AVAILABLE'
    
    def get_current_booking(self, obj):
        from datetime import datetime
        current_booking = BookingRequest.objects.filter(
            equipment=obj,
            status='APPROVED',
            start_time__lte=datetime.now(),
            end_time__gte=datetime.now()
        ).first()
        if current_booking:
            return {
                'user': current_booking.user.real_name,
                'end_time': current_booking.end_time
            }
        return None

class EquipmentDetailSerializer(EquipmentSerializer):
    """设备详情序列化器"""
    maintenance_records = serializers.SerializerMethodField()
    booking_calendar = serializers.SerializerMethodField()
    
    class Meta(EquipmentSerializer.Meta):
        fields = EquipmentSerializer.Meta.fields + ['maintenance_records', 'booking_calendar', 'manual_file']
    
    def get_maintenance_records(self, obj):
        records = obj.maintenance_records.order_by('-created_at')[:5]
        return [{
            'date': record.created_at.date(),
            'type': record.get_maintenance_type_display(),
            'description': record.description
        } for record in records]
    
    def get_booking_calendar(self, obj):
        from datetime import datetime, timedelta
        from django.utils import timezone
        
        # 获取未来7天的预约情况
        start_date = timezone.now()
        end_date = start_date + timedelta(days=7)
        
        bookings = BookingRequest.objects.filter(
            equipment=obj,
            status='APPROVED',
            start_time__gte=start_date,
            end_time__lte=end_date
        ).order_by('start_time')
        
        return [{
            'start_time': booking.start_time,
            'end_time': booking.end_time,
            'user': booking.user.real_name,
            'project': booking.project_name
        } for booking in bookings]

class EquipmentMaintenanceSerializer(serializers.ModelSerializer):
    """设备维护记录序列化器"""
    equipment_name = serializers.CharField(source='equipment.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.real_name', read_only=True)
    
    class Meta:
        model = EquipmentMaintenance
        fields = '__all__'