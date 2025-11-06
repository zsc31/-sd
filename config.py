# 统一配置文件 - 所有变量统一管理
import os
from decouple import config

# 基础配置
DEBUG = config('DEBUG', default=True, cast=bool)
SECRET_KEY = config('SECRET_KEY', default='lab-equipment-management-system-2024')
ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='localhost,127.0.0.1,testserver,172.16.112.138,1116zzfn62934.vicp.fun', cast=lambda v: [s.strip() for s in v.split(',')])

# 数据库配置
DATABASE_NAME = config('DATABASE_NAME', default='lab_equipment.db')
DATABASE_PATH = os.path.join(os.path.dirname(__file__), DATABASE_NAME)

# 系统配置
SYSTEM_NAME = '实验室设备管理系统'
SYSTEM_VERSION = '1.0.0'
DEFAULT_TIMEZONE = 'Asia/Shanghai'

# 预约配置
BOOKING_ADVANCE_HOURS = config('BOOKING_ADVANCE_HOURS', default=0, cast=int)  # 提前预约时间（0表示可即时预约）
BOOKING_CANCEL_HOURS = config('BOOKING_CANCEL_HOURS', default=2, cast=int)    # 取消预约时间限制
MAX_BOOKING_DURATION = config('MAX_BOOKING_DURATION', default=8, cast=int)    # 最大预约时长(小时)

# 设备配置
QR_CODE_SIZE = config('QR_CODE_SIZE', default=200, cast=int)
EQUIPMENT_TIMEOUT_MINUTES = config('EQUIPMENT_TIMEOUT_MINUTES', default=30, cast=int)

# 文件上传配置
MEDIA_ROOT = os.path.join(os.path.dirname(__file__), 'media')
MEDIA_URL = '/media/'
MAX_UPLOAD_SIZE = config('MAX_UPLOAD_SIZE', default=10485760, cast=int)  # 10MB

# Redis配置(用于Celery)
REDIS_URL = config('REDIS_URL', default='redis://localhost:6379/0')

# 邮件配置
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = config('EMAIL_HOST', default='smtp.university.edu.cn')
EMAIL_PORT = config('EMAIL_PORT', default=587, cast=int)
EMAIL_USE_TLS = config('EMAIL_USE_TLS', default=True, cast=bool)
EMAIL_HOST_USER = config('EMAIL_HOST_USER', default='')
EMAIL_HOST_PASSWORD = config('EMAIL_HOST_PASSWORD', default='')

# 角色权限配置
ROLES = {
    'STUDENT': '学生',
    'TEACHER': '指导教师', 
    'LAB_ADMIN': '实验室管理员',
    'SYS_ADMIN': '系统管理员',
    'ADMIN': '超级管理员'
}

# 设备状态配置
EQUIPMENT_STATUS = {
    'AVAILABLE': '可用',
    'OCCUPIED': '使用中',
    'MAINTENANCE': '维修中',
    'DISABLED': '已禁用'
}

# 预约状态配置
BOOKING_STATUS = {
    'PENDING': '待审批',
    'APPROVED': '已批准',
    'REJECTED': '已拒绝',
    'COMPLETED': '已完成',
    'CANCELLED': '已取消'
}

# 反馈配置
FEEDBACK_CONFIG = {
    'EQUIPMENT_CONDITION': {
        'EXCELLENT': '优秀',
        'GOOD': '良好',
        'FAIR': '一般',
        'POOR': '较差'
    },
    'USAGE_EXPERIENCE': {
        'VERY_SATISFIED': '非常满意',
        'SATISFIED': '满意',
        'NEUTRAL': '一般',
        'DISSATISFIED': '不满意'
    },
    'MAINTENANCE_PRIORITY': {
        'LOW': '低',
        'MEDIUM': '中',
        'HIGH': '高',
        'URGENT': '紧急'
    }
}

# 维修状态配置
REPAIR_STATUS = {
    'PENDING': '待处理',
    'IN_PROGRESS': '处理中',
    'COMPLETED': '已完成',
    'CANCELLED': '已取消'
}

# 通知配置
NOTIFICATION_TYPES = {
    'NEW_REPAIR': '新维修请求',
    'REPAIR_ASSIGNED': '维修已分配',
    'REPAIR_COMPLETED': '维修已完成',
    'REPAIR_CANCELLED': '维修已取消',
    'EARLY_RETURN': '设备提前归还',
    'FEEDBACK_SUBMITTED': '反馈已提交'
}