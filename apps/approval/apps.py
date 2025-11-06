# 审批管理应用配置
from django.apps import AppConfig

class ApprovalConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.approval'
    verbose_name = '审批管理'