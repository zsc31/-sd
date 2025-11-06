// 路由配置
import { createRouter, createWebHistory } from 'vue-router'
import store from '@/store'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/Register.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/',
    name: 'Welcome',
    component: () => import('@/views/Welcome.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: () => import('@/views/Dashboard.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/equipment',
    name: 'Equipment',
    component: () => import('@/views/Equipment.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/equipment/:id',
    name: 'EquipmentDetail',
    component: () => import('@/views/EquipmentDetail.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/booking',
    name: 'Booking',
    component: () => import('@/views/Booking.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/qr-scan',
    name: 'QRScan',
    component: () => import('@/views/QRScan.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/booking/create',
    name: 'BookingCreate',
    component: () => import('@/views/BookingCreate.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/profile',
    name: 'Profile',
    component: () => import('@/views/Profile.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/booking/risk-agreement/:id',
    name: 'RiskAgreementSign',
    component: () => import('@/views/RiskAgreementSign.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/laboratory',
    name: 'Laboratory',
    component: () => import('@/views/Laboratory.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/laboratory-feedback',
    name: 'LaboratoryFeedback',
    component: () => import('@/views/LaboratoryFeedback.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/approval',
    name: 'Approval',
    component: () => import('@/views/Approval.vue'),
    meta: { requiresAuth: true, roles: ['TEACHER', 'LAB_ADMIN', 'ADMIN'] }
  },
  {
    path: '/maintenance',
    name: 'Maintenance',
    component: () => import('@/views/Maintenance.vue'),
    meta: { requiresAuth: true, roles: ['LAB_ADMIN', 'ADMIN'] }
  },
  {
    path: '/statistics',
    name: 'Statistics',
    component: () => import('@/views/Statistics.vue'),
    meta: { requiresAuth: true, roles: ['LAB_ADMIN', 'SYS_ADMIN', 'ADMIN'] }
  },
  {
    path: '/admin',
    name: 'Admin',
    component: () => import('@/views/Admin.vue'),
    meta: { requiresAuth: true, roles: ['SYS_ADMIN', 'ADMIN'] }
  },
  {
    path: '/admin/risk-agreement',
    name: 'RiskAgreementManagement',
    component: () => import('@/views/admin/RiskAgreementManagement.vue'),
    meta: { requiresAuth: true, roles: ['SYS_ADMIN', 'LAB_ADMIN'] }
  },
  {
    path: '/admin/qr-generate',
    name: 'QRBatchGenerate',
    component: () => import('@/views/QRBatchGenerate.vue'),
    meta: { requiresAuth: true, roles: ['SYS_ADMIN', 'LAB_ADMIN', 'ADMIN'] }
  },
  {
    path: '/mobile-verify',
    name: 'MobileVerify',
    component: () => import('@/views/MobileVerify.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/test',
    name: 'SystemTest',
    component: () => import('@/views/SystemTest.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/debug/approval',
    name: 'ApprovalDebug',
    component: () => import('@/views/ApprovalDebug.vue'),
    meta: { requiresAuth: false }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫
router.beforeEach((to, from, next) => {
  const isAuthenticated = store.getters['user/isAuthenticated']
  const token = store.getters['user/token']
  const userRole = store.getters['user/userInfo']?.role
  
  // 如果是登录页面，且已经认证，重定向到仪表盘
  if (to.path === '/login' && isAuthenticated && token) {
    next('/dashboard')
    return
  }
  
  // 如果需要认证但没有认证状态
  if (to.meta.requiresAuth) {
    if (!isAuthenticated || !token) {
      // 清除可能存在的无效状态
      if (!token) {
        store.commit('user/CLEAR_AUTH')
      }
      next('/login')
      return
    }
    
    // 检查角色权限
    if (to.meta.roles && userRole && !to.meta.roles.includes(userRole)) {
      next('/dashboard')
      return
    }
  }
  
  next()
})

export default router