// 维护报修API服务模块
import api from './api'

// 报修申请相关API
export const repairApi = {
  // 创建报修申请
  create: (data) => api.post('/maintenance/repair/create/', data),
  
  // 获取报修申请列表
  list: (params = {}) => api.get('/maintenance/repair/list/', { params }),
  
  // 获取报修申请详情
  detail: (id) => api.get(`/maintenance/repair/${id}/`),
  
  // 更新报修申请
  update: (id, data) => api.patch(`/maintenance/repair/${id}/`, data),
  
  // 分配维修任务
  assign: (id, data) => api.post(`/maintenance/repair/${id}/assign/`, data),
  
  // 获取报修统计
  statistics: () => api.get('/maintenance/repair/statistics/')
}

// 设备相关API（用于报修时选择设备）
export const equipmentApi = {
  // 获取设备列表
  list: (params = {}) => api.get('/equipment/list/', { params })
}

// 用户相关API（用于分配维修人员）
export const userApi = {
  // 获取用户列表
  list: (params = {}) => api.get('/auth/users/', { params })
}

export default {
  repairApi,
  equipmentApi,
  userApi
}