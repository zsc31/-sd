# 设备管理视图
from rest_framework import generics, filters, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q
from django.utils import timezone
from .models import Equipment, EquipmentCategory, Laboratory
from .serializers import EquipmentSerializer, EquipmentDetailSerializer, EquipmentCategorySerializer, LaboratorySerializer
from apps.booking.models import BookingRequest, BookingUsage, EquipmentFeedback
from apps.authentication.permissions import IsLabAdminOrSysAdmin, RoleBasedPermission
import qrcode
from io import BytesIO
import base64

class EquipmentListView(generics.ListAPIView):
    """设备列表视图"""
    queryset = Equipment.objects.all()
    serializer_class = EquipmentSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'laboratory', 'status']
    search_fields = ['name', 'model', 'serial_number']
    ordering_fields = ['name', 'created_at', 'status']
    ordering = ['name']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # 按状态筛选
        status_filter = self.request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        # 按分类筛选
        category_filter = self.request.query_params.get('category')
        if category_filter:
            queryset = queryset.filter(category_id=category_filter)
        
        # 按实验室筛选
        lab_filter = self.request.query_params.get('laboratory')
        if lab_filter:
            queryset = queryset.filter(laboratory_id=lab_filter)
        
        # 关键词搜索
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) |
                Q(model__icontains=search) |
                Q(serial_number__icontains=search)
            )
        
        return queryset.select_related('category', 'laboratory')

class EquipmentDetailView(generics.RetrieveAPIView):
    """设备详情视图"""
    queryset = Equipment.objects.all()
    serializer_class = EquipmentDetailSerializer
    permission_classes = []  # 允许所有认证用户查看设备详情
    
    def get_object(self):
        obj = super().get_object()
        # 记录设备查看次数（可用于统计）
        return obj

class EquipmentManageView(generics.ListCreateAPIView):
    """设备管理视图（管理员）"""
    queryset = Equipment.objects.all()
    serializer_class = EquipmentSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'laboratory', 'status']
    search_fields = ['name', 'model', 'serial_number']
    ordering_fields = ['name', 'created_at', 'status']
    ordering = ['name']
    
    def get_permissions(self):
        # GET请求允许所有认证用户，POST请求需要管理员权限
        if self.request.method == 'POST':
            return [IsLabAdminOrSysAdmin()]
        return []
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # 按状态筛选
        status_filter = self.request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        # 按分类筛选
        category_filter = self.request.query_params.get('category')
        if category_filter:
            queryset = queryset.filter(category_id=category_filter)
        
        # 按实验室筛选
        lab_filter = self.request.query_params.get('laboratory')
        if lab_filter:
            queryset = queryset.filter(laboratory_id=lab_filter)
        
        # 关键词搜索
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) |
                Q(model__icontains=search) |
                Q(serial_number__icontains=search)
            )
        
        return queryset.select_related('category', 'laboratory')
    
    def perform_create(self, serializer):
        equipment = serializer.save()
        # 生成二维码
        self.generate_qr_code(equipment)
    
    def generate_qr_code(self, equipment):
        """生成设备二维码"""
        # 生成设备标识符
        qr_data = f"equipment:{equipment.id}:{equipment.qr_code}"

        # 动态获取当前域名，不依赖request对象
        from django.conf import settings
        from django.contrib.sites.shortcuts import get_current_site
        from django.http import HttpRequest

        # 获取基础URL
        base_url = getattr(settings, 'BASE_URL', None)

        # 如果没有配置BASE_URL，尝试动态构建
        if not base_url:
            # 创建一个虚拟请求对象来获取当前域名
            # 注意：这在某些部署环境中可能不准确
            try:
                request = HttpRequest()
                # 使用当前请求的主机（如果有的话）
                if hasattr(self, 'request') and self.request:
                    request = self.request
                    protocol = 'https' if request.is_secure() else 'http'
                    base_url = f"{protocol}://{request.get_host()}"
                else:
                    # 回退到配置的值或默认值
                    base_url = getattr(settings, 'BASE_URL', 'http://localhost:8000')
            except Exception:
                base_url = getattr(settings, 'BASE_URL', 'http://localhost:8000')

        mobile_verify_url = f"{base_url}/mobile-verify/?qr_data={qr_data}"

        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        # 添加移动验证URL，二维码扫码后会跳转到移动验证页面
        qr.add_data(mobile_verify_url)
        qr.make(fit=True)

        # 保存二维码图片（这里简化处理，实际应保存到文件系统）
        img = qr.make_image(fill_color="black", back_color="white")
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        # 可以将二维码保存到设备记录或文件系统

class EquipmentUpdateView(generics.RetrieveUpdateDestroyAPIView):
    """设备更新视图（管理员）"""
    queryset = Equipment.objects.all()
    serializer_class = EquipmentSerializer
    permission_classes = [IsLabAdminOrSysAdmin]

class EquipmentCategoryListView(generics.ListCreateAPIView):
    """设备分类视图"""
    queryset = EquipmentCategory.objects.all().order_by('name')
    serializer_class = EquipmentCategorySerializer
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['name', 'id']
    ordering = ['name']  # 按名称排序，确保分页结果一致
    
    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsLabAdminOrSysAdmin()]
        return []

class EquipmentCategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    """设备分类详情视图（管理员）"""
    queryset = EquipmentCategory.objects.all()
    serializer_class = EquipmentCategorySerializer
    permission_classes = [IsLabAdminOrSysAdmin]
    
    def destroy(self, request, *args, **kwargs):
        """删除设备分类前检查是否有关联设备"""
        category = self.get_object()
        
        # 检查是否有关联的设备
        equipment_count = category.equipments.count()
        if equipment_count > 0:
            return Response({
                'error': f'无法删除该分类，还有 {equipment_count} 个设备使用此分类。请先将这些设备移动到其他分类或删除这些设备。',
                'equipment_count': equipment_count
            }, status=status.HTTP_400_BAD_REQUEST)
        
        return super().destroy(request, *args, **kwargs)

class LaboratoryListView(generics.ListCreateAPIView):
    """实验室列表视图"""
    queryset = Laboratory.objects.all()
    serializer_class = LaboratorySerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'location', 'description']
    ordering_fields = ['name', 'created_at']
    ordering = ['name']
    
    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsLabAdminOrSysAdmin()]
        return []
    
    def get_queryset(self):
        queryset = super().get_queryset()
        # 只显示启用的实验室（除非是管理员查看）
        if not (hasattr(self.request.user, 'role') and self.request.user.role in ['LAB_ADMIN', 'SYS_ADMIN']):
            queryset = queryset.filter(is_active=True)
        return queryset

class LaboratoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    """实验室详情视图"""
    queryset = Laboratory.objects.all()
    serializer_class = LaboratorySerializer
    permission_classes = [IsLabAdminOrSysAdmin]

@api_view(['GET'])
def equipment_qr_code(request, equipment_id):
    """获取设备二维码"""
    try:
        equipment = Equipment.objects.get(id=equipment_id)
        qr_data = f"equipment:{equipment.id}:{equipment.qr_code}"

        # 生成移动端验证URL
        from django.conf import settings
        base_url = getattr(settings, 'BASE_URL', None)

        # 如果没有配置BASE_URL，动态获取
        if not base_url:
            # 检查是否是localhost或127.0.0.1，如果是，尝试使用Referer或X-Forwarded-Host
            host = request.get_host()
            if 'localhost' in host or '127.0.0.1' in host:
                # 尝试从请求头中获取实际域名
                referer = request.META.get('HTTP_REFERER', '')
                if referer:
                    # 从Referer中提取域名
                    from urllib.parse import urlparse
                    parsed = urlparse(referer)
                    # 只取netloc（域名+端口），不包含协议
                    host = parsed.netloc
                    protocol = 'https' if parsed.scheme == 'https' else 'http'
                else:
                    # 使用X-Forwarded-Host头
                    forwarded_host = request.META.get('HTTP_X_FORWARDED_HOST')
                    if forwarded_host:
                        host = forwarded_host
                    protocol = 'https' if request.is_secure() else 'http'
            else:
                # 正常情况，使用当前请求的协议和主机
                protocol = 'https' if request.is_secure() else 'http'

            base_url = f"{protocol}://{host}"

        mobile_verify_url = f"{base_url}/mobile-verify/?qr_data={qr_data}"

        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        # 添加移动验证URL，二维码扫码后会跳转到移动验证页面
        qr.add_data(mobile_verify_url)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        img_str = base64.b64encode(buffer.getvalue()).decode()

        return Response({
            'qr_code': f"data:image/png;base64,{img_str}",
            'equipment': equipment.name
        })
    except Equipment.DoesNotExist:
        return Response({'error': '设备不存在'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['POST'])
@permission_classes([RoleBasedPermission])
def scan_equipment(request):
    """扫描设备二维码"""
    qr_data = request.data.get('qr_data')
    if not qr_data or not qr_data.startswith('equipment:'):
        return Response({'error': '无效的二维码'}, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        _, equipment_id, qr_code = qr_data.split(':')
        equipment = Equipment.objects.get(id=equipment_id, qr_code=qr_code)
        
        return Response({
            'equipment': EquipmentDetailSerializer(equipment).data,
            'message': '扫描成功'
        })
    except (ValueError, Equipment.DoesNotExist):
        return Response({'error': '设备不存在或二维码无效'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['GET'])
@permission_classes([RoleBasedPermission])
def equipment_status(request):
    """获取设备状态概览"""
    try:
        # 获取前10个设备的状态信息
        equipment_list = Equipment.objects.select_related('laboratory').order_by('name')[:10]
        
        status_data = []
        for equipment in equipment_list:
            status_data.append({
                'id': equipment.id,
                'name': equipment.name,
                'location': equipment.laboratory.name if equipment.laboratory else '未分配',
                'status': equipment.status
            })
        
        return Response({'results': status_data})
    except Exception as error:
        return Response({'error': str(error)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['PATCH'])
@permission_classes([IsLabAdminOrSysAdmin])
def update_equipment_status(request, equipment_id):
    """快速修改设备状态（仅管理员）"""
    try:
        equipment = Equipment.objects.get(id=equipment_id)
        new_status = request.data.get('status')
        
        # 验证状态值
        from config import EQUIPMENT_STATUS
        if new_status not in EQUIPMENT_STATUS:
            return Response({'error': '无效的状态值'}, status=status.HTTP_400_BAD_REQUEST)
        
        old_status = equipment.status
        equipment.status = new_status
        equipment.save()
        
        # 记录状态变更日志（可选）
        import logging
        logger = logging.getLogger('django')
        logger.info(f'设备状态修改: {equipment.name} ({equipment.id}) 从 {old_status} 改为 {new_status} - 操作人: {request.user.username}')
        
        return Response({
            'message': '设备状态修改成功',
            'equipment': {
                'id': equipment.id,
                'name': equipment.name,
                'status': equipment.status
            }
        })
    except Equipment.DoesNotExist:
        return Response({'error': '设备不存在'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as error:
        return Response({'error': str(error)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['PATCH'])
@permission_classes([IsLabAdminOrSysAdmin])
def update_laboratory_status(request, laboratory_id):
    """修改实验室状态（启用/禁用）"""
    try:
        laboratory = Laboratory.objects.get(id=laboratory_id)
        is_active = request.data.get('is_active')
        
        if is_active is None:
            return Response({'error': '缺少is_active参数'}, status=status.HTTP_400_BAD_REQUEST)
        
        old_status = laboratory.is_active
        laboratory.is_active = bool(is_active)
        laboratory.save()
        
        # 记录状态变更日志
        import logging
        logger = logging.getLogger('django')
        status_text = '启用' if laboratory.is_active else '禁用'
        logger.info(f'实验室状态修改: {laboratory.name} ({laboratory.id}) {status_text} - 操作人: {request.user.username}')
        
        return Response({
            'message': f'实验室已{status_text}',
            'laboratory': {
                'id': laboratory.id,
                'name': laboratory.name,
                'is_active': laboratory.is_active
            }
        })
    except Laboratory.DoesNotExist:
        return Response({'error': '实验室不存在'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as error:
        return Response({'error': str(error)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
def laboratory_availability(request, laboratory_id):
    """查询实验室可用性"""
    try:
        laboratory = Laboratory.objects.get(id=laboratory_id, is_active=True)
        date = request.GET.get('date')  # YYYY-MM-DD格式
        
        if not date:
            return Response({'error': '缺少日期参数'}, status=status.HTTP_400_BAD_REQUEST)
        
        from datetime import datetime, timedelta
        from django.utils import timezone
        from apps.booking.models import BookingRequest
        
        # 解析日期
        try:
            target_date = datetime.strptime(date, '%Y-%m-%d').date()
        except ValueError:
            return Response({'error': '日期格式错误，请使用YYYY-MM-DD格式'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 查询当天的预约情况
        start_datetime = timezone.make_aware(datetime.combine(target_date, datetime.min.time()))
        end_datetime = start_datetime + timedelta(days=1)
        
        bookings = BookingRequest.objects.filter(
            laboratory=laboratory,
            status__in=['PENDING', 'APPROVED'],
            start_time__lt=end_datetime,
            end_time__gt=start_datetime
        ).count()
        
        # 开放实验室检查容量
        if laboratory.is_open_lab:
            available_slots = max(0, laboratory.capacity - bookings)
            is_available = available_slots > 0
        else:
            is_available = bookings == 0
            available_slots = 1 if is_available else 0
        
        return Response({
            'laboratory': {
                'id': laboratory.id,
                'name': laboratory.name,
                'capacity': laboratory.capacity,
                'is_open_lab': laboratory.is_open_lab
            },
            'date': date,
            'is_available': is_available,
            'available_slots': available_slots,
            'current_bookings': bookings
        })
    except Laboratory.DoesNotExist:
        return Response({'error': '实验室不存在或已禁用'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as error:
        return Response({'error': str(error)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# ==================== 扫码相关API ====================

@api_view(["POST"])
def scan_verify(request):
    """扫码验证设备并检查预约状态"""
    qr_data = request.data.get("qr_data")
    real_name = request.data.get("real_name")  # 移动端验证时传入的姓名
    if not qr_data:
        return Response({"error": "缺少二维码数据"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        if not qr_data.startswith("equipment:"):
            return Response({"error": "无效的二维码格式"}, status=status.HTTP_400_BAD_REQUEST)

        parts = qr_data.split(":")
        if len(parts) != 3:
            return Response({"error": "二维码格式错误"}, status=status.HTTP_400_BAD_REQUEST)

        _, equipment_id, qr_code = parts
        equipment = Equipment.objects.get(id=equipment_id, qr_code=qr_code)

        now = timezone.now()

        # 构建查询条件
        booking_filters = {
            "equipment": equipment,
            "status": "APPROVED",
            "start_time__lte": now,
            "end_time__gte": now
        }

        # 如果传入了real_name，使用姓名验证；否则使用当前登录用户
        if real_name:
            booking_filters["user__real_name"] = real_name
        else:
            # 需要登录用户
            if not request.user.is_authenticated:
                return Response({"error": "请先登录"}, status=status.HTTP_401_UNAUTHORIZED)
            booking_filters["user"] = request.user

        user_bookings = BookingRequest.objects.filter(**booking_filters).order_by("-start_time")

        if real_name and not user_bookings.exists():
            return Response({
                "success": False,
                "error": "未找到该姓名的有效预约记录"
            }, status=status.HTTP_404_NOT_FOUND)

        current_booking = None
        usage_status = None
        for booking in user_bookings:
            try:
                usage = booking.usage
                if not usage.is_completed:
                    current_booking = booking
                    usage_status = usage.usage_status
                    break
            except BookingUsage.DoesNotExist:
                current_booking = booking
                usage_status = "NOT_STARTED"
                break

        return Response({
            "success": True,
            "equipment": {
                "id": equipment.id,
                "name": equipment.name,
                "model": equipment.model,
                "location": equipment.location,
                "status": equipment.status,
                "category": {
                    "id": equipment.category.id,
                    "name": equipment.category.name,
                    "is_high_risk": equipment.category.is_high_risk
                },
                "safety_notice": equipment.safety_notice
            },
            "booking": {
                "booking_id": current_booking.booking_id if current_booking else None,
                "start_time": current_booking.start_time.isoformat() if current_booking else None,
                "end_time": current_booking.end_time.isoformat() if current_booking else None,
                "status": current_booking.status if current_booking else None,
                "usage_status": usage_status,
                "user_name": current_booking.user.real_name if current_booking else None
            },
            "can_start_use": current_booking is not None and usage_status == "NOT_STARTED",
            "can_return": current_booking is not None and usage_status not in ["NOT_STARTED", None]
        })

    except Equipment.DoesNotExist:
        return Response({"error": "设备不存在或二维码无效"}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({"error": f"验证失败: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(["POST"])
def start_equipment_usage(request):
    """开始使用设备"""
    qr_data = request.data.get("qr_data")
    real_name = request.data.get("real_name")  # 移动端验证时传入的姓名

    if not qr_data:
        return Response({"error": "缺少二维码数据"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        parts = qr_data.split(":")
        if len(parts) != 3:
            return Response({"error": "二维码格式错误"}, status=status.HTTP_400_BAD_REQUEST)

        _, equipment_id, qr_code = parts
        equipment = Equipment.objects.get(id=equipment_id, qr_code=qr_code)

        now = timezone.now()

        # 构建查询条件
        booking_filters = {
            "equipment": equipment,
            "status": "APPROVED",
            "start_time__lte": now,
            "end_time__gte": now
        }

        # 如果传入了real_name，使用姓名验证；否则使用当前登录用户
        if real_name:
            booking_filters["user__real_name"] = real_name
        else:
            # 需要登录用户
            if not request.user.is_authenticated:
                return Response({"error": "请先登录"}, status=status.HTTP_401_UNAUTHORIZED)
            booking_filters["user"] = request.user

        booking = BookingRequest.objects.filter(**booking_filters).first()

        if not booking:
            return Response({"error": "没有有效的预约记录"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            usage = booking.usage
            if usage.actual_start_time:
                return Response({"error": "设备已经开始使用"}, status=status.HTTP_400_BAD_REQUEST)
        except BookingUsage.DoesNotExist:
            usage = BookingUsage.objects.create(
                booking=booking,
                actual_start_time=now,
                usage_status="NORMAL"
            )

        equipment.status = "OCCUPIED"
        equipment.save()

        return Response({
            "success": True,
            "message": "开始使用设备成功",
            "usage": {
                "booking_id": booking.booking_id,
                "start_time": usage.actual_start_time.isoformat()
            }
        })

    except Equipment.DoesNotExist:
        return Response({"error": "设备不存在"}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({"error": f"操作失败: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(["POST"])
def return_equipment(request):
    """归还设备"""
    qr_data = request.data.get("qr_data")
    usage_notes = request.data.get("usage_notes", "")
    real_name = request.data.get("real_name")  # 移动端验证时传入的姓名

    if not qr_data:
        return Response({"error": "缺少二维码数据"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        parts = qr_data.split(":")
        if len(parts) != 3:
            return Response({"error": "二维码格式错误"}, status=status.HTTP_400_BAD_REQUEST)

        _, equipment_id, qr_code = parts
        equipment = Equipment.objects.get(id=equipment_id, qr_code=qr_code)

        now = timezone.now()

        # 构建查询条件
        booking_filters = {
            "equipment": equipment,
            "status": "APPROVED"
        }

        # 如果传入了real_name，使用姓名验证；否则使用当前登录用户
        if real_name:
            booking_filters["user__real_name"] = real_name
        else:
            # 需要登录用户
            if not request.user.is_authenticated:
                return Response({"error": "请先登录"}, status=status.HTTP_401_UNAUTHORIZED)
            booking_filters["user"] = request.user

        booking = BookingRequest.objects.filter(**booking_filters).order_by("-start_time").first()

        if not booking:
            return Response({"error": "没有找到相关的预约记录"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            usage = booking.usage
            if not usage.actual_start_time:
                return Response({"error": "设备尚未开始使用"}, status=status.HTTP_400_BAD_REQUEST)

            if usage.is_completed:
                return Response({"error": "设备已经归还"}, status=status.HTTP_400_BAD_REQUEST)
        except BookingUsage.DoesNotExist:
            return Response({"error": "没有使用记录，无法归还"}, status=status.HTTP_400_BAD_REQUEST)

        usage.actual_end_time = now
        usage.usage_notes = usage_notes
        usage.is_completed = True
        usage.save()

        equipment.status = "AVAILABLE"
        equipment.save()

        return Response({
            "success": True,
            "message": "设备归还成功",
            "usage": {
                "booking_id": booking.booking_id,
                "start_time": usage.actual_start_time.isoformat(),
                "end_time": usage.actual_end_time.isoformat()
            }
        })

    except Equipment.DoesNotExist:
        return Response({"error": "设备不存在"}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({"error": f"操作失败: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(["POST"])
@permission_classes([RoleBasedPermission])
def submit_feedback(request):
    """提交设备反馈"""
    qr_data = request.data.get("qr_data")
    equipment_condition = request.data.get("equipment_condition", "GOOD")
    usage_experience = request.data.get("usage_experience", "SATISFIED")
    feedback_content = request.data.get("feedback_content", "")
    needs_maintenance = request.data.get("needs_maintenance", False)
    maintenance_description = request.data.get("maintenance_description", "")

    if not qr_data:
        return Response({"error": "缺少二维码数据"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        parts = qr_data.split(":")
        if len(parts) != 3:
            return Response({"error": "二维码格式错误"}, status=status.HTTP_400_BAD_REQUEST)

        _, equipment_id, qr_code = parts
        equipment = Equipment.objects.get(id=equipment_id, qr_code=qr_code)

        booking = BookingRequest.objects.filter(
            user=request.user,
            equipment=equipment,
            status="APPROVED"
        ).order_by("-start_time").first()

        if not booking:
            return Response({"error": "没有找到相关的预约记录"}, status=status.HTTP_400_BAD_REQUEST)

        if hasattr(booking, "feedback"):
            return Response({"error": "已经提交过反馈"}, status=status.HTTP_400_BAD_REQUEST)

        feedback = EquipmentFeedback.objects.create(
            booking=booking,
            user=request.user,
            equipment_condition=equipment_condition,
            usage_experience=usage_experience,
            feedback_content=feedback_content,
            needs_maintenance=needs_maintenance,
            maintenance_description=maintenance_description
        )

        return Response({
            "success": True,
            "message": "反馈提交成功",
            "feedback": {
                "id": feedback.id,
                "equipment_condition": feedback.get_equipment_condition_display(),
                "usage_experience": feedback.get_usage_experience_display(),
                "created_at": feedback.created_at.isoformat()
            }
        })

    except Equipment.DoesNotExist:
        return Response({"error": "设备不存在"}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({"error": f"提交失败: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(["POST"])
@permission_classes([])  # 允许匿名访问
def submit_risk_signature(request):
    """提交高风险设备风险同意书签名"""
    qr_data = request.data.get("qr_data")
    real_name = request.data.get("real_name")
    signature_data = request.data.get("signature_data")  # Base64编码的签名图片
    booking_id = request.data.get("booking_id")

    if not qr_data:
        return Response({"error": "缺少二维码数据"}, status=status.HTTP_400_BAD_REQUEST)

    if not real_name:
        return Response({"error": "缺少用户姓名"}, status=status.HTTP_400_BAD_REQUEST)

    if not signature_data:
        return Response({"error": "缺少签名数据"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        parts = qr_data.split(":")
        if len(parts) != 3:
            return Response({"error": "二维码格式错误"}, status=status.HTTP_400_BAD_REQUEST)

        _, equipment_id, qr_code = parts
        equipment = Equipment.objects.get(id=equipment_id, qr_code=qr_code)

        # 验证设备是否为高风险设备
        if not equipment.category.is_high_risk:
            return Response({"error": "该设备不是高风险设备，无需签署风险同意书"}, status=status.HTTP_400_BAD_REQUEST)

        # 查找对应的预约记录
        now = timezone.now()

        # 如果提供了booking_id（booking_id是UUID字符串，不是整数id），需要先查找对应的BookingRequest
        booking = None
        if booking_id:
            try:
                # booking_id实际上是booking对象的booking_id字段（UUID字符串），不是主键id
                booking = BookingRequest.objects.filter(
                    booking_id=booking_id,
                    equipment=equipment,
                    user__real_name=real_name,
                    status="APPROVED",
                    start_time__lte=now,
                    end_time__gte=now
                ).first()
            except Exception as e:
                # 如果booking_id格式不对，尝试按用户姓名和时间范围查找
                booking = None

        # 如果没有找到，使用姓名和设备查找（预约流程允许未审批的预约）
        if not booking:
            # 尝试查找已审批且在时间范围内的预约（设备使用流程）
            booking = BookingRequest.objects.filter(
                equipment=equipment,
                user__real_name=real_name,
                status="APPROVED",
                start_time__lte=now,
                end_time__gte=now
            ).order_by("-created_at").first()

            # 如果没找到，允许查找任意状态的预约（预约流程）
            if not booking:
                booking = BookingRequest.objects.filter(
                    equipment=equipment,
                    user__real_name=real_name
                ).order_by("-created_at").first()

                if booking:
                    # 注意：在预约流程中，状态为PENDING是正常的（正在等待审批）
                    # 风险同意书的签署是预约流程的一部分，不是使用流程的一部分

                    # 如果预约时间已过期
                    if booking.end_time and now > booking.end_time:
                        return Response({
                            "error": "预约时间已过期，无法签署风险同意书",
                            "booking_status": booking.status
                        }, status=status.HTTP_400_BAD_REQUEST)

        # 如果没有找到预约记录，创建新的预约记录（预约流程中）
        if not booking:
            print(f"No booking found, creating new booking for user '{real_name}' and equipment '{equipment.name}'")
            try:
                # 获取用户对象
                from apps.authentication.models import User
                user = User.objects.get(real_name=real_name)

                # 创建新的预约记录（使用默认时间，如当前时间开始，2小时后结束）
                default_start = now
                default_end = now + timedelta(hours=2)

                booking = BookingRequest.objects.create(
                    user=user,
                    equipment=equipment,
                    status="PENDING",  # 新创建的预约状态为待审批
                    start_time=default_start,
                    end_time=default_end,
                    requires_risk_agreement=True,  # 高风险设备需要风险同意书
                    purpose="高风险设备预约（通过移动端签署风险同意书）",
                    booking_id=f"QR_{int(now.timestamp())}_{user.id}_{equipment.id}"  # 生成临时预约ID
                )
                print(f"Created new booking: {booking.booking_id}")
            except User.DoesNotExist:
                return Response({
                    "error": f'用户 "{real_name}" 不存在，无法创建预约记录'
                }, status=status.HTTP_404_NOT_FOUND)
            except Exception as e:
                import traceback
                traceback.print_exc()
                return Response({
                    "error": f"创建预约记录失败: {str(e)}"
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        # 检查是否已经签署过风险同意书
        from apps.booking.models import RiskAgreementSignature
        existing_signature = RiskAgreementSignature.objects.filter(booking=booking).first()
        if existing_signature:
            return Response({
                "success": True,
                "message": "风险同意书已经签署过",
                "signature_id": existing_signature.id
            })

        # 获取或创建默认的风险同意书模板
        from apps.booking.models import RiskAgreement
        agreement, created = RiskAgreement.objects.get_or_create(
            version="1.0",
            defaults={
                "title": "高风险设备使用风险同意书",
                "content": f"""
本同意书是关于使用设备：{equipment.name}
型号：{equipment.model or '未设置'}
位置：{equipment.location or '未设置'}

使用风险告知：
1. 本设备为高风险设备，使用过程中可能存在安全风险。
2. 使用前请仔细阅读设备安全须知和操作规程。
3. 使用时请做好必要的防护措施。
4. 如发生意外情况，请立即停止使用并联系管理人员。

本人已充分了解以上风险，并承诺严格遵守操作规程，做好防护措施，
如因违规操作导致意外事故，本人将承担相应责任。
                """.strip(),
                "is_active": True
            }
        )

        # 如果需要创建文件来存储Base64图片数据
        import base64
        from django.core.files.base import ContentFile
        from django.core.files.storage import default_storage

        # 解码Base64图片数据，添加错误处理
        try:
            # 处理可能的data:image/png;base64,前缀
            if ';base64,' in signature_data:
                format, imgstr = signature_data.split(';base64,', 1)
            else:
                # 如果没有前缀，假设整个就是Base64数据
                format = 'data:image/png'
                imgstr = signature_data

            # 提取文件扩展名
            if '/' in format:
                ext = format.split('/')[-1].split(';')[0]  # 例如: png, jpeg
            else:
                ext = 'png'  # 默认扩展名

            # 解码Base64数据
            image_data = base64.b64decode(imgstr)
            data = ContentFile(image_data, name=f'signature_{booking.booking_id}.{ext}')
        except Exception as e:
            return Response({"error": f"签名图片数据格式错误: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

        # 创建签名记录
        signature = RiskAgreementSignature.objects.create(
            booking=booking,
            agreement=agreement,
            user=booking.user,
            signature_image=data,  # 使用ImageField存储图片文件
            signature_vector_data={"base64": signature_data},  # 存储原始Base64数据
            qr_code_token=qr_code,
            signed_via_mobile=True,
            ip_address=request.META.get('REMOTE_ADDR'),
            user_agent=request.META.get('HTTP_USER_AGENT', '')
        )

        # 更新预约记录，标记风险同意书已签署
        booking.risk_agreement_signed = True
        booking.save()

        return Response({
            "success": True,
            "message": "风险同意书签署成功",
            "signature_id": signature.id,
            "signed_at": signature.signed_at.isoformat()
        })

    except Equipment.DoesNotExist:
        return Response({"error": "设备不存在"}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({"error": f"签名提交失败: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
