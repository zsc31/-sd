# 设备管理URL配置
from django.urls import path
from . import views

app_name = 'equipment'

urlpatterns = [
    # 设备REST API
    path('', views.EquipmentManageView.as_view(), name='equipment_list_create'), # GET获取列表，POST创建设备
    path('<int:pk>/', views.EquipmentUpdateView.as_view(), name='equipment_update'), # PUT/DELETE单个设备（管理员）
    path('<int:pk>/detail/', views.EquipmentDetailView.as_view(), name='equipment_detail'), # GET设备详情（所有用户）
    
    # 设备浏览（兼容旧路径）
    path('list/', views.EquipmentListView.as_view(), name='equipment_list'),
    path('status/', views.equipment_status, name='equipment_status'), # 设备状态概览
    path('<int:equipment_id>/status/', views.update_equipment_status, name='update_equipment_status'), # 快速修改设备状态
    path('<int:equipment_id>/qr-code/', views.equipment_qr_code, name='equipment_qr_code'),
    path('scan/', views.scan_equipment, name='scan_equipment'),

    # 扫码相关API
    path('scan/verify/', views.scan_verify, name='scan_verify'),
    path('scan/start-use/', views.start_equipment_usage, name='start_equipment_usage'),
    path('scan/return/', views.return_equipment, name='return_equipment'),
    path('scan/feedback/', views.submit_feedback, name='submit_feedback'),
    path('scan/submit-risk-signature/', views.submit_risk_signature, name='submit_risk_signature'),

    # 设备管理（管理员）
    path('manage/', views.EquipmentManageView.as_view(), name='equipment_manage'),
    path('manage/<int:pk>/', views.EquipmentUpdateView.as_view(), name='equipment_update'),
    
    # 分类和实验室
    path('categories/', views.EquipmentCategoryListView.as_view(), name='equipment_categories'),
    path('categories/<int:pk>/', views.EquipmentCategoryDetailView.as_view(), name='equipment_category_detail'),
    path('laboratories/', views.LaboratoryListView.as_view(), name='laboratories'),
    path('laboratories/<int:pk>/', views.LaboratoryDetailView.as_view(), name='laboratory_detail'),
    path('laboratories/<int:laboratory_id>/status/', views.update_laboratory_status, name='update_laboratory_status'),
    path('laboratories/<int:laboratory_id>/availability/', views.laboratory_availability, name='laboratory_availability'),
]