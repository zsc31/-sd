# 维护报修URL配置
from django.urls import path
from . import views
from . import data_monitor_api

app_name = 'maintenance'

urlpatterns = [
    path('repair/create/', views.RepairRequestCreateView.as_view(), name='repair_create'),
    path('repair/list/', views.RepairRequestListView.as_view(), name='repair_list'),
    path('repair/<int:pk>/', views.RepairRequestDetailView.as_view(), name='repair_detail'),
    path('repair/<int:repair_id>/assign/', views.assign_repair, name='assign_repair'),
    path('repair/<int:repair_id>/complete/', views.complete_repair, name='complete_repair'),
    path('repair/statistics/', views.repair_statistics, name='repair_statistics'),
    path('notifications/', views.maintenance_notifications, name='maintenance_notifications'),
    
    # 数据监控API
    path('data/quality/', data_monitor_api.check_data_quality, name='check_data_quality'),
    path('data/sync-status/', data_monitor_api.check_sync_status, name='check_sync_status'),
    path('data/anomalies/', data_monitor_api.detect_anomalies, name='detect_anomalies'),
    path('data/recommendations/', data_monitor_api.generate_recommendations, name='generate_recommendations'),
    path('data/monitor-report/', data_monitor_api.data_monitor_report, name='data_monitor_report'),
]