// 系统常量配置文件 - 统一管理所有常量和配置项

// 用户角色配置
export const USER_ROLES = {
  STUDENT: 'STUDENT',
  TEACHER: 'TEACHER', 
  LAB_ADMIN: 'LAB_ADMIN',
  SYS_ADMIN: 'SYS_ADMIN'
}

export const USER_ROLE_LABELS = {
  [USER_ROLES.STUDENT]: '学生',
  [USER_ROLES.TEACHER]: '教师',
  [USER_ROLES.LAB_ADMIN]: '实验室管理员',
  [USER_ROLES.SYS_ADMIN]: '系统管理员'
}

export const USER_ROLE_TYPES = {
  [USER_ROLES.STUDENT]: '',
  [USER_ROLES.TEACHER]: 'success',
  [USER_ROLES.LAB_ADMIN]: 'warning',
  [USER_ROLES.SYS_ADMIN]: 'danger'
}

// 预约状态配置
export const BOOKING_STATUS = {
  PENDING: 'PENDING',
  APPROVED: 'APPROVED',
  REJECTED: 'REJECTED',
  COMPLETED: 'COMPLETED',
  CANCELLED: 'CANCELLED'
}

export const BOOKING_STATUS_LABELS = {
  [BOOKING_STATUS.PENDING]: '待审批',
  [BOOKING_STATUS.APPROVED]: '已通过',
  [BOOKING_STATUS.REJECTED]: '已拒绝',
  [BOOKING_STATUS.COMPLETED]: '已完成',
  [BOOKING_STATUS.CANCELLED]: '已取消'
}

export const BOOKING_STATUS_TYPES = {
  [BOOKING_STATUS.PENDING]: 'warning',
  [BOOKING_STATUS.APPROVED]: 'success',
  [BOOKING_STATUS.REJECTED]: 'danger',
  [BOOKING_STATUS.COMPLETED]: 'info',
  [BOOKING_STATUS.CANCELLED]: 'info'
}

// 设备状态配置
export const EQUIPMENT_STATUS = {
  AVAILABLE: 'available',
  MAINTENANCE: 'maintenance',
  FAULT: 'fault',
  OFFLINE: 'offline'
}

export const EQUIPMENT_STATUS_LABELS = {
  [EQUIPMENT_STATUS.AVAILABLE]: '可用',
  [EQUIPMENT_STATUS.MAINTENANCE]: '维护中',
  [EQUIPMENT_STATUS.FAULT]: '故障',
  [EQUIPMENT_STATUS.OFFLINE]: '离线'
}

export const EQUIPMENT_STATUS_TYPES = {
  [EQUIPMENT_STATUS.AVAILABLE]: 'success',
  [EQUIPMENT_STATUS.MAINTENANCE]: 'warning',
  [EQUIPMENT_STATUS.FAULT]: 'danger',
  [EQUIPMENT_STATUS.OFFLINE]: 'info'
}

// 设备分类配置
export const EQUIPMENT_CATEGORIES = {
  PROCESSING: 'processing',
  TESTING: 'testing',
  EXPERIMENT: 'experiment'
}

export const EQUIPMENT_CATEGORY_LABELS = {
  [EQUIPMENT_CATEGORIES.PROCESSING]: '加工设备',
  [EQUIPMENT_CATEGORIES.TESTING]: '检测设备',
  [EQUIPMENT_CATEGORIES.EXPERIMENT]: '实验设备'
}

// 维护类型配置
export const MAINTENANCE_TYPES = {
  ROUTINE: 'routine',
  SCHEDULED: 'scheduled',
  REPAIR: 'repair',
  UPGRADE: 'upgrade'
}

export const MAINTENANCE_TYPE_LABELS = {
  [MAINTENANCE_TYPES.ROUTINE]: '日常保养',
  [MAINTENANCE_TYPES.SCHEDULED]: '定期检修',
  [MAINTENANCE_TYPES.REPAIR]: '故障维修',
  [MAINTENANCE_TYPES.UPGRADE]: '升级改造'
}

export const MAINTENANCE_TYPE_COLORS = {
  [MAINTENANCE_TYPES.ROUTINE]: '',
  [MAINTENANCE_TYPES.SCHEDULED]: 'success',
  [MAINTENANCE_TYPES.REPAIR]: 'warning',
  [MAINTENANCE_TYPES.UPGRADE]: 'info'
}

// 维护状态配置
export const MAINTENANCE_STATUS = {
  PENDING: 'pending',
  IN_PROGRESS: 'in_progress',
  COMPLETED: 'completed',
  OVERDUE: 'overdue'
}

export const MAINTENANCE_STATUS_LABELS = {
  [MAINTENANCE_STATUS.PENDING]: '待维护',
  [MAINTENANCE_STATUS.IN_PROGRESS]: '维护中',
  [MAINTENANCE_STATUS.COMPLETED]: '已完成',
  [MAINTENANCE_STATUS.OVERDUE]: '已逾期'
}

export const MAINTENANCE_STATUS_COLORS = {
  [MAINTENANCE_STATUS.PENDING]: 'warning',
  [MAINTENANCE_STATUS.IN_PROGRESS]: 'primary',
  [MAINTENANCE_STATUS.COMPLETED]: 'success',
  [MAINTENANCE_STATUS.OVERDUE]: 'danger'
}

// 优先级配置
export const PRIORITY_LEVELS = {
  LOW: 'LOW',
  MEDIUM: 'MEDIUM',
  HIGH: 'HIGH',
  URGENT: 'URGENT'
}

export const PRIORITY_LABELS = {
  [PRIORITY_LEVELS.LOW]: '低',
  [PRIORITY_LEVELS.MEDIUM]: '中',
  [PRIORITY_LEVELS.HIGH]: '高',
  [PRIORITY_LEVELS.URGENT]: '紧急'
}

export const PRIORITY_COLORS = {
  [PRIORITY_LEVELS.LOW]: 'info',
  [PRIORITY_LEVELS.MEDIUM]: '',
  [PRIORITY_LEVELS.HIGH]: 'warning',
  [PRIORITY_LEVELS.URGENT]: 'danger'
}

// 报修状态配置
export const REPAIR_STATUS = {
  PENDING: 'PENDING',
  IN_PROGRESS: 'IN_PROGRESS',
  COMPLETED: 'COMPLETED',
  CANCELLED: 'CANCELLED'
}

export const REPAIR_STATUS_LABELS = {
  [REPAIR_STATUS.PENDING]: '待处理',
  [REPAIR_STATUS.IN_PROGRESS]: '处理中',
  [REPAIR_STATUS.COMPLETED]: '已完成',
  [REPAIR_STATUS.CANCELLED]: '已取消'
}

export const REPAIR_STATUS_COLORS = {
  [REPAIR_STATUS.PENDING]: 'warning',
  [REPAIR_STATUS.IN_PROGRESS]: 'primary',
  [REPAIR_STATUS.COMPLETED]: 'success',
  [REPAIR_STATUS.CANCELLED]: 'info'
}

// 日志类型配置
export const LOG_TYPES = {
  LOGIN: 'login',
  OPERATION: 'operation',
  SYSTEM: 'system',
  ERROR: 'error'
}

export const LOG_TYPE_LABELS = {
  [LOG_TYPES.LOGIN]: '登录日志',
  [LOG_TYPES.OPERATION]: '操作日志',
  [LOG_TYPES.SYSTEM]: '系统日志',
  [LOG_TYPES.ERROR]: '错误日志'
}

export const LOG_TYPE_COLORS = {
  [LOG_TYPES.LOGIN]: 'success',
  [LOG_TYPES.OPERATION]: 'primary',
  [LOG_TYPES.SYSTEM]: 'info',
  [LOG_TYPES.ERROR]: 'danger'
}

// 用户状态配置
export const USER_STATUS = {
  ACTIVE: 'active',
  DISABLED: 'disabled'
}

export const USER_STATUS_LABELS = {
  [USER_STATUS.ACTIVE]: '正常',
  [USER_STATUS.DISABLED]: '禁用'
}

export const USER_STATUS_TYPES = {
  [USER_STATUS.ACTIVE]: 'success',
  [USER_STATUS.DISABLED]: 'danger'
}

// 拒绝原因配置
export const REJECT_REASONS = {
  MAINTENANCE: 'maintenance',
  CONFLICT: 'conflict',
  QUALIFICATION: 'qualification',
  OTHER: 'other'
}

export const REJECT_REASON_LABELS = {
  [REJECT_REASONS.MAINTENANCE]: '设备维护中',
  [REJECT_REASONS.CONFLICT]: '时间冲突',
  [REJECT_REASONS.QUALIFICATION]: '资质不符',
  [REJECT_REASONS.OTHER]: '其他原因'
}

// 分页配置
export const PAGINATION = {
  DEFAULT_PAGE_SIZE: 10,
  PAGE_SIZES: [10, 20, 50, 100],
  LAYOUT: 'total, sizes, prev, pager, next, jumper'
}

// 时间配置
export const TIME_CONFIG = {
  WORK_START_HOUR: 8,
  WORK_END_HOUR: 22,
  TIME_INTERVAL: 30, // 分钟
  MAX_BOOKING_DAYS: 30,
  MAX_BOOKING_HOURS: 8,
  CANCEL_HOURS_BEFORE: 24,
  REMINDER_HOURS_BEFORE: 2
}

// 日期格式配置
export const DATE_FORMATS = {
  DATETIME: 'YYYY-MM-DD HH:mm:ss',
  DATE: 'YYYY-MM-DD',
  TIME: 'HH:mm:ss',
  MONTH: 'YYYY-MM',
  YEAR: 'YYYY'
}

// 统计周期配置
export const STAT_PERIODS = {
  WEEK: 'week',
  MONTH: 'month',
  QUARTER: 'quarter',
  YEAR: 'year',
  CUSTOM: 'custom'
}

export const STAT_PERIOD_LABELS = {
  [STAT_PERIODS.WEEK]: '本周',
  [STAT_PERIODS.MONTH]: '本月',
  [STAT_PERIODS.QUARTER]: '本季度',
  [STAT_PERIODS.YEAR]: '本年',
  [STAT_PERIODS.CUSTOM]: '自定义'
}

// 图表类型配置
export const CHART_TYPES = {
  DAILY: 'daily',
  WEEKLY: 'weekly',
  MONTHLY: 'monthly'
}

export const CHART_TYPE_LABELS = {
  [CHART_TYPES.DAILY]: '按日统计',
  [CHART_TYPES.WEEKLY]: '按周统计',
  [CHART_TYPES.MONTHLY]: '按月统计'
}

// 系统配置
export const SYSTEM_CONFIG = {
  NAME: '设备预约管理系统',
  VERSION: '1.0.0',
  DESCRIPTION: '实验室设备预约管理平台',
  COPYRIGHT: '© 2024 设备预约管理系统',
  CONTACT_EMAIL: 'admin@example.com',
  CONTACT_PHONE: '400-123-4567'
}

// API配置
export const API_CONFIG = {
  BASE_URL: process.env.VUE_APP_API_BASE_URL || '/api',
  TIMEOUT: 10000,
  RETRY_TIMES: 3
}

// 文件上传配置
export const UPLOAD_CONFIG = {
  MAX_SIZE: 10 * 1024 * 1024, // 10MB
  ALLOWED_TYPES: ['image/jpeg', 'image/png', 'image/gif', 'application/pdf', 'application/vnd.ms-excel'],
  ALLOWED_EXTENSIONS: ['.jpg', '.jpeg', '.png', '.gif', '.pdf', '.xls', '.xlsx']
}

// 表单验证规则
export const VALIDATION_RULES = {
  REQUIRED: { required: true, message: '此项为必填项', trigger: 'blur' },
  EMAIL: { type: 'email', message: '请输入正确的邮箱地址', trigger: 'blur' },
  PHONE: { pattern: /^1[3-9]\d{9}$/, message: '请输入正确的手机号码', trigger: 'blur' },
  PASSWORD: { min: 6, message: '密码长度至少6位', trigger: 'blur' },
  USERNAME: { pattern: /^[a-zA-Z0-9_]{3,20}$/, message: '用户名只能包含字母、数字、下划线，长度3-20位', trigger: 'blur' }
}

// 消息提示配置
export const MESSAGE_CONFIG = {
  DURATION: 3000,
  SHOW_CLOSE: true,
  CENTER: false
}

// 主题配置
export const THEME_CONFIG = {
  PRIMARY_COLOR: '#409eff',
  SUCCESS_COLOR: '#67c23a',
  WARNING_COLOR: '#e6a23c',
  DANGER_COLOR: '#f56c6c',
  INFO_COLOR: '#909399'
}

// 导出所有配置的默认对象
export default {
  USER_ROLES,
  USER_ROLE_LABELS,
  USER_ROLE_TYPES,
  BOOKING_STATUS,
  BOOKING_STATUS_LABELS,
  BOOKING_STATUS_TYPES,
  EQUIPMENT_STATUS,
  EQUIPMENT_STATUS_LABELS,
  EQUIPMENT_STATUS_TYPES,
  EQUIPMENT_CATEGORIES,
  EQUIPMENT_CATEGORY_LABELS,
  MAINTENANCE_TYPES,
  MAINTENANCE_TYPE_LABELS,
  MAINTENANCE_TYPE_COLORS,
  MAINTENANCE_STATUS,
  MAINTENANCE_STATUS_LABELS,
  MAINTENANCE_STATUS_COLORS,
  PRIORITY_LEVELS,
  PRIORITY_LABELS,
  PRIORITY_COLORS,
  REPAIR_STATUS,
  REPAIR_STATUS_LABELS,
  REPAIR_STATUS_COLORS,
  LOG_TYPES,
  LOG_TYPE_LABELS,
  LOG_TYPE_COLORS,
  USER_STATUS,
  USER_STATUS_LABELS,
  USER_STATUS_TYPES,
  REJECT_REASONS,
  REJECT_REASON_LABELS,
  PAGINATION,
  TIME_CONFIG,
  DATE_FORMATS,
  STAT_PERIODS,
  STAT_PERIOD_LABELS,
  CHART_TYPES,
  CHART_TYPE_LABELS,
  SYSTEM_CONFIG,
  API_CONFIG,
  UPLOAD_CONFIG,
  VALIDATION_RULES,
  MESSAGE_CONFIG,
  THEME_CONFIG
}