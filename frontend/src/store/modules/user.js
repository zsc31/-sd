// 用户状态管理
import api from '@/utils/api'

const state = {
  userInfo: JSON.parse(localStorage.getItem('userInfo') || '{}'),
  isAuthenticated: localStorage.getItem('token') ? true : false,
  teacherList: [],
  token: localStorage.getItem('token') || null
}

const mutations = {
  SET_USER_INFO(state, userInfo) {
    state.userInfo = userInfo
    state.isAuthenticated = true
    // 同时持久化userInfo到localStorage
    localStorage.setItem('userInfo', JSON.stringify(userInfo))
  },
  SET_TOKEN(state, token) {
    state.token = token
    if (token) {
      localStorage.setItem('token', token)
    } else {
      localStorage.removeItem('token')
    }
  },
  CLEAR_AUTH(state) {
    state.userInfo = {}
    state.isAuthenticated = false
    state.token = null
    localStorage.removeItem('token')
    localStorage.removeItem('userInfo')
  },
  SET_TEACHER_LIST(state, teachers) {
    state.teacherList = teachers
  }
}

const actions = {
  async login({ commit }, credentials) {
    try {
      const response = await api.post('/auth/login/', credentials)
      const { user, token } = response.data
      // Save both user info and token
      commit('SET_USER_INFO', user)
      commit('SET_TOKEN', token)
      return { success: true }
    } catch (error) {
      throw new Error(error.response?.data?.message || '登录失败')
    }
  },
  
  async checkAuth({ commit, state }) {
    // 如果没有token，直接清除认证状态
    if (!state.token) {
      commit('CLEAR_AUTH')
      throw new Error('No token')
    }

    // 如果已经有userInfo，先尝试使用它（快速验证）
    if (state.userInfo && state.userInfo.id) {
      try {
        // 验证token是否仍然有效
        const response = await api.get('/auth/current-user/')
        // 更新用户信息（确保数据最新）
        commit('SET_USER_INFO', response.data)
        return response.data
      } catch (error) {
        // Token无效，清除认证状态
        commit('CLEAR_AUTH')
        throw error
      }
    }

    // 没有userInfo，需要获取
    try {
      const response = await api.get('/auth/current-user/')
      commit('SET_USER_INFO', response.data)
      return response.data
    } catch (error) {
      commit('CLEAR_AUTH')
      throw error
    }
  },
  
  async logout({ commit, state }) {
    // 如果已经没有认证状态，直接返回
    if (!state.isAuthenticated && !state.token) {
      return
    }

    try {
      // 只有在有token时才发送登出请求
      if (state.token) {
        await api.post('/auth/logout/')
      }
    } catch (error) {
      // 登出请求失败不影响本地状态清除
      console.warn('登出请求失败，但继续清除本地状态:', error.message)
    } finally {
      commit('CLEAR_AUTH')
      // 清除记住的用户名
      localStorage.removeItem('rememberedUsername')
    }
  },
  
  async fetchTeacherList({ commit }) {
    try {
      const response = await api.get('/auth/teachers/')
      commit('SET_TEACHER_LIST', response.data.results || response.data)
      return response.data.results || response.data
    } catch (error) {
      throw error
    }
  }
}

const getters = {
  isAuthenticated: state => state.isAuthenticated,
  userInfo: state => state.userInfo,
  teacherList: state => state.teacherList,
  token: state => state.token,
  canApprove: state => ['TEACHER', 'LAB_ADMIN'].includes(state.userInfo.role),
  canMaintain: state => state.userInfo.role === 'LAB_ADMIN',
  canViewStats: state => ['LAB_ADMIN', 'SYS_ADMIN'].includes(state.userInfo.role),
  isAdmin: state => state.userInfo.role === 'SYS_ADMIN'
}

export default {
  namespaced: true,
  state,
  mutations,
  actions,
  getters
}