// Vuex状态管理
import { createStore } from 'vuex'
import user from './modules/user'
import equipment from './modules/equipment'
import booking from './modules/booking'

export default createStore({
  modules: {
    user,
    equipment,
    booking
  }
})