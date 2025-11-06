// 设备管理状态模块
import api from '@/utils/api'

const state = {
  equipmentList: [],
  categories: [],
  laboratories: [],
  currentEquipment: null,
  loading: false,
  pagination: {
    current: 1,
    pageSize: 10,
    total: 0
  }
}

const mutations = {
  SET_EQUIPMENT_LIST(state, data) {
    state.equipmentList = data.results || data
    if (data.count !== undefined) {
      state.pagination.total = data.count
    }
  },
  SET_CATEGORIES(state, data) {
    // 处理分页数据或直接数组数据
    console.log('SET_CATEGORIES mutation 接收到的数据:', data)
    const categories = data.results || data
    console.log('处理后的分类数据:', categories)
    console.log('分类数据是否为数组:', Array.isArray(categories))
    state.categories = categories
    console.log('state.categories 已更新:', state.categories)
  },
  SET_LABORATORIES(state, data) {
    // 处理分页数据或直接数组数据
    state.laboratories = data.results || data
  },
  SET_CURRENT_EQUIPMENT(state, equipment) {
    state.currentEquipment = equipment
  },
  SET_LOADING(state, loading) {
    state.loading = loading
  },
  SET_PAGINATION(state, pagination) {
    state.pagination = { ...state.pagination, ...pagination }
  },
  ADD_EQUIPMENT(state, equipment) {
    state.equipmentList.unshift(equipment)
  },
  UPDATE_EQUIPMENT(state, equipment) {
    const index = state.equipmentList.findIndex(item => item.id === equipment.id)
    if (index !== -1) {
      state.equipmentList.splice(index, 1, equipment)
    }
  },
  DELETE_EQUIPMENT(state, equipmentId) {
    state.equipmentList = state.equipmentList.filter(item => item.id !== equipmentId)
  }
}

const actions = {
  // 获取设备列表
  async fetchEquipmentList({ commit }, params = {}) {
    commit('SET_LOADING', true)
    try {
      const response = await api.get('/equipment/', { params })
      const data = response.data
      // 处理分页数据
      if (data.results) {
        commit('SET_EQUIPMENT_LIST', data.results)
        commit('SET_PAGINATION', {
          count: data.count,
          next: data.next,
          previous: data.previous
        })
        return data.results
      } else {
        // 如果不是分页数据，直接返回
        commit('SET_EQUIPMENT_LIST', data)
        return data
      }
    } catch (error) {
      throw error
    } finally {
      commit('SET_LOADING', false)
    }
  },

  // 获取设备详情
  async fetchEquipmentDetail({ commit }, id) {
    try {
      const response = await api.get(`/equipment/${id}/detail/`)
      commit('SET_CURRENT_EQUIPMENT', response.data)
      return response.data
    } catch (error) {
      throw error
    }
  },

  // 创建设备
  async createEquipment({ commit }, equipmentData) {
    try {
      const response = await api.post('/equipment/', equipmentData)
      commit('ADD_EQUIPMENT', response.data)
      return response.data
    } catch (error) {
      throw error
    }
  },

  // 更新设备
  async updateEquipment({ commit }, { id, data }) {
    try {
      const response = await api.put(`/equipment/${id}/`, data)
      commit('UPDATE_EQUIPMENT', response.data)
      return response.data
    } catch (error) {
      throw error
    }
  },

  // 删除设备
  async deleteEquipment({ commit }, id) {
    try {
      await api.delete(`/equipment/${id}/`)
      commit('DELETE_EQUIPMENT', id)
    } catch (error) {
      throw error
    }
  },

  // 快速修改设备状态
  async updateEquipmentStatus({ commit, state }, { id, status }) {
    try {
      const response = await api.patch(`/equipment/${id}/status/`, { status })
      // 找到原设备信息并更新状态，保持其他信息不变
      const originalEquipment = state.equipmentList.find(item => item.id === id)
      if (originalEquipment) {
        const updatedEquipment = { ...originalEquipment, status }
        commit('UPDATE_EQUIPMENT', updatedEquipment)
      }
      return response.data
    } catch (error) {
      throw error
    }
  },

  // 获取设备分类
  async fetchCategories({ commit }) {
    try {
      console.log('开始获取设备分类...')
      const response = await api.get('/equipment/categories/')
      console.log('分类API响应:', response)
      const data = response.data
      console.log('分类数据:', data)
      console.log('分类数据类型:', typeof data)
      console.log('是否有results字段:', 'results' in data)
      
      commit('SET_CATEGORIES', data)
      
      // 返回处理后的数组数据
      const result = data.results || data
      console.log('最终分类数据:', result)
      console.log('分类数量:', result.length)
      return result
    } catch (error) {
      console.error('获取设备分类失败:', error)
      console.error('错误详情:', error.response)
      throw error
    }
  },

  // 获取实验室列表
  async fetchLaboratories({ commit }) {
    try {
      const response = await api.get('/equipment/laboratories/')
      const data = response.data
      commit('SET_LABORATORIES', data)
      // 返回处理后的数组数据
      return data.results || data
    } catch (error) {
      console.error('获取实验室列表失败:', error)
      throw error
    }
  }
}

const getters = {
  equipmentList: state => state.equipmentList,
  categories: state => state.categories,
  laboratories: state => state.laboratories,
  currentEquipment: state => state.currentEquipment,
  loading: state => state.loading,
  pagination: state => state.pagination
}

export default {
  namespaced: true,
  state,
  mutations,
  actions,
  getters
}