// 通用工具函数库

import { 
  BOOKING_STATUS_LABELS, BOOKING_STATUS_TYPES,
  EQUIPMENT_STATUS_LABELS, EQUIPMENT_STATUS_TYPES,
  USER_ROLE_LABELS, USER_ROLE_TYPES,
  PRIORITY_LABELS, PRIORITY_COLORS,
  MAINTENANCE_TYPE_LABELS, MAINTENANCE_TYPE_COLORS,
  MAINTENANCE_STATUS_LABELS, MAINTENANCE_STATUS_COLORS,
  LOG_TYPE_LABELS, LOG_TYPE_COLORS,
  USER_STATUS_LABELS, USER_STATUS_TYPES,
  EQUIPMENT_CATEGORY_LABELS
} from '@/config/constants'

/**
 * 获取预约状态文本
 * @param {string} status - 状态值
 * @returns {string} 状态文本
 */
export const getBookingStatusText = (status) => BOOKING_STATUS_LABELS[status] || '未知'

/**
 * 获取预约状态类型
 * @param {string} status - 状态值
 * @returns {string} 状态类型
 */
export const getBookingStatusType = (status) => BOOKING_STATUS_TYPES[status] || 'info'

/**
 * 获取设备状态文本
 * @param {string} status - 状态值
 * @returns {string} 状态文本
 */
export const getEquipmentStatusText = (status) => EQUIPMENT_STATUS_LABELS[status] || '未知'

/**
 * 获取设备状态类型
 * @param {string} status - 状态值
 * @returns {string} 状态类型
 */
export const getEquipmentStatusType = (status) => EQUIPMENT_STATUS_TYPES[status] || 'info'

/**
 * 获取用户角色文本
 * @param {string} role - 角色值
 * @returns {string} 角色文本
 */
export const getUserRoleText = (role) => USER_ROLE_LABELS[role] || '未知'

/**
 * 获取用户角色类型
 * @param {string} role - 角色值
 * @returns {string} 角色类型
 */
export const getUserRoleType = (role) => USER_ROLE_TYPES[role] || 'info'

/**
 * 获取优先级文本
 * @param {string} priority - 优先级值
 * @returns {string} 优先级文本
 */
export const getPriorityText = (priority) => PRIORITY_LABELS[priority] || '普通'

/**
 * 获取优先级颜色
 * @param {string} priority - 优先级值
 * @returns {string} 优先级颜色
 */
export const getPriorityColor = (priority) => PRIORITY_COLORS[priority] || ''

/**
 * 获取维护类型文本
 * @param {string} type - 类型值
 * @returns {string} 类型文本
 */
export const getMaintenanceTypeText = (type) => MAINTENANCE_TYPE_LABELS[type] || '未知'

/**
 * 获取维护类型颜色
 * @param {string} type - 类型值
 * @returns {string} 类型颜色
 */
export const getMaintenanceTypeColor = (type) => MAINTENANCE_TYPE_COLORS[type] || ''

/**
 * 获取维护状态文本
 * @param {string} status - 状态值
 * @returns {string} 状态文本
 */
export const getMaintenanceStatusText = (status) => MAINTENANCE_STATUS_LABELS[status] || '未知'

/**
 * 获取维护状态颜色
 * @param {string} status - 状态值
 * @returns {string} 状态颜色
 */
export const getMaintenanceStatusColor = (status) => MAINTENANCE_STATUS_COLORS[status] || ''

/**
 * 获取日志类型文本
 * @param {string} type - 类型值
 * @returns {string} 类型文本
 */
export const getLogTypeText = (type) => LOG_TYPE_LABELS[type] || '未知'

/**
 * 获取日志类型颜色
 * @param {string} type - 类型值
 * @returns {string} 类型颜色
 */
export const getLogTypeColor = (type) => LOG_TYPE_COLORS[type] || ''

/**
 * 获取用户状态文本
 * @param {string} status - 状态值
 * @returns {string} 状态文本
 */
export const getUserStatusText = (status) => USER_STATUS_LABELS[status] || '未知'

/**
 * 获取用户状态类型
 * @param {string} status - 状态值
 * @returns {string} 状态类型
 */
export const getUserStatusType = (status) => USER_STATUS_TYPES[status] || 'info'

/**
 * 获取设备分类文本
 * @param {string} category - 分类值
 * @returns {string} 分类文本
 */
export const getEquipmentCategoryText = (category) => EQUIPMENT_CATEGORY_LABELS[category] || '未知'

/**
 * 计算时长（小时）
 * @param {string|Date} startTime - 开始时间
 * @param {string|Date} endTime - 结束时间
 * @returns {number} 时长（小时）
 */
export const calculateDuration = (startTime, endTime) => {
  if (!startTime || !endTime) return 0
  const start = new Date(startTime)
  const end = new Date(endTime)
  const diffMs = end - start
  return Math.round(diffMs / (1000 * 60 * 60) * 10) / 10
}

/**
 * 获取利用率颜色
 * @param {number} rate - 利用率
 * @returns {string} 颜色值
 */
export const getUtilizationColor = (rate) => {
  if (rate >= 80) return '#67c23a'
  if (rate >= 60) return '#e6a23c'
  return '#f56c6c'
}

/**
 * 防抖函数
 * @param {Function} func - 要防抖的函数
 * @param {number} delay - 延迟时间（毫秒）
 * @returns {Function} 防抖后的函数
 */
export const debounce = (func, delay = 300) => {
  let timeoutId
  return function (...args) {
    clearTimeout(timeoutId)
    timeoutId = setTimeout(() => func.apply(this, args), delay)
  }
}

/**
 * 节流函数
 * @param {Function} func - 要节流的函数
 * @param {number} delay - 延迟时间（毫秒）
 * @returns {Function} 节流后的函数
 */
export const throttle = (func, delay = 300) => {
  let lastTime = 0
  return function (...args) {
    const now = Date.now()
    if (now - lastTime >= delay) {
      lastTime = now
      func.apply(this, args)
    }
  }
}

/**
 * 深拷贝对象
 * @param {any} obj - 要拷贝的对象
 * @returns {any} 拷贝后的对象
 */
export const deepClone = (obj) => {
  if (obj === null || typeof obj !== 'object') return obj
  if (obj instanceof Date) return new Date(obj.getTime())
  if (obj instanceof Array) return obj.map(item => deepClone(item))
  if (typeof obj === 'object') {
    const clonedObj = {}
    for (const key in obj) {
      if (obj.hasOwnProperty(key)) {
        clonedObj[key] = deepClone(obj[key])
      }
    }
    return clonedObj
  }
}

/**
 * 生成唯一ID
 * @param {number} length - ID长度
 * @returns {string} 唯一ID
 */
export const generateId = (length = 8) => {
  const chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'
  let result = ''
  for (let i = 0; i < length; i++) {
    result += chars.charAt(Math.floor(Math.random() * chars.length))
  }
  return result
}

/**
 * 格式化文件大小
 * @param {number} bytes - 字节数
 * @returns {string} 格式化后的文件大小
 */
export const formatFileSize = (bytes) => {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB', 'TB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

/**
 * 验证邮箱格式
 * @param {string} email - 邮箱地址
 * @returns {boolean} 是否有效
 */
export const isValidEmail = (email) => {
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  return emailRegex.test(email)
}

/**
 * 验证手机号格式
 * @param {string} phone - 手机号
 * @returns {boolean} 是否有效
 */
export const isValidPhone = (phone) => {
  const phoneRegex = /^1[3-9]\d{9}$/
  return phoneRegex.test(phone)
}

/**
 * 验证身份证号格式
 * @param {string} idCard - 身份证号
 * @returns {boolean} 是否有效
 */
export const isValidIdCard = (idCard) => {
  const idCardRegex = /(^\d{15}$)|(^\d{18}$)|(^\d{17}(\d|X|x)$)/
  return idCardRegex.test(idCard)
}

/**
 * 获取文件扩展名
 * @param {string} filename - 文件名
 * @returns {string} 扩展名
 */
export const getFileExtension = (filename) => {
  return filename.slice((filename.lastIndexOf('.') - 1 >>> 0) + 2)
}

/**
 * 数组去重
 * @param {Array} arr - 原数组
 * @param {string} key - 去重的键（对象数组时使用）
 * @returns {Array} 去重后的数组
 */
export const uniqueArray = (arr, key) => {
  if (!key) return [...new Set(arr)]
  const seen = new Set()
  return arr.filter(item => {
    const value = item[key]
    if (seen.has(value)) return false
    seen.add(value)
    return true
  })
}

/**
 * 数组分组
 * @param {Array} arr - 原数组
 * @param {string|Function} key - 分组键或分组函数
 * @returns {Object} 分组后的对象
 */
export const groupBy = (arr, key) => {
  return arr.reduce((groups, item) => {
    const group = typeof key === 'function' ? key(item) : item[key]
    groups[group] = groups[group] || []
    groups[group].push(item)
    return groups
  }, {})
}

/**
 * 数字格式化（添加千分位分隔符）
 * @param {number} num - 数字
 * @returns {string} 格式化后的字符串
 */
export const formatNumber = (num) => {
  return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ',')
}

/**
 * 获取随机颜色
 * @returns {string} 十六进制颜色值
 */
export const getRandomColor = () => {
  return '#' + Math.floor(Math.random() * 16777215).toString(16)
}

/**
 * 检查对象是否为空
 * @param {Object} obj - 要检查的对象
 * @returns {boolean} 是否为空
 */
export const isEmpty = (obj) => {
  if (obj == null) return true
  if (Array.isArray(obj) || typeof obj === 'string') return obj.length === 0
  return Object.keys(obj).length === 0
}

/**
 * 获取URL参数
 * @param {string} name - 参数名
 * @returns {string|null} 参数值
 */
export const getUrlParam = (name) => {
  const urlParams = new URLSearchParams(window.location.search)
  return urlParams.get(name)
}

/**
 * 设置URL参数
 * @param {string} name - 参数名
 * @param {string} value - 参数值
 */
export const setUrlParam = (name, value) => {
  const url = new URL(window.location)
  url.searchParams.set(name, value)
  window.history.replaceState({}, '', url)
}

/**
 * 复制文本到剪贴板
 * @param {string} text - 要复制的文本
 * @returns {Promise<boolean>} 是否成功
 */
export const copyToClipboard = async (text) => {
  try {
    await navigator.clipboard.writeText(text)
    return true
  } catch (err) {
    // 降级方案
    const textArea = document.createElement('textarea')
    textArea.value = text
    document.body.appendChild(textArea)
    textArea.select()
    const success = document.execCommand('copy')
    document.body.removeChild(textArea)
    return success
  }
}

/**
 * 下载文件
 * @param {string} url - 文件URL
 * @param {string} filename - 文件名
 */
export const downloadFile = (url, filename) => {
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
}

/**
 * 获取浏览器信息
 * @returns {Object} 浏览器信息
 */
export const getBrowserInfo = () => {
  const ua = navigator.userAgent
  const browser = {
    name: 'Unknown',
    version: 'Unknown'
  }
  
  if (ua.indexOf('Chrome') > -1) {
    browser.name = 'Chrome'
    browser.version = ua.match(/Chrome\/(\d+)/)?.[1] || 'Unknown'
  } else if (ua.indexOf('Firefox') > -1) {
    browser.name = 'Firefox'
    browser.version = ua.match(/Firefox\/(\d+)/)?.[1] || 'Unknown'
  } else if (ua.indexOf('Safari') > -1) {
    browser.name = 'Safari'
    browser.version = ua.match(/Version\/(\d+)/)?.[1] || 'Unknown'
  } else if (ua.indexOf('Edge') > -1) {
    browser.name = 'Edge'
    browser.version = ua.match(/Edge\/(\d+)/)?.[1] || 'Unknown'
  }
  
  return browser
}

/**
 * 滚动到指定元素
 * @param {string|Element} element - 元素选择器或元素对象
 * @param {Object} options - 滚动选项
 */
export const scrollToElement = (element, options = {}) => {
  const target = typeof element === 'string' ? document.querySelector(element) : element
  if (target) {
    target.scrollIntoView({
      behavior: 'smooth',
      block: 'start',
      inline: 'nearest',
      ...options
    })
  }
}

/**
 * 获取元素在页面中的位置
 * @param {Element} element - DOM元素
 * @returns {Object} 位置信息
 */
export const getElementPosition = (element) => {
  const rect = element.getBoundingClientRect()
  return {
    top: rect.top + window.pageYOffset,
    left: rect.left + window.pageXOffset,
    width: rect.width,
    height: rect.height
  }
}

// 导出所有工具函数
export default {
  getBookingStatusText,
  getBookingStatusType,
  getEquipmentStatusText,
  getEquipmentStatusType,
  getUserRoleText,
  getUserRoleType,
  getPriorityText,
  getPriorityColor,
  getMaintenanceTypeText,
  getMaintenanceTypeColor,
  getMaintenanceStatusText,
  getMaintenanceStatusColor,
  getLogTypeText,
  getLogTypeColor,
  getUserStatusText,
  getUserStatusType,
  getEquipmentCategoryText,
  calculateDuration,
  getUtilizationColor,
  debounce,
  throttle,
  deepClone,
  generateId,
  formatFileSize,
  isValidEmail,
  isValidPhone,
  isValidIdCard,
  getFileExtension,
  uniqueArray,
  groupBy,
  formatNumber,
  getRandomColor,
  isEmpty,
  getUrlParam,
  setUrlParam,
  copyToClipboard,
  downloadFile,
  getBrowserInfo,
  scrollToElement,
  getElementPosition
}