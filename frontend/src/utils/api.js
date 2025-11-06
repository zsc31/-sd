// API请求工具
import axios from 'axios'
import { ElMessage } from 'element-plus'
import store from '@/store'
import router from '@/router'

// 动态获取后端API地址
const getApiBaseUrl = () => {
  const hostname = window.location.hostname
  const port = window.location.port

  // 花生壳域名访问 - 使用相对路径通过Vue代理
  if (hostname === '1116zzfn62934.vicp.fun') {
    return '/api'
  }

  // 本机IP访问
  if (hostname === '172.16.112.138') {
    return 'http://172.16.112.138:8000/api'
  }

  // 本地开发环境 - 使用相对路径通过Vue代理
  if (hostname === 'localhost' || hostname === '127.0.0.1') {
    return '/api'
  }

  // 移动端或其他域名 - 使用当前域名和端口构建API地址
  // 检查是否是IP格式的域名
  if (hostname.match(/^\d+\.\d+\.\d+\.\d+$/)) {
    // 如果hostname是IP，端口通常是8000（但也可能是其他端口）
    const protocol = window.location.protocol || 'http:'
    const apiPort = port || '8000'
    return `${protocol}//${hostname}:${apiPort}/api`
  }

  // 其他域名情况 - 使用相对路径，让Nginx反向代理处理
  return '/api'
}

const api = axios.create({
  timeout: 10000,
  withCredentials: true, // 支持Django session认证
  headers: {
    'Content-Type': 'application/json',
  }
})

// 在请求拦截器中动态设置baseURL
api.interceptors.request.use(async config => {
  // 动态设置baseURL
  config.baseURL = getApiBaseUrl()

  // Token认证
  const authToken = store.getters['user/token']
  if (authToken) {
    config.headers['Authorization'] = `Token ${authToken}`
  }

  // Django CSRF保护 (用于session认证的备用)
  const token = await getCsrfToken()
  if (token) {
    config.headers['X-CSRFToken'] = token
  }
  return config
}, error => {
  return Promise.reject(error)
})

// CSRF token管理
let csrfToken = null

// 从cookie中获取CSRF token
const getCsrfTokenFromCookie = () => {
  const name = 'csrftoken'
  let cookieValue = null
  if (document.cookie && document.cookie !== '') {
    const cookies = document.cookie.split(';')
    for (let i = 0; i < cookies.length; i++) {
      const cookie = cookies[i].trim()
      if (cookie.substring(0, name.length + 1) === (name + '=')) {
        cookieValue = decodeURIComponent(cookie.substring(name.length + 1))
        break
      }
    }
  }
  return cookieValue
}

// 获取CSRF token
const getCsrfToken = async () => {
  // 首先尝试从cookie获取
  const cookieToken = getCsrfTokenFromCookie()
  if (cookieToken) {
    csrfToken = cookieToken
    return csrfToken
  }
  
  // 如果cookie中没有，则请求API获取
  if (!csrfToken) {
    try {
      const csrfUrl = `${getApiBaseUrl().replace('/api', '')}/api/csrf/`
      const response = await axios.get(csrfUrl, {
        withCredentials: true
      })
      // 请求后再次尝试从cookie获取
      const newCookieToken = getCsrfTokenFromCookie()
      csrfToken = newCookieToken || response.data.csrfToken
    } catch (error) {
      console.error('获取CSRF token失败:', error)
    }
  }
  return csrfToken
}

// 响应拦截器
api.interceptors.response.use(
  response => {
    return response
  },
  error => {
    if (error.response) {
      const { status, data } = error.response
      
      if (status === 401) {
        store.dispatch('user/logout')
        router.push('/login')
        ElMessage.error('登录已过期，请重新登录')
      } else if (status === 403) {
        ElMessage.error('权限不足')
      } else if (status >= 500) {
        ElMessage.error('服务器错误，请稍后重试')
      }
      // 对于400等客户端错误，不在这里显示消息，让组件处理详细错误
    } else {
      ElMessage.error('网络错误，请检查网络连接')
    }
    
    return Promise.reject(error)
  }
)

// 预约相关API
export const bookingApi = {
  // 获取审批工作流
  getApprovalWorkflow: (bookingId) => api.get(`/booking/bookings/${bookingId}/approval-workflow/`),
  
  // 检查审批权限
  checkApprovalPermissions: (bookingId) => api.get(`/booking/bookings/${bookingId}/approval-permissions/`),
  
  // 审批预约
  approveBooking: (bookingId, data) => api.post(`/booking/bookings/${bookingId}/approve/`, data),
  
  // 拒绝预约
  rejectBooking: (bookingId, data) => api.post(`/booking/bookings/${bookingId}/reject/`, data),
  
  // 获取预约统计
  getBookingStats: (params = {}) => api.get('/booking/stats/', { params }),
  
  // 检查预约冲突
  checkBookingConflict: (data) => api.post('/booking/check-conflict/', data),
  
  // 获取可用时间段
  getAvailableSlots: (params = {}) => api.get('/booking/available-slots/', { params })
}

// 实验室预约相关API
export const laboratoryApi = {
  // 获取实验室列表
  getLaboratories: (params = {}) => api.get('/equipment/laboratories/', { params }),
  
  // 获取实验室详情
  getLaboratoryDetail: (id) => api.get(`/equipment/laboratories/${id}/`),
  
  // 获取实验室可用性
  getLaboratoryAvailability: (id, params = {}) => api.get(`/equipment/laboratories/${id}/availability/`, { params }),
  
  // 获取实验室时间表
  getLaboratorySchedule: (id, params = {}) => api.get(`/booking/laboratory/${id}/schedule/`, { params }),
  
  // 创建实验室预约
  createLaboratoryBooking: (data) => api.post('/booking/create/', data),
  
  // 获取实验室预约列表
  getLaboratoryBookings: (params = {}) => api.get('/booking/laboratory-bookings/', { params }),
  
  // 取消实验室预约
  cancelLaboratoryBooking: (bookingId, data = {}) => api.post(`/booking/laboratory-bookings/${bookingId}/cancel/`, data),
  
  // 实验室反馈相关
  getLaboratoryFeedbacks: (params = {}) => api.get('/booking/laboratory-feedbacks/', { params }),
  createLaboratoryFeedback: (data) => api.post('/booking/laboratory-feedbacks/', data),
  updateLaboratoryFeedback: (id, data) => api.put(`/booking/laboratory-feedbacks/${id}/`, data),
  deleteLaboratoryFeedback: (id) => api.delete(`/booking/laboratory-feedbacks/${id}/`),
  getLaboratoryFeedbackStats: (laboratoryId) => api.get(`/booking/laboratory/${laboratoryId}/feedback-stats/`),
}

export default api