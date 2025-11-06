# 预约管理URL配置
from django.urls import path
from django.views.decorators.csrf import csrf_exempt
from . import views

app_name = 'booking'

urlpatterns = [
    # 预约申请
    path('create/', views.BookingCreateView.as_view(), name='booking_create'),
    path('list/', views.BookingListView.as_view(), name='booking_list'),
    path('my/', views.BookingListView.as_view(), name='my_bookings'),  # 我的预约
    path('recent/', views.recent_bookings, name='recent_bookings'),  # 最近预约
    path('<int:pk>/', views.BookingDetailView.as_view(), name='booking_detail'),
    path('<int:booking_id>/cancel/', views.cancel_booking, name='cancel_booking'),

    # 审批相关
    path('bookings/<int:booking_id>/approve/', views.approve_booking, name='approve_booking'),
    path('bookings/<int:booking_id>/reject/', views.reject_booking, name='reject_booking'),
    path('bookings/<int:booking_id>/approval-workflow/', views.get_approval_workflow, name='approval_workflow'),
    path('bookings/<int:booking_id>/approval-permissions/', views.check_approval_permissions, name='approval_permissions'),

    # 安全协议
    path('<int:booking_id>/sign-safety/', views.sign_safety_agreement, name='sign_safety'),

    # 设备使用
    path('<int:booking_id>/start/', views.start_usage, name='start_usage'),
    path('<int:booking_id>/end/', views.end_usage, name='end_usage'),
    path('<int:booking_id>/early-return/', views.early_return_equipment, name='early_return'),
    path('<int:booking_id>/feedback/', views.submit_equipment_feedback, name='submit_feedback'),

    # 风险同意书
    path('risk-agreements/', views.RiskAgreementListView.as_view(), name='risk_agreement_list'),
    path('risk-agreements/<int:pk>/', views.RiskAgreementDetailView.as_view(), name='risk_agreement_detail'),
    path('risk-agreements/active/', views.get_active_risk_agreement, name='active_risk_agreement'),
    path('risk-agreement-signatures/', views.upload_risk_signature, name='upload_risk_signature'),
    path('<int:booking_id>/sign-risk/', views.confirm_risk_agreement, name='confirm_risk_agreement'),

    # 移动端签名
    path('api/verify-for-signature/', views.verify_booking_for_signature, name='verify_booking_for_signature'),  # 验证预约信息（用于签名）
    path('<int:booking_id>/generate-mobile-signature/', views.generate_mobile_signature_qr, name='generate_mobile_signature'),
    path('signatures/mobile/', views.submit_mobile_signature, name='submit_mobile_signature'),
    path('mobile-sign/<str:token>/', views.mobile_signature_page, name='mobile_signature_page'),  # 移动端签名页面
    path('mobile-sign-success/', views.mobile_signature_success_page, name='mobile_signature_success'),  # 签名成功页面
    path('api/check-signature-status/<str:token>/', views.check_signature_status, name='check_signature_status'),  # 检查签名状态

    # 签名记录管理
    path('signatures/', views.RiskAgreementSignatureListView.as_view(), name='signature_list'),
    path('signatures/<int:signature_id>/delete/', views.delete_signature, name='delete_signature'),

    # 审计日志
    path('audit-logs/', views.AuditLogListView.as_view(), name='audit_log_list'),

    # 实验室预约相关
    path('laboratory-bookings/', views.laboratory_bookings, name='laboratory_bookings'),
    path('laboratory-bookings/<int:booking_id>/cancel/', views.cancel_laboratory_booking, name='cancel_laboratory_booking'),
    path('laboratory/<int:laboratory_id>/schedule/', views.laboratory_schedule, name='laboratory_schedule'),

    # 实验室反馈
    path('laboratory-feedbacks/', views.LaboratoryFeedbackListCreateView.as_view(), name='laboratory_feedback_list'),
    path('laboratory-feedbacks/<int:pk>/', views.LaboratoryFeedbackDetailView.as_view(), name='laboratory_feedback_detail'),
    path('laboratory/<int:laboratory_id>/feedback-stats/', views.laboratory_feedback_stats, name='laboratory_feedback_stats'),

    # 冲突检测和时间管理
    path('check-conflict/', views.check_booking_conflict, name='check_booking_conflict'),
    path('available-slots/', views.get_available_slots, name='get_available_slots'),
    path('booking-stats/', views.get_booking_stats, name='get_booking_stats'),
]