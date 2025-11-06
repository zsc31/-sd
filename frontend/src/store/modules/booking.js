// 预约管理状态模块
import api, { bookingApi } from '@/utils/api'

const state = {
  bookingList: [],
  myBookings: [],
  currentBooking: null,
  loading: false,
  pagination: {
    current: 1,
    pageSize: 10,
    total: 0
  }
}

const mutations = {
  SET_BOOKING_LIST(state, data) {
    state.bookingList = data.results || data
    if (data.count !== undefined) {
      state.pagination.total = data.count
    }
  },
  SET_MY_BOOKINGS(state, bookings) {
    state.myBookings = bookings
  },
  SET_CURRENT_BOOKING(state, booking) {
    state.currentBooking = booking
  },
  SET_LOADING(state, loading) {
    state.loading = loading
  },
  SET_PAGINATION(state, pagination) {
    state.pagination = { ...state.pagination, ...pagination }
  },
  ADD_BOOKING(state, booking) {
    state.bookingList.unshift(booking)
    state.myBookings.unshift(booking)
  },
  UPDATE_BOOKING(state, booking) {
    // 更新预约列表
    const index = state.bookingList.findIndex(item => item.id === booking.id)
    if (index !== -1) {
      state.bookingList.splice(index, 1, booking)
    }
    // 更新我的预约
    const myIndex = state.myBookings.findIndex(item => item.id === booking.id)
    if (myIndex !== -1) {
      state.myBookings.splice(myIndex, 1, booking)
    }
  },
  DELETE_BOOKING(state, bookingId) {
    state.bookingList = state.bookingList.filter(item => item.id !== bookingId)
    state.myBookings = state.myBookings.filter(item => item.id !== bookingId)
  }
}

const actions = {
  // 获取预约列表
  async fetchBookingList({ commit }, params = {}) {
    commit('SET_LOADING', true)
    try {
      const response = await api.get('/booking/list/', { params })
      commit('SET_BOOKING_LIST', response.data)
      return response.data
    } catch (error) {
      throw error
    } finally {
      commit('SET_LOADING', false)
    }
  },

  // 获取我的预约
  async fetchMyBookings({ commit }, params = {}) {
    try {
      const response = await api.get('/booking/my/', { params })
      commit('SET_MY_BOOKINGS', response.data.results || response.data)
      return response.data
    } catch (error) {
      throw error
    }
  },

  // 获取预约详情
  async fetchBookingDetail({ commit }, id) {
    try {
      const response = await api.get(`/booking/${id}/`)
      commit('SET_CURRENT_BOOKING', response.data)
      return response.data
    } catch (error) {
      throw error
    }
  },

  // 创建预约
  async createBooking({ commit }, bookingData) {
    try {
      console.log('=== Store createBooking 调试信息 ===')
      console.log('发送到后端的数据:', bookingData)
      console.log('请求URL: /booking/create/')
      
      const response = await api.post('/booking/create/', bookingData)
      
      console.log('后端响应:', response.data)
      commit('ADD_BOOKING', response.data)
      return response.data
    } catch (error) {
      console.error('=== Store createBooking 错误信息 ===')
      console.error('错误对象:', error)
      console.error('错误响应:', error.response)
      console.error('错误数据:', error.response?.data)
      throw error
    }
  },

  // 更新预约
  async updateBooking({ commit }, { id, data }) {
    try {
      const response = await api.put(`/booking/${id}/`, data)
      commit('UPDATE_BOOKING', response.data)
      return response.data
    } catch (error) {
      throw error
    }
  },

  // 取消预约 - 支持向后兼容：既可以传递ID，也可以传递{id, cancelReason}对象
  async cancelBooking({ commit }, data) {
    try {
      let id, cancelReason = ''
      if (typeof data === 'object' && data !== null) {
        // 新的调用方式：传递对象 { id, cancelReason }
        id = data.id
        cancelReason = data.cancelReason || ''
      } else {
        // 旧的调用方式：只传递ID（向后兼容）
        id = data
      }
      const response = await api.post(`/booking/${id}/cancel/`, {
        cancel_reason: cancelReason
      })
      commit('UPDATE_BOOKING', response.data)
      return response.data
    } catch (error) {
      throw error
    }
  },

  // 删除预约
  async deleteBooking({ commit }, id) {
    try {
      await api.delete(`/booking/${id}/`)
      commit('DELETE_BOOKING', id)
    } catch (error) {
      throw error
    }
  },

  // 审批预约
  async approveBooking({ commit }, { id, data }) {
    try {
      const response = await bookingApi.approveBooking(id, data)
      commit('UPDATE_BOOKING', response.data)
      return response.data
    } catch (error) {
      throw error
    }
  },

  // 拒绝预约
  async rejectBooking({ commit }, { id, data }) {
    try {
      const response = await bookingApi.rejectBooking(id, data)
      commit('UPDATE_BOOKING', response.data)
      return response.data
    } catch (error) {
      throw error
    }
  },

  // 开始使用设备
  async startUsage({ commit }, bookingId) {
    try {
      const response = await api.post(`/booking/${bookingId}/start/`)
      commit('UPDATE_BOOKING', response.data)
      return response.data
    } catch (error) {
      throw error
    }
  },

  // 提前归还设备
  async earlyReturnEquipment({ commit }, feedbackData) {
    try {
      const { booking_id, ...data } = feedbackData
      const response = await api.post(`/booking/${booking_id}/early-return/`, data)
      commit('UPDATE_BOOKING', response.data)
      return response.data
    } catch (error) {
      throw error
    }
  },

  // 检查设备可用性
  async checkAvailability(_, params) {
    try {
      const response = await api.get('/booking/check-availability/', { params })
      return response.data
    } catch (error) {
      throw error
    }
  },

  // 获取风险同意书
  async fetchRiskAgreement() {
    try {
      const response = await api.get('/booking/risk-agreements/active/')
      return response.data
    } catch (error) {
      throw error
    }
  },

  // 上传签名
  async uploadSignature(_, { bookingId, agreementId, signatureFile }) {
    try {
      const formData = new FormData()
      formData.append('booking', bookingId)
      formData.append('agreement', agreementId)
      formData.append('signature_image', signatureFile)
      
      const response = await api.post('/booking/risk-agreement-signatures/', formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      })
      return response.data
    } catch (error) {
      throw error
    }
  },

  // 确认风险同意书签署
  async confirmRiskAgreement({ commit }, bookingId) {
    try {
      const response = await api.post(`/booking/${bookingId}/sign-risk/`)
      commit('UPDATE_BOOKING', response.data)
      return response.data
    } catch (error) {
      throw error
    }
  },

  // 获取签名记录
  async fetchSignatureRecords(_, params = {}) {
    try {
      const response = await api.get('/booking/risk-agreement-signatures/', { params })
      return response.data
    } catch (error) {
      throw error
    }
  },

  // 删除签名记录
  async deleteSignatureRecord(_, signatureId) {
    try {
      await api.delete(`/booking/risk-agreement-signatures/${signatureId}/`)
    } catch (error) {
      throw error
    }
  },

  // 获取审批工作流
  async getApprovalWorkflow(_, bookingId) {
    try {
      const response = await bookingApi.getApprovalWorkflow(bookingId)
      return response.data
    } catch (error) {
      throw error
    }
  },

  // 检查审批权限
  async checkApprovalPermissions(_, bookingId) {
    try {
      const response = await bookingApi.checkApprovalPermissions(bookingId)
      return response.data
    } catch (error) {
      throw error
    }
  },

  // 获取预约统计
  async getBookingStats(_, params = {}) {
    try {
      const response = await bookingApi.getBookingStats(params)
      return response.data
    } catch (error) {
      throw error
    }
  },

  // 检查预约冲突
  async checkBookingConflict(_, data) {
    try {
      const response = await bookingApi.checkBookingConflict(data)
      return response.data
    } catch (error) {
      throw error
    }
  },

  // 获取可用时间段
  async getAvailableSlots(_, params = {}) {
    try {
      const response = await bookingApi.getAvailableSlots(params)
      return response.data
    } catch (error) {
      throw error
    }
  }
}

const getters = {
  bookingList: state => state.bookingList,
  myBookings: state => state.myBookings,
  currentBooking: state => state.currentBooking,
  loading: state => state.loading,
  pagination: state => state.pagination,
  
  // 按状态分组的预约
  pendingBookings: state => state.myBookings.filter(booking => booking.status === 'PENDING'),
  approvedBookings: state => state.myBookings.filter(booking => booking.status === 'APPROVED'),
  rejectedBookings: state => state.myBookings.filter(booking => booking.status === 'REJECTED'),
  completedBookings: state => state.myBookings.filter(booking => booking.status === 'COMPLETED')
}

export default {
  namespaced: true,
  state,
  mutations,
  actions,
  getters
}