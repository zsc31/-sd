# 主URL配置
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.views.generic import TemplateView
from django.conf.urls.static import static
from django.http import JsonResponse, HttpResponse
from django.middleware.csrf import get_token
from django.views.decorators.csrf import ensure_csrf_cookie
from apps.booking import views as booking_views
from apps.equipment.views import LaboratoryListView

def api_root(request):
    """API根视图"""
    return JsonResponse({
        'message': '实验室设备管理系统API',
        'version': '1.0',
        'endpoints': {
            'auth': '/api/auth/',
            'equipment': '/api/equipment/',
            'booking': '/api/booking/',
            'approval': '/api/approval/',
            'maintenance': '/api/maintenance/',
            'statistics': '/api/statistics/',
            'system': '/api/system/',
            'admin': '/admin/'
        }
    })

@ensure_csrf_cookie
def csrf_token(request):
    """获取CSRF token"""
    return JsonResponse({'csrfToken': get_token(request)})

def vue_app_view(request):
    """Vue前端应用视图 - 处理前端路由"""
    import os
    from pathlib import Path

    # 获取静态文件目录
    dist_dir = Path(settings.BASE_DIR) / 'static' / 'dist'
    index_file = dist_dir / 'index.html'

    if index_file.exists():
        with open(index_file, 'r', encoding='utf-8') as f:
            return HttpResponse(f.read())
    else:
        return HttpResponse('<h1>Vue App Not Built</h1><p>请先构建前端项目</p>')

urlpatterns = [
    # API根路径
    path('api/', api_root, name='api_root'),
    path('api/csrf/', csrf_token, name='csrf_token'),

    # 手机端扫码验证页面（Django模板）
    path('mobile-verify/', TemplateView.as_view(template_name='mobile_verify.html'), name='mobile_verify'),

    # 移动端签名页面
    path('booking/mobile-sign/<str:token>/', booking_views.mobile_signature_page, name='booking_mobile_signature'),

    # 管理后台
    path('admin/', admin.site.urls),
    path('admin/dashboard/', include('apps.system_admin.urls', namespace='admin_dashboard')),

    # API接口
    path('api/auth/', include('apps.authentication.urls')),
    path('api/equipment/', include('apps.equipment.urls')),
    path('api/booking/', include('apps.booking.urls')),
    path('api/approval/', include('apps.approval.urls')),
    path('api/maintenance/', include('apps.maintenance.urls')),
    path('api/statistics/', include('apps.statistics.urls')),
    path('api/system/', include('apps.system_admin.urls', namespace='system_admin')),

    # labs路由（ laboratories 的别名）
    path('api/labs/', LaboratoryListView.as_view(), name='labs_list'),

    # Vue前端应用路由 - 必须放在API路由之后
    path('', vue_app_view, name='vue_app'),
]

# 提供媒体文件服务 - 必须在所有路由之后
# 注意：生产环境应使用Nginx等Web服务器提供静态文件服务
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)