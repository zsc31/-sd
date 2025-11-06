# 权限中间件
from django.http import JsonResponse
from django.utils.deprecation import MiddlewareMixin
from apps.system_admin.utils import log_user_action

class RolePermissionMiddleware(MiddlewareMixin):
    """角色权限中间件"""
    
    def process_request(self, request):
        # 记录用户访问日志
        if request.user.is_authenticated:
            log_user_action(request.user, 'ACCESS', f'访问 {request.path}', request)
        return None

class UserScoreMiddleware(MiddlewareMixin):
    """用户评分中间件 - 检查用户信用评分"""
    
    def process_request(self, request):
        if request.user.is_authenticated and hasattr(request.user, 'profile'):
            # 如果用户评分过低，限制某些操作
            if request.user.profile.score < 60 and request.path.startswith('/api/booking/'):
                if request.method == 'POST':
                    return JsonResponse({'error': '信用评分过低，无法预约设备'}, status=403)
        return None