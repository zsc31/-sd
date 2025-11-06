# 预约序列化器
from rest_framework import serializers
from django.utils import timezone
from datetime import timedelta
from .models import BookingRequest, BookingApproval, BookingUsage, AutoApprovalRule, RiskAgreement, RiskAgreementSignature, AuditLog, EquipmentFeedback, LaboratoryFeedback
from apps.equipment.models import Equipment, Laboratory
from apps.authentication.models import User
from config import BOOKING_ADVANCE_HOURS, MAX_BOOKING_DURATION

class BookingRequestSerializer(serializers.ModelSerializer):
    """预约申请序列化器"""
    equipment_name = serializers.SerializerMethodField()
    equipment_model = serializers.SerializerMethodField()
    equipment_location = serializers.CharField(source='equipment.location', read_only=True)
    laboratory_name = serializers.CharField(source='laboratory.name', read_only=True)
    user_name = serializers.CharField(source='user.real_name', read_only=True)
    user_phone = serializers.CharField(source='user.phone', read_only=True)
    duration_hours = serializers.SerializerMethodField()
    can_cancel = serializers.SerializerMethodField()
    equipment_info = serializers.SerializerMethodField()  # 重命名为equipment_info避免冲突
    usage_status = serializers.SerializerMethodField()  # 使用状态
    can_start_usage = serializers.SerializerMethodField()  # 是否可以开始使用
    
    class Meta:
        model = BookingRequest
        fields = ['id', 'booking_id', 'user', 'user_name', 'user_phone', 'equipment', 'equipment_info', 'equipment_name', 'equipment_model', 'equipment_location',
                 'laboratory', 'laboratory_name', 'start_time', 'end_time', 'duration_hours',
                 'project_name', 'project_description', 'participant_count', 'supervisor', 'supervisor_name', 
                 'status', 'safety_agreement_signed', 'requires_risk_agreement', 'risk_agreement_signed', 'can_cancel', 'usage_status', 'can_start_usage', 'created_at']
        read_only_fields = ['id', 'booking_id', 'user', 'status', 'created_at']
    
    def get_duration_hours(self, obj):
        if obj.start_time and obj.end_time:
            duration = obj.end_time - obj.start_time
            return duration.total_seconds() / 3600
        return 0
    
    def get_can_cancel(self, obj):
        if obj.status not in ['PENDING', 'APPROVED']:
            return False
        # 开始前2小时内不能取消
        return obj.start_time > timezone.now() + timedelta(hours=2)
    
    def get_equipment_info(self, obj):
        """获取设备完整信息"""
        if obj.equipment:
            return {
                'id': obj.equipment.id,
                'name': obj.equipment.name,
                'model': obj.equipment.model,
                'category': obj.equipment.category.name if obj.equipment.category else None
            }
        return None
    
    def get_usage_status(self, obj):
        """获取使用状态"""
        try:
            usage = obj.usage
            if usage.is_completed:
                return 'COMPLETED'
            elif usage.is_early_return:
                return 'EARLY_RETURNED'
            elif usage.actual_start_time and not usage.actual_end_time:
                return 'IN_USE'
            elif usage.actual_start_time:
                return 'STARTED'
            else:
                return 'NOT_STARTED'
        except:
            return 'NOT_STARTED'
    
    def get_can_start_usage(self, obj):
        """是否可以开始使用"""
        if obj.status != 'APPROVED':
            return False
        
        # 检查是否已经有使用记录
        try:
            usage = obj.usage
            if usage.actual_start_time:
                return False  # 已经开始使用
        except:
            pass  # 没有使用记录，可以开始
        
        # 检查时间范围
        now = timezone.now()
        return now >= obj.start_time and now <= obj.end_time
    
    def get_equipment_name(self, obj):
        """获取设备名称，如果是实验室预约则返回实验室名称"""
        if obj.equipment:
            return obj.equipment.name
        elif obj.laboratory:
            return obj.laboratory.name
        return None
    
    def get_equipment_model(self, obj):
        """获取设备型号，如果是实验室预约则返回实验室类型"""
        if obj.equipment:
            return obj.equipment.model
        elif obj.laboratory:
            return f"实验室-{obj.laboratory.get_lab_type_display()}" if obj.laboratory.lab_type else "实验室"
        return None

    
    def validate(self, attrs):
        import logging
        logger = logging.getLogger(__name__)
        
        logger.info("=== BookingRequestSerializer 验证调试信息 ===")
        logger.info(f"接收到的属性: {attrs}")
        
        start_time = attrs.get('start_time')
        end_time = attrs.get('end_time')
        equipment = attrs.get('equipment')
        laboratory = attrs.get('laboratory')
        
        logger.info(f"开始时间: {start_time}")
        logger.info(f"结束时间: {end_time}")
        logger.info(f"设备: {equipment}")
        logger.info(f"实验室: {laboratory}")
        
        # 必须选择设备或实验室
        if not equipment and not laboratory:
            raise serializers.ValidationError('必须选择设备或实验室')
        
        # 如果选择了设备，自动设置实验室
        if equipment and not laboratory:
            attrs['laboratory'] = equipment.laboratory
            laboratory = equipment.laboratory
            logger.info(f"自动设置实验室: {laboratory}")
        
        # 时间验证
        if start_time >= end_time:
            raise serializers.ValidationError('结束时间必须晚于开始时间')
        
        # 提前预约时间验证（允许即时预约）
        now = timezone.now()
        if BOOKING_ADVANCE_HOURS > 0 and start_time < now + timedelta(hours=BOOKING_ADVANCE_HOURS):
            raise serializers.ValidationError(f'必须提前{BOOKING_ADVANCE_HOURS}小时预约')
        elif end_time < now:  # 只有结束时间早于当前时间才报错，允许跨天预约
            raise serializers.ValidationError('预约结束时间不能早于当前时间')
        
        # 最大预约时长验证
        duration = (end_time - start_time).total_seconds() / 3600
        if duration > MAX_BOOKING_DURATION:
            raise serializers.ValidationError(f'单次预约不能超过{MAX_BOOKING_DURATION}小时')
        
        # 指导教师姓名验证
        supervisor_name = attrs.get('supervisor_name', '').strip()
        # 设备预约必须有指导教师，实验室预约可选
        if equipment and not supervisor_name:
            raise serializers.ValidationError('设备预约必须填写指导教师姓名')
        if supervisor_name and (len(supervisor_name) < 2 or len(supervisor_name) > 50):
            raise serializers.ValidationError('指导教师姓名长度应在2-50个字符之间')
        
        # 尝试根据姓名自动设置supervisor外键
        if supervisor_name and not attrs.get('supervisor'):
            try:
                teacher = User.objects.filter(
                    role='TEACHER', 
                    real_name__icontains=supervisor_name
                ).first()
                if teacher:
                    attrs['supervisor'] = teacher
                    logger.info(f"自动设置指导教师外键: {teacher.real_name}")
            except Exception as e:
                logger.warning(f"自动设置指导教师外键失败: {e}")
                # 失败不影响预约创建，只是没有外键关联
        
        # 时间冲突检查
        self._check_time_conflict(attrs)
        
        return attrs
    
    def _check_time_conflict(self, attrs):
        """检查时间冲突"""
        start_time = attrs.get('start_time')
        end_time = attrs.get('end_time')
        equipment = attrs.get('equipment')
        laboratory = attrs.get('laboratory')

        # 构建冲突查询
        conflict_query = BookingRequest.objects.filter(
            status__in=['PENDING', 'APPROVED'],
            start_time__lt=end_time,
            end_time__gt=start_time
        )

        if equipment:
            conflict_query = conflict_query.filter(equipment=equipment)
        elif laboratory:
            conflict_query = conflict_query.filter(laboratory=laboratory)
            # 开放实验室允许多人预约
            if laboratory.is_open_lab:
                current_bookings = conflict_query.count()
                if current_bookings >= laboratory.capacity:
                    raise serializers.ValidationError('该时间段实验室已满')
                return  # 开放实验室不需要进一步检查

        # 排除当前编辑的预约
        if self.instance:
            conflict_query = conflict_query.exclude(id=self.instance.id)

        # 检查每个冲突的预约，排除已完成使用的预约
        for conflict in conflict_query.select_related('user', 'equipment', 'laboratory').prefetch_related('usage'):
            # 检查是否已经完成使用（包括提前归还）
            is_booking_finished = False
            if hasattr(conflict, 'usage') and conflict.usage:
                # 如果使用记录存在且已完成，则该预约不再占用设备
                if conflict.usage.is_completed:
                    is_booking_finished = True
                # 如果是提前归还，也认为已完成
                elif conflict.usage.is_early_return:
                    is_booking_finished = True

            # 如果预约已完成，则不视为冲突
            if is_booking_finished:
                continue

            # 否则视为冲突
            raise serializers.ValidationError('该时间段已被预约')

class BookingApprovalSerializer(serializers.ModelSerializer):
    """审批记录序列化器"""
    approver_name = serializers.CharField(source='approver.real_name', read_only=True)
    booking_info = serializers.SerializerMethodField()
    
    class Meta:
        model = BookingApproval
        fields = ['id', 'booking', 'approver', 'approver_name', 'approval_level', 
                 'action', 'comment', 'booking_info', 'created_at']
        read_only_fields = ['id', 'approver', 'created_at']
    
    def get_booking_info(self, obj):
        return {
            'booking_id': obj.booking.booking_id,
            'user_name': obj.booking.user.real_name,
            'project_name': obj.booking.project_name
        }

class BookingUsageSerializer(serializers.ModelSerializer):
    """使用记录序列化器"""
    booking_info = serializers.SerializerMethodField()
    
    class Meta:
        model = BookingUsage
        fields = ['id', 'booking', 'actual_start_time', 'actual_end_time', 
                 'usage_status', 'usage_notes', 'fault_description', 
                 'is_completed', 'booking_info']
    
    def get_booking_info(self, obj):
        return {
            'booking_id': obj.booking.booking_id,
            'equipment_name': obj.booking.equipment.name if obj.booking.equipment else obj.booking.laboratory.name
        }

class AutoApprovalRuleSerializer(serializers.ModelSerializer):
    """自动审批规则序列化器"""
    category_name = serializers.CharField(source='equipment_category.name', read_only=True)
    
    class Meta:
        model = AutoApprovalRule
        fields = '__all__'

class RiskAgreementSerializer(serializers.ModelSerializer):
    """风险同意书序列化器"""
    created_by_name = serializers.CharField(source='created_by.real_name', read_only=True)
    
    class Meta:
        model = RiskAgreement
        fields = ['id', 'title', 'content', 'version', 'is_active', 'created_by', 'created_by_name', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_by', 'created_at', 'updated_at']

class RiskAgreementSignatureSerializer(serializers.ModelSerializer):
    """风险同意书签名序列化器"""
    user = serializers.SerializerMethodField() # 用户详细信息
    booking = serializers.SerializerMethodField() # 预约详细信息
    agreement_title = serializers.CharField(source='agreement.title', read_only=True)
    
    class Meta:
        model = RiskAgreementSignature
        fields = ['id', 'booking', 'agreement', 'agreement_title', 'user', 
                 'signature_image', 'ip_address', 'user_agent', 'is_confirmed', 'signed_at']
        read_only_fields = ['id', 'user', 'ip_address', 'user_agent', 'signed_at']
    
    def get_user(self, obj):
        """获取用户信息"""
        return {
            'id': obj.user.id,
            'username': obj.user.username,
            'first_name': obj.user.first_name,
            'last_name': obj.user.last_name,
            'real_name': getattr(obj.user, 'real_name', '')
        }
    
    def get_booking(self, obj):
        """获取预约信息"""
        return {
            'id': obj.booking.id,
            'booking_id': obj.booking.booking_id,
            'equipment': {
                'id': obj.booking.equipment.id,
                'name': obj.booking.equipment.name,
                'model': obj.booking.equipment.model
            }
        }
    
    def validate_signature_image(self, value):
        """验证签名图片格式和大小"""
        if value:
            # 检查文件格式
            allowed_formats = ['jpg', 'jpeg', 'png']
            file_extension = value.name.split('.')[-1].lower()
            if file_extension not in allowed_formats:
                raise serializers.ValidationError('签名图片只支持 JPG 和 PNG 格式')
            
            # 检查文件大小 (10MB)
            if value.size > 10 * 1024 * 1024:
                raise serializers.ValidationError('签名图片大小不能超过 10MB')
        
        return value

class AuditLogSerializer(serializers.ModelSerializer):
    """审计日志序列化器"""
    user_name = serializers.CharField(source='user.real_name', read_only=True)
    action_display = serializers.CharField(source='get_action_display', read_only=True)
    
    class Meta:
        model = AuditLog
        fields = ['id', 'user', 'user_name', 'action', 'action_display', 'model_name', 
                 'object_id', 'object_repr', 'changes', 'ip_address', 'user_agent', 'created_at']
        read_only_fields = ['id', 'created_at']

class EquipmentFeedbackSerializer(serializers.ModelSerializer):
    """设备反馈序列化器"""
    user_name = serializers.CharField(source='user.real_name', read_only=True)
    equipment_name = serializers.SerializerMethodField()
    booking_info = serializers.SerializerMethodField()
    equipment_condition_display = serializers.CharField(source='get_equipment_condition_display', read_only=True)
    usage_experience_display = serializers.CharField(source='get_usage_experience_display', read_only=True)
    maintenance_priority_display = serializers.CharField(source='get_maintenance_priority_display', read_only=True)
    
    class Meta:
        model = EquipmentFeedback
        fields = ['id', 'booking', 'booking_info', 'user', 'user_name', 'equipment_name',
                 'equipment_condition', 'equipment_condition_display', 
                 'usage_experience', 'usage_experience_display',
                 'feedback_content', 'needs_maintenance', 'maintenance_description',
                 'maintenance_priority', 'maintenance_priority_display',
                 'images', 'is_anonymous', 'created_at']
        read_only_fields = ['id', 'user', 'created_at']
    
    def get_equipment_name(self, obj):
        """获取设备名称"""
        if obj.booking.equipment:
            return obj.booking.equipment.name
        elif obj.booking.laboratory:
            return obj.booking.laboratory.name
        return '未知设备'
    
    def get_booking_info(self, obj):
        """获取预约信息"""
        return {
            'booking_id': obj.booking.booking_id,
            'start_time': obj.booking.start_time,
            'end_time': obj.booking.end_time,
            'project_name': obj.booking.project_name
        }

class LaboratoryFeedbackSerializer(serializers.ModelSerializer):
    """实验室反馈序列化器"""
    user_name = serializers.CharField(source='user.real_name', read_only=True)
    laboratory_name = serializers.SerializerMethodField()
    booking_info = serializers.SerializerMethodField()
    environment_rating_display = serializers.CharField(source='get_environment_rating_display', read_only=True)
    equipment_availability_display = serializers.CharField(source='get_equipment_availability_display', read_only=True)
    cleanliness_rating_display = serializers.CharField(source='get_cleanliness_rating_display', read_only=True)
    safety_rating_display = serializers.CharField(source='get_safety_rating_display', read_only=True)
    overall_satisfaction_display = serializers.CharField(source='get_overall_satisfaction_display', read_only=True)
    maintenance_priority_display = serializers.CharField(source='get_maintenance_priority_display', read_only=True)
    
    class Meta:
        model = LaboratoryFeedback
        fields = ['id', 'booking', 'booking_info', 'user', 'user_name', 'laboratory_name',
                 'environment_rating', 'environment_rating_display',
                 'equipment_availability', 'equipment_availability_display',
                 'cleanliness_rating', 'cleanliness_rating_display',
                 'safety_rating', 'safety_rating_display',
                 'overall_satisfaction', 'overall_satisfaction_display',
                 'feedback_content', 'suggestions', 'needs_maintenance', 'maintenance_description',
                 'maintenance_priority', 'maintenance_priority_display',
                 'images', 'is_anonymous', 'created_at']
        read_only_fields = ['id', 'user', 'created_at']
    
    def get_laboratory_name(self, obj):
        """获取实验室名称"""
        if obj.booking.laboratory:
            return obj.booking.laboratory.name
        return '未知实验室'
    
    def get_booking_info(self, obj):
        """获取预约信息"""
        return {
            'booking_id': obj.booking.booking_id,
            'start_time': obj.booking.start_time,
            'end_time': obj.booking.end_time,
            'project_name': obj.booking.project_name,
            'participant_count': obj.booking.participant_count
        }