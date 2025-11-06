// 日期时间工具函数

/**
 * 格式化日期时间
 * @param {string|Date} dateTime - 日期时间
 * @param {string} format - 格式化模板
 * @returns {string} 格式化后的日期时间字符串
 */
export function formatDateTime(dateTime, format = 'YYYY-MM-DD HH:mm:ss') {
  if (!dateTime) return ''
  
  const date = new Date(dateTime)
  if (isNaN(date.getTime())) return ''
  
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  const hours = String(date.getHours()).padStart(2, '0')
  const minutes = String(date.getMinutes()).padStart(2, '0')
  const seconds = String(date.getSeconds()).padStart(2, '0')
  
  return format
    .replace('YYYY', year)
    .replace('MM', month)
    .replace('DD', day)
    .replace('HH', hours)
    .replace('mm', minutes)
    .replace('ss', seconds)
}

/**
 * 格式化日期
 * @param {string|Date} date - 日期
 * @returns {string} 格式化后的日期字符串
 */
export function formatDate(date) {
  return formatDateTime(date, 'YYYY-MM-DD')
}

/**
 * 格式化时间
 * @param {string|Date} time - 时间
 * @returns {string} 格式化后的时间字符串
 */
export function formatTime(time) {
  return formatDateTime(time, 'HH:mm:ss')
}

/**
 * 获取相对时间描述
 * @param {string|Date} dateTime - 日期时间
 * @returns {string} 相对时间描述
 */
export function getRelativeTime(dateTime) {
  if (!dateTime) return ''
  
  const date = new Date(dateTime)
  const now = new Date()
  const diffMs = now - date
  const diffMinutes = Math.floor(diffMs / (1000 * 60))
  const diffHours = Math.floor(diffMs / (1000 * 60 * 60))
  const diffDays = Math.floor(diffMs / (1000 * 60 * 60 * 24))
  
  if (diffMinutes < 1) {
    return '刚刚'
  } else if (diffMinutes < 60) {
    return `${diffMinutes}分钟前`
  } else if (diffHours < 24) {
    return `${diffHours}小时前`
  } else if (diffDays < 7) {
    return `${diffDays}天前`
  } else {
    return formatDate(date)
  }
}

/**
 * 检查日期是否为今天
 * @param {string|Date} date - 日期
 * @returns {boolean} 是否为今天
 */
export function isToday(date) {
  if (!date) return false
  
  const targetDate = new Date(date)
  const today = new Date()
  
  return targetDate.getFullYear() === today.getFullYear() &&
         targetDate.getMonth() === today.getMonth() &&
         targetDate.getDate() === today.getDate()
}

/**
 * 检查日期是否为本周
 * @param {string|Date} date - 日期
 * @returns {boolean} 是否为本周
 */
export function isThisWeek(date) {
  if (!date) return false
  
  const targetDate = new Date(date)
  const today = new Date()
  
  // 获取本周的开始日期（周一）
  const startOfWeek = new Date(today)
  const dayOfWeek = today.getDay() || 7 // 将周日从0改为7
  startOfWeek.setDate(today.getDate() - dayOfWeek + 1)
  startOfWeek.setHours(0, 0, 0, 0)
  
  // 获取本周的结束日期（周日）
  const endOfWeek = new Date(startOfWeek)
  endOfWeek.setDate(startOfWeek.getDate() + 6)
  endOfWeek.setHours(23, 59, 59, 999)
  
  return targetDate >= startOfWeek && targetDate <= endOfWeek
}

/**
 * 获取日期范围描述
 * @param {string|Date} startDate - 开始日期
 * @param {string|Date} endDate - 结束日期
 * @returns {string} 日期范围描述
 */
export function getDateRangeText(startDate, endDate) {
  if (!startDate || !endDate) return ''
  
  const start = formatDate(startDate)
  const end = formatDate(endDate)
  
  if (start === end) {
    return start
  } else {
    return `${start} 至 ${end}`
  }
}

/**
 * 计算两个日期之间的天数差
 * @param {string|Date} startDate - 开始日期
 * @param {string|Date} endDate - 结束日期
 * @returns {number} 天数差
 */
export function getDaysDiff(startDate, endDate) {
  if (!startDate || !endDate) return 0
  
  const start = new Date(startDate)
  const end = new Date(endDate)
  const diffMs = end - start
  
  return Math.ceil(diffMs / (1000 * 60 * 60 * 24))
}

/**
 * 获取指定日期的开始时间（00:00:00）
 * @param {string|Date} date - 日期
 * @returns {Date} 开始时间
 */
export function getStartOfDay(date) {
  const result = new Date(date)
  result.setHours(0, 0, 0, 0)
  return result
}

/**
 * 获取指定日期的结束时间（23:59:59）
 * @param {string|Date} date - 日期
 * @returns {Date} 结束时间
 */
export function getEndOfDay(date) {
  const result = new Date(date)
  result.setHours(23, 59, 59, 999)
  return result
}

/**
 * 检查时间是否在指定范围内
 * @param {string|Date} time - 要检查的时间
 * @param {string|Date} startTime - 开始时间
 * @param {string|Date} endTime - 结束时间
 * @returns {boolean} 是否在范围内
 */
export function isTimeInRange(time, startTime, endTime) {
  if (!time || !startTime || !endTime) return false
  
  const target = new Date(time)
  const start = new Date(startTime)
  const end = new Date(endTime)
  
  return target >= start && target <= end
}

/**
 * 获取下一个工作日
 * @param {string|Date} date - 基准日期
 * @returns {Date} 下一个工作日
 */
export function getNextWorkday(date = new Date()) {
  const result = new Date(date)
  result.setDate(result.getDate() + 1)
  
  // 如果是周六（6）或周日（0），继续往后找
  while (result.getDay() === 0 || result.getDay() === 6) {
    result.setDate(result.getDate() + 1)
  }
  
  return result
}

/**
 * 生成时间选项列表
 * @param {number} startHour - 开始小时
 * @param {number} endHour - 结束小时
 * @param {number} interval - 间隔分钟数
 * @returns {Array} 时间选项列表
 */
export function generateTimeOptions(startHour = 8, endHour = 22, interval = 30) {
  const options = []
  
  for (let hour = startHour; hour <= endHour; hour++) {
    for (let minute = 0; minute < 60; minute += interval) {
      const timeStr = `${String(hour).padStart(2, '0')}:${String(minute).padStart(2, '0')}`
      options.push({
        value: timeStr,
        label: timeStr
      })
    }
  }
  
  return options
}