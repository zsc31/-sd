# 统计报表应用配置
from django.apps import AppConfig

class StatisticsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.statistics'
    verbose_name = '统计报表'