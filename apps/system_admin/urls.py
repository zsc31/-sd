# 系统管理URL配置
from django.urls import path
from . import views
from .admin_views import dashboard_stats

app_name = 'system_admin'

urlpatterns = [
    # 系统日志
    path('logs/', views.SystemLogListView.as_view(), name='system_logs'),
    
    # 系统配置
    path('config/', views.SystemConfigListView.as_view(), name='system_config'),
    path('config/<int:pk>/', views.SystemConfigDetailView.as_view(), name='system_config_detail'),
    
    # 用户管理
    path('users/', views.UserManagementListView.as_view(), name='user_management'),
    path('users/<int:pk>/', views.UserManagementDetailView.as_view(), name='user_detail'),
    path('users/<int:user_id>/toggle-status/', views.toggle_user_status, name='toggle_user_status'),
    path('users/<int:user_id>/reset-password/', views.reset_user_password, name='reset_password'),
    path('users/<int:user_id>/delete/', views.delete_user, name='delete_user'),
    path('users/update-score/', views.update_user_score, name='update_user_score'),
    
    # 系统统计
    path('statistics/', views.system_statistics, name='system_statistics'),
    
    # 管理后台API
    path('api/dashboard-stats/', dashboard_stats, name='dashboard_stats'),
]