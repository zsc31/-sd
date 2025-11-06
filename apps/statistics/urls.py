# 统计报表URL配置
from django.urls import path
from . import views

app_name = 'statistics'

urlpatterns = [
    path('dashboard/', views.dashboard_overview, name='dashboard'),
    path('equipment-utilization/', views.equipment_utilization, name='equipment_utilization'),
    path('booking-trends/', views.booking_trends, name='booking_trends'),
    path('user-activity/', views.user_activity_report, name='user_activity'),
    path('export-usage/', views.export_usage_report, name='export_usage'),
    path('maintenance-report/', views.maintenance_report, name='maintenance_report'),
]