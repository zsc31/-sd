# 审批流程URL配置
from django.urls import path
from . import views

app_name = 'approval'

urlpatterns = [
    path('pending/', views.PendingApprovalsView.as_view(), name='pending_approvals'),
    path('history/', views.ApprovalHistoryView.as_view(), name='approval_history'),
    path('stats/', views.approval_stats, name='approval_stats'),
    path('<int:booking_id>/approve/', views.approve_booking, name='approve_booking'),
    path('<int:booking_id>/status/', views.booking_approval_status, name='approval_status'),
]