<template>
  <n-message-provider>
    <div id="app" class="apple-app">
      <el-container class="layout-container">
      <!-- 顶部导航栏 - Apple 风格 -->
      <el-header class="apple-header" v-if="$route.path !== '/login'">
        <div class="header-left">
          <h2 class="system-title">实验室设备管理系统</h2>
        </div>
        <div class="header-right">
          <el-dropdown @command="handleCommand" class="user-dropdown">
            <span class="user-info">
              <div class="user-avatar">
                <el-icon><User /></el-icon>
              </div>
              <span class="user-name">{{ userInfo.name || '用户' }}</span>
              <el-icon class="dropdown-arrow"><arrow-down /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu class="apple-dropdown-menu">
                <el-dropdown-item command="profile" class="apple-dropdown-item">
                  <el-icon><User /></el-icon>
                  <span>个人信息</span>
                </el-dropdown-item>
                <el-dropdown-item command="logout" divided class="apple-dropdown-item logout">
                  <el-icon><SwitchButton /></el-icon>
                  <span>退出登录</span>
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>

      <el-container>
        <!-- 侧边栏 - Apple 风格 -->
        <el-aside width="240px" v-if="$route.path !== '/login' && $route.path !== '/mobile-verify'" class="apple-sidebar">
          <div class="sidebar-content">
            <el-menu
              :default-active="$route.path"
              router
              class="apple-menu"
              :collapse="false"
            >
              <el-menu-item index="/dashboard" class="apple-menu-item">
                <div class="menu-item-content">
                  <el-icon class="menu-icon"><Odometer /></el-icon>
                  <span class="menu-text">我的预约</span>
                </div>
              </el-menu-item>
              <el-menu-item index="/equipment" class="apple-menu-item">
                <div class="menu-item-content">
                  <el-icon class="menu-icon"><Monitor /></el-icon>
                  <span class="menu-text">设备列表</span>
                </div>
              </el-menu-item>
              <el-menu-item index="/laboratory" class="apple-menu-item">
                <div class="menu-item-content">
                  <el-icon class="menu-icon"><OfficeBuilding /></el-icon>
                  <span class="menu-text">实验室预约</span>
                </div>
              </el-menu-item>
              <el-menu-item index="/booking" class="apple-menu-item">
                <div class="menu-item-content">
                  <el-icon class="menu-icon"><Calendar /></el-icon>
                  <span class="menu-text">设备预约</span>
                </div>
              </el-menu-item>
              <el-menu-item index="/laboratory-feedback" class="apple-menu-item">
                <div class="menu-item-content">
                  <el-icon class="menu-icon"><ChatDotRound /></el-icon>
                  <span class="menu-text">实验室反馈</span>
                </div>
              </el-menu-item>
              <el-menu-item index="/approval" v-if="canApprove" class="apple-menu-item">
                <div class="menu-item-content">
                  <el-icon class="menu-icon"><Check /></el-icon>
                  <span class="menu-text">审批管理</span>
                </div>
              </el-menu-item>
              <el-menu-item index="/maintenance" v-if="canMaintain" class="apple-menu-item">
                <div class="menu-item-content">
                  <el-icon class="menu-icon"><Tools /></el-icon>
                  <span class="menu-text">维护报修</span>
                </div>
              </el-menu-item>
              <el-menu-item index="/statistics" v-if="canViewStats" class="apple-menu-item">
                <div class="menu-item-content">
                  <el-icon class="menu-icon"><DataAnalysis /></el-icon>
                  <span class="menu-text">统计报表</span>
                </div>
              </el-menu-item>
              <el-sub-menu index="admin" v-if="isAdmin || canManageRisk" class="apple-submenu">
                <template #title>
                  <div class="menu-item-content">
                    <el-icon class="menu-icon"><Setting /></el-icon>
                    <span class="menu-text">系统管理</span>
                  </div>
                </template>
                <el-menu-item index="/admin" v-if="isAdmin" class="apple-menu-item submenu-item">
                  <span class="menu-text">用户管理</span>
                </el-menu-item>
                <el-menu-item index="/admin/risk-agreement" v-if="canManageRisk" class="apple-menu-item submenu-item">
                  <span class="menu-text">风险同意书管理</span>
                </el-menu-item>
              </el-sub-menu>
            </el-menu>
          </div>
        </el-aside>

        <!-- 主内容区 - Apple 风格 -->
        <el-main class="apple-main-content">
          <div class="content-wrapper">
            <router-view />
          </div>
        </el-main>
      </el-container>
    </el-container>
    </div>
  </n-message-provider>
</template>

<script>
import { mapState, mapGetters } from 'vuex'
import { NMessageProvider } from 'naive-ui'
import {
  User,
  ArrowDown,
  SwitchButton,
  Odometer,
  Monitor,
  OfficeBuilding,
  Calendar,
  ChatDotRound,
  Check,
  Tools,
  DataAnalysis,
  Setting
} from '@element-plus/icons-vue'

export default {
  name: 'App',
  components: {
    NMessageProvider,
    User,
    ArrowDown,
    SwitchButton,
    Odometer,
    Monitor,
    OfficeBuilding,
    Calendar,
    ChatDotRound,
    Check,
    Tools,
    DataAnalysis,
    Setting
  },
  computed: {
    ...mapState('user', ['userInfo']),
    ...mapGetters('user', ['canApprove', 'canMaintain', 'canViewStats', 'isAdmin']),
    canManageRisk() {
      const role = this.userInfo?.role
      return ['SYS_ADMIN', 'LAB_ADMIN'].includes(role)
    }
  },
  methods: {
    async handleCommand(command) {
      if (command === 'logout') {
        await this.$store.dispatch('user/logout')
        this.$router.push('/login')
      } else if (command === 'profile') {
        this.$router.push('/profile')
      }
    }
  },
  created() {
    // 只在需要认证的页面且有token时检查登录状态
    const token = localStorage.getItem('token')
    if (this.$route.path !== '/login' && this.$route.path !== '/register' && this.$route.path !== '/' && token) {
      this.$store.dispatch('user/checkAuth').catch(() => {
        // 认证失败时清除状态但不重定向，让路由守卫处理
        this.$store.commit('user/CLEAR_AUTH')
      })
    }
  }
}
</script>

<style>
@import './styles/apple-theme.css';

/* Apple App 全局样式 */
.apple-app {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  background: var(--bg-primary);
  min-height: 100vh;
}

.layout-container {
  height: 100vh;
  background: var(--bg-primary);
}

/* Apple 风格顶部导航栏 */
.apple-header {
  background: var(--bg-glass);
  backdrop-filter: blur(20px) saturate(180%);
  -webkit-backdrop-filter: blur(20px) saturate(180%);
  border-bottom: 1px solid var(--border-light);
  box-shadow: var(--shadow-xs);
  color: var(--text-primary);
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 var(--spacing-lg);
  height: 64px;
  position: relative;
  z-index: 1000;
}

.system-title {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
  letter-spacing: -0.5px;
}

.header-right {
  display: flex;
  align-items: center;
}

.user-dropdown {
  cursor: pointer;
}

.user-info {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  padding: var(--spacing-sm) var(--spacing-md);
  border-radius: var(--radius-lg);
  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
  color: var(--text-primary);
}

.user-info:hover {
  background: rgba(0, 0, 0, 0.05);
}

.user-avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: var(--apple-blue);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 16px;
}

.user-name {
  font-weight: 500;
  font-size: 14px;
}

.dropdown-arrow {
  font-size: 12px;
  color: var(--text-secondary);
  transition: transform 0.2s ease;
}

/* Apple 风格下拉菜单 */
.apple-dropdown-menu {
  background: var(--bg-glass);
  backdrop-filter: blur(20px) saturate(180%);
  -webkit-backdrop-filter: blur(20px) saturate(180%);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-lg);
  padding: var(--spacing-xs);
  min-width: 160px;
}

.apple-dropdown-item {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  padding: var(--spacing-sm) var(--spacing-md);
  border-radius: var(--radius-sm);
  font-size: 14px;
  color: var(--text-primary);
  transition: all 0.2s ease;
}

.apple-dropdown-item:hover {
  background: rgba(0, 122, 255, 0.1);
  color: var(--apple-blue);
}

.apple-dropdown-item.logout:hover {
  background: rgba(255, 59, 48, 0.1);
  color: #FF3B30;
}

/* Apple 风格侧边栏 */
.apple-sidebar {
  background: var(--bg-glass);
  backdrop-filter: blur(20px) saturate(180%);
  -webkit-backdrop-filter: blur(20px) saturate(180%);
  border-right: 1px solid var(--border-light);
  box-shadow: var(--shadow-sm);
  width: 240px !important;
}

.sidebar-content {
  height: 100%;
  padding: var(--spacing-md);
}

/* Apple 风格菜单 */
.apple-menu {
  background: transparent;
  border: none;
  width: 100%;
}

.apple-menu-item {
  margin-bottom: var(--spacing-xs);
  border-radius: var(--radius-md);
  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
  border: none;
  background: transparent;
  color: var(--text-primary);
  font-weight: 500;
  padding: 0;
  height: 44px;
}

.apple-menu-item:hover {
  background: rgba(0, 0, 0, 0.05);
  transform: translateX(2px);
}

.apple-menu-item.is-active {
  background: var(--apple-blue);
  color: white;
  box-shadow: var(--shadow-sm);
}

.apple-menu-item.is-active:hover {
  background: var(--apple-blue-hover);
  transform: translateX(0);
}

.menu-item-content {
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
  padding: 0 var(--spacing-md);
  width: 100%;
  height: 100%;
}

.menu-icon {
  font-size: 18px;
  width: 18px;
  height: 18px;
  flex-shrink: 0;
}

.menu-text {
  font-size: 14px;
  font-weight: 500;
  flex: 1;
}

/* Apple 风格子菜单 */
.apple-submenu {
  margin-bottom: var(--spacing-xs);
}

.apple-submenu .el-sub-menu__title {
  background: transparent;
  border-radius: var(--radius-md);
  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
  color: var(--text-primary);
  font-weight: 500;
  height: 44px;
  padding: 0;
}

.apple-submenu .el-sub-menu__title:hover {
  background: rgba(0, 0, 0, 0.05);
}

.apple-submenu .el-menu {
  background: transparent;
  padding-left: var(--spacing-lg);
}

.submenu-item {
  height: 36px;
  font-size: 13px;
}

.submenu-item .menu-text {
  font-size: 13px;
  font-weight: 400;
}

/* Apple 风格主内容区 */
.apple-main-content {
  background: var(--bg-primary);
  padding: 0;
  overflow: hidden;
}

.content-wrapper {
  height: 100%;
  padding: var(--spacing-lg);
  overflow-y: auto;
  overflow-x: hidden;
}

/* 滚动条样式 */
.content-wrapper::-webkit-scrollbar {
  width: 8px;
}

.content-wrapper::-webkit-scrollbar-track {
  background: transparent;
}

.content-wrapper::-webkit-scrollbar-thumb {
  background: var(--border-medium);
  border-radius: 4px;
}

.content-wrapper::-webkit-scrollbar-thumb:hover {
  background: var(--border-heavy);
}

/* 响应式设计 */
@media (max-width: 768px) {
  .apple-sidebar {
    width: 200px !important;
  }
  
  .sidebar-content {
    padding: var(--spacing-sm);
  }
  
  .system-title {
    font-size: 18px;
  }
  
  .content-wrapper {
    padding: var(--spacing-md);
  }
}

@media (max-width: 480px) {
  .apple-header {
    padding: 0 var(--spacing-md);
  }
  
  .system-title {
    font-size: 16px;
  }
  
  .user-name {
    display: none;
  }
}

/* 动画效果 */
.apple-menu-item,
.apple-submenu .el-sub-menu__title {
  position: relative;
  overflow: hidden;
}

.apple-menu-item::before,
.apple-submenu .el-sub-menu__title::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
  transition: left 0.5s;
}

.apple-menu-item:hover::before,
.apple-submenu .el-sub-menu__title:hover::before {
  left: 100%;
}
</style>