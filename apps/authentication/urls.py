# 认证URL配置
from django.urls import path, include
from . import views

app_name = 'authentication'

urlpatterns = [
    path('login/', views.LoginView.as_view(), name='login'),
    path('logout/', views.LogoutView.as_view(), name='logout'),
    path('profile/', views.ProfileView.as_view(), name='profile'),
    path('change-password/', views.ChangePasswordView.as_view(), name='change_password'),
    path('current-user/', views.current_user, name='current_user'),
    path('teachers/', views.teacher_list, name='teacher_list'),
    path('users/', views.user_list, name='user_list'),
    # 用户注册和审核相关
    path('register/', views.RegisterView.as_view(), name='register'),
    path('registration-status/<str:username>/', views.check_registration_status, name='registration_status'),
    path('pending-users/', views.PendingUserListView.as_view(), name='pending_users'),
    path('pending-users/count/', views.pending_users_count, name='pending_users_count'),
    path('approve-user/<int:pending_user_id>/', views.approve_user, name='approve_user'),
]