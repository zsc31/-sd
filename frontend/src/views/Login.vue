<template>
  <div class="apple-login-container">
    <!-- 背景装饰 -->
    <div class="background-decoration">
      <div class="decoration-circle circle-1"></div>
      <div class="decoration-circle circle-2"></div>
      <div class="decoration-circle circle-3"></div>
    </div>
    
    <div class="apple-login-box">
      <!-- 系统Logo和标题 -->
      <div class="apple-login-header">
        <div class="system-logo">
          <div class="logo-icon">
            <el-icon><Monitor /></el-icon>
          </div>
        </div>
        <h1 class="system-title">实验室设备管理系统</h1>
        <p class="system-subtitle">Laboratory Equipment Management System</p>
      </div>
      
      <!-- 登录表单 -->
      <el-form
        ref="loginForm"
        :model="loginForm"
        :rules="loginRules"
        class="apple-login-form"
        @keyup.enter="handleLogin"
      >
        <el-form-item prop="username" class="apple-form-item">
          <div class="input-wrapper">
            <el-icon class="input-icon"><User /></el-icon>
            <el-input
              v-model="loginForm.username"
              placeholder="用户名"
              size="large"
              class="apple-input"
            />
          </div>
        </el-form-item>
        
        <el-form-item prop="password" class="apple-form-item">
          <div class="input-wrapper">
            <el-icon class="input-icon"><Lock /></el-icon>
            <el-input
              v-model="loginForm.password"
              type="password"
              placeholder="密码"
              size="large"
              class="apple-input"
              show-password
            />
          </div>
        </el-form-item>
        
        <el-form-item class="apple-form-item remember-item">
          <el-checkbox v-model="loginForm.remember" class="apple-checkbox">
            记住我
          </el-checkbox>
        </el-form-item>
        
        <el-form-item class="apple-form-item">
          <button
            type="button"
            :disabled="loading"
            @click="handleLogin"
            class="apple-login-button"
          >
            <span v-if="loading" class="loading-spinner"></span>
            <span>{{ loading ? '登录中...' : '登录' }}</span>
          </button>
        </el-form-item>
        
        <el-form-item class="apple-form-item">
          <div class="apple-register-links">
            <span class="link-text">还没有账户？</span>
            <button type="button" class="apple-link" @click="$router.push('/register')">
              立即注册
            </button>
            <span class="link-divider">|</span>
            <button type="button" class="apple-link secondary" @click="showStatusDialog = true">
              查询注册状态
            </button>
          </div>
        </el-form-item>
      </el-form>
      

    </div>
    
    <!-- Apple 风格状态查询对话框 -->
    <el-dialog 
      v-model="showStatusDialog" 
      title="查询注册状态" 
      width="420px"
      class="apple-dialog"
      :show-close="false"
    >
      <template #header>
        <div class="apple-dialog-header">
          <h3>查询注册状态</h3>
          <button class="apple-close-btn" @click="showStatusDialog = false">
            <el-icon><Close /></el-icon>
          </button>
        </div>
      </template>
      
      <el-form @submit.prevent="checkRegistrationStatus" class="apple-status-form">
        <el-form-item label="用户名" class="apple-form-item">
          <div class="input-wrapper">
            <el-icon class="input-icon"><User /></el-icon>
            <el-input 
              v-model="statusUsername" 
              placeholder="请输入用户名" 
              class="apple-input"
            />
          </div>
        </el-form-item>
        <el-form-item class="apple-form-item">
          <button 
            type="button" 
            @click="checkRegistrationStatus" 
            :disabled="statusLoading"
            class="apple-query-button"
          >
            <span v-if="statusLoading" class="loading-spinner"></span>
            <span>{{ statusLoading ? '查询中...' : '查询状态' }}</span>
          </button>
        </el-form-item>
      </el-form>
      
      <div v-if="statusResult" class="apple-status-result">
        <div class="status-card" :class="getStatusClass(statusResult.status)">
          <div class="status-icon">
            <el-icon v-if="statusResult.status === 'APPROVED'"><SuccessFilled /></el-icon>
            <el-icon v-else-if="statusResult.status === 'REJECTED'"><CircleCloseFilled /></el-icon>
            <el-icon v-else><Clock /></el-icon>
          </div>
          <div class="status-content">
            <h4 class="status-title">{{ statusResult.status_display }}</h4>
            <div class="status-details">
              <p><strong>申请时间：</strong>{{ formatDate(statusResult.created_at) }}</p>
              <p v-if="statusResult.processed_at">
                <strong>处理时间：</strong>{{ formatDate(statusResult.processed_at) }}
              </p>
              <p v-if="statusResult.rejection_reason" class="rejection-reason">
                <strong>拒绝原因：</strong>{{ statusResult.rejection_reason }}
              </p>
            </div>
          </div>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script>
import api from '@/utils/api'

export default {
  name: 'Login',
  data() {
    return {
      loginForm: {
        username: '',
        password: '',
        remember: false
      },
      loginRules: {
        username: [
          { required: true, message: '请输入用户名', trigger: 'blur' }
        ],
        password: [
          { required: true, message: '请输入密码', trigger: 'blur' },
          { min: 6, message: '密码长度不能少于6位', trigger: 'blur' }
        ]
      },
      loading: false,
      showStatusDialog: false,
      statusUsername: '',
      statusLoading: false,
      statusResult: null
    }
  },
  methods: {
    async initAuth() {
      // 检查是否已有token
      const token = this.$store.getters['user/token']
      if (!token) return

      try {
        // 验证token并获取用户信息
        await this.$store.dispatch('user/checkAuth')
        // 如果验证成功，跳转到仪表盘
        const redirect = this.$route.query.redirect || '/dashboard'
        this.$router.push(redirect)
      } catch (error) {
        // token无效，清除认证状态
        console.log('Token验证失败，需要重新登录')
      }
    },

    handleLogin() {
      this.$refs.loginForm.validate(async (valid) => {
        if (!valid) return

        this.loading = true
        try {
          await this.$store.dispatch('user/login', this.loginForm)
          this.$message.success('登录成功')

          // 如果勾选了"记住我"，保存用户名到localStorage
          if (this.loginForm.remember) {
            localStorage.setItem('rememberedUsername', this.loginForm.username)
          } else {
            localStorage.removeItem('rememberedUsername')
          }

          // 跳转到仪表盘
          const redirect = this.$route.query.redirect || '/dashboard'
          this.$router.push(redirect)
        } catch (error) {
          console.error('登录失败:', error)
          this.$message.error(error.message || '登录失败，请检查用户名和密码')
        } finally {
          this.loading = false
        }
      })
    },
    
    async checkRegistrationStatus() {
      if (!this.statusUsername) {
        this.$message.warning('请输入用户名')
        return
      }
      
      try {
        this.statusLoading = true
        const response = await api.get(`/auth/registration-status/${this.statusUsername}/`)
        this.statusResult = response.data
      } catch (error) {
        this.$message.error(error.response?.data?.error || '查询失败')
        this.statusResult = null
      } finally {
        this.statusLoading = false
      }
    },
    
    getStatusType(status) {
      switch (status) {
        case 'PENDING': return 'warning'
        case 'APPROVED': return 'success'
        case 'REJECTED': return 'error'
        default: return 'info'
      }
    },
    
    getStatusClass(status) {
      switch (status) {
        case 'PENDING': return 'status-pending'
        case 'APPROVED': return 'status-approved'
        case 'REJECTED': return 'status-rejected'
        default: return 'status-default'
      }
    },
    
    formatDate(dateString) {
      return new Date(dateString).toLocaleString('zh-CN')
    }
  },
  created() {
    this.initAuth()
  },
  mounted() {
    // 从localStorage恢复用户名（如果有的话）
    const savedUsername = localStorage.getItem('rememberedUsername')
    if (savedUsername) {
      this.loginForm.username = savedUsername
    }
  },
}
</script>

<style scoped>
@import '../styles/apple-theme.css';

/* Apple 登录页面容器 */
.apple-login-container {
  min-height: 100vh;
  background: var(--bg-primary);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: var(--spacing-lg);
  position: relative;
  overflow: hidden;
}

/* 背景装饰 */
.background-decoration {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  pointer-events: none;
  z-index: 0;
}

.decoration-circle {
  position: absolute;
  border-radius: 50%;
  background: linear-gradient(135deg, rgba(0, 122, 255, 0.1), rgba(0, 122, 255, 0.05));
  animation: float 6s ease-in-out infinite;
}

.circle-1 {
  width: 300px;
  height: 300px;
  top: -150px;
  right: -150px;
  animation-delay: 0s;
}

.circle-2 {
  width: 200px;
  height: 200px;
  bottom: -100px;
  left: -100px;
  animation-delay: 2s;
}

.circle-3 {
  width: 150px;
  height: 150px;
  top: 50%;
  left: -75px;
  animation-delay: 4s;
}

@keyframes float {
  0%, 100% { transform: translateY(0px) rotate(0deg); }
  50% { transform: translateY(-20px) rotate(180deg); }
}

/* Apple 登录盒子 */
.apple-login-box {
  background: var(--bg-glass);
  backdrop-filter: blur(20px) saturate(180%);
  -webkit-backdrop-filter: blur(20px) saturate(180%);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-xl);
  padding: var(--spacing-2xl);
  width: 100%;
  max-width: 420px;
  position: relative;
  z-index: 1;
  animation: slideUp 0.6s cubic-bezier(0.4, 0, 0.2, 1);
}

@keyframes slideUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* 登录头部 */
.apple-login-header {
  text-align: center;
  margin-bottom: var(--spacing-xl);
}

.system-logo {
  margin-bottom: var(--spacing-lg);
}

.logo-icon {
  width: 80px;
  height: 80px;
  border-radius: var(--radius-xl);
  background: linear-gradient(135deg, var(--apple-blue), var(--apple-blue-hover));
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto;
  box-shadow: var(--shadow-lg);
  color: white;
  font-size: 36px;
  animation: pulse 2s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.05); }
}

.system-title {
  color: var(--text-primary);
  margin: 0 0 var(--spacing-sm) 0;
  font-size: 28px;
  font-weight: 700;
  letter-spacing: -0.5px;
  line-height: 1.2;
}

.system-subtitle {
  color: var(--text-secondary);
  margin: 0;
  font-size: 14px;
  font-weight: 400;
  letter-spacing: 0.5px;
  text-transform: uppercase;
}

/* Apple 登录表单 */
.apple-login-form {
  margin-bottom: var(--spacing-lg);
}

.apple-form-item {
  margin-bottom: var(--spacing-lg);
  width: 100%;
}

.apple-form-item:last-child {
  margin-bottom: 0;
}

.apple-form-item .el-form-item__content {
  width: 100%;
  margin-left: 0 !important;
}

/* 重置Element Plus默认样式 */
.apple-login-form .el-form-item {
  margin-bottom: var(--spacing-lg);
}

.apple-login-form .el-form-item__content {
  line-height: normal;
}

/* 输入框包装器 */
.input-wrapper {
  position: relative;
  display: flex;
  align-items: center;
  width: 100%;
}

.input-icon {
  position: absolute;
  left: var(--spacing-md);
  color: var(--text-secondary);
  font-size: 18px;
  z-index: 2;
}

.apple-input {
  width: 100%;
  flex: 1;
}

.apple-input .el-input__wrapper {
  background: var(--bg-secondary);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-xs);
  padding: 0 48px 0 48px;
  height: 52px;
  min-height: 52px;
  max-height: 52px;
  width: 100%;
  box-sizing: border-box;
  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
  display: flex;
  align-items: center;
}

.apple-input .el-input__wrapper:hover {
  border-color: var(--border-medium);
  box-shadow: var(--shadow-sm);
}

.apple-input .el-input__wrapper.is-focus {
  border-color: var(--apple-blue);
  box-shadow: 0 0 0 3px rgba(0, 122, 255, 0.1);
}

.apple-input .el-input__inner {
  color: var(--text-primary);
  font-size: 16px;
  font-weight: 400;
  height: 100%;
}

.apple-input .el-input__inner::placeholder {
  color: var(--text-tertiary);
  font-weight: 400;
}

/* 确保所有输入框内容区域一致 */
.apple-input .el-input__inner {
  padding: 0 !important;
}

/* 密码显示/隐藏按钮样式 */
.apple-input .el-input__suffix {
  display: flex;
  align-items: center;
  height: 100%;
  padding-right: var(--spacing-md);
  position: absolute;
  right: 0;
  top: 0;
  bottom: 0;
}

.apple-input .el-input__suffix-inner {
  display: flex;
  align-items: center;
  height: 100%;
}

.apple-input .el-input__password {
  color: var(--text-secondary);
  cursor: pointer;
  transition: color 0.2s ease;
  font-size: 16px;
}

.apple-input .el-input__password:hover {
  color: var(--text-primary);
}

/* 记住我复选框 */
.remember-item {
  margin-bottom: var(--spacing-md);
}

.apple-checkbox {
  color: var(--text-secondary);
  font-size: 14px;
  font-weight: 400;
}

.apple-checkbox .el-checkbox__input.is-checked .el-checkbox__inner {
  background-color: var(--apple-blue);
  border-color: var(--apple-blue);
}

/* Apple 登录按钮 */
.apple-login-button {
  width: 100%;
  height: 52px;
  min-height: 52px;
  max-height: 52px;
  background: var(--apple-blue);
  color: white;
  border: none;
  border-radius: var(--radius-md);
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  box-sizing: border-box;
  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
  box-shadow: var(--shadow-sm);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--spacing-sm);
  position: relative;
  overflow: hidden;
}

.apple-login-button:hover:not(:disabled) {
  background: var(--apple-blue-hover);
  transform: translateY(-1px);
  box-shadow: var(--shadow-md);
}

.apple-login-button:active:not(:disabled) {
  background: var(--apple-blue-active);
  transform: translateY(0);
  box-shadow: var(--shadow-xs);
}

.apple-login-button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none;
}

.loading-spinner {
  width: 16px;
  height: 16px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-radius: 50%;
  border-top-color: white;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* 注册链接 */
.apple-register-links {
  text-align: center;
  margin-top: var(--spacing-md);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--spacing-sm);
  flex-wrap: wrap;
}

.link-text {
  color: var(--text-secondary);
  font-size: 14px;
}

.apple-link {
  background: none;
  border: none;
  color: var(--apple-blue);
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  text-decoration: none;
  transition: all 0.2s ease;
  padding: 2px 4px;
  border-radius: 4px;
}

.apple-link:hover {
  background: rgba(0, 122, 255, 0.1);
  color: var(--apple-blue-hover);
}

.apple-link.secondary {
  color: var(--text-secondary);
}

.apple-link.secondary:hover {
  background: rgba(0, 0, 0, 0.05);
  color: var(--text-primary);
}

.link-divider {
  color: var(--text-tertiary);
  font-size: 12px;
}



/* Apple 对话框样式 */
.apple-dialog .el-dialog {
  background: var(--bg-glass);
  backdrop-filter: blur(20px) saturate(180%);
  -webkit-backdrop-filter: blur(20px) saturate(180%);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-xl);
}

.apple-dialog-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0;
}

.apple-dialog-header h3 {
  color: var(--text-primary);
  font-size: 18px;
  font-weight: 600;
  margin: 0;
}

.apple-close-btn {
  width: 32px;
  height: 32px;
  border: none;
  background: rgba(0, 0, 0, 0.05);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.2s ease;
  color: var(--text-secondary);
}

.apple-close-btn:hover {
  background: rgba(0, 0, 0, 0.1);
  color: var(--text-primary);
}

/* 状态表单 */
.apple-status-form {
  margin: var(--spacing-lg) 0;
}

.apple-query-button {
  width: 100%;
  height: 44px;
  background: var(--apple-blue);
  color: white;
  border: none;
  border-radius: var(--radius-md);
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--spacing-sm);
}

.apple-query-button:hover:not(:disabled) {
  background: var(--apple-blue-hover);
}

.apple-query-button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* 状态结果 */
.apple-status-result {
  margin-top: var(--spacing-lg);
}

.status-card {
  display: flex;
  align-items: flex-start;
  gap: var(--spacing-md);
  padding: var(--spacing-lg);
  border-radius: var(--radius-md);
  border: 1px solid;
  background: rgba(255, 255, 255, 0.5);
}

.status-card.status-approved {
  border-color: rgba(52, 199, 89, 0.3);
  background: rgba(52, 199, 89, 0.05);
}

.status-card.status-rejected {
  border-color: rgba(255, 59, 48, 0.3);
  background: rgba(255, 59, 48, 0.05);
}

.status-card.status-pending {
  border-color: rgba(255, 149, 0, 0.3);
  background: rgba(255, 149, 0, 0.05);
}

.status-icon {
  font-size: 24px;
  margin-top: 2px;
}

.status-card.status-approved .status-icon {
  color: #34C759;
}

.status-card.status-rejected .status-icon {
  color: #FF3B30;
}

.status-card.status-pending .status-icon {
  color: #FF9500;
}

.status-content {
  flex: 1;
}

.status-title {
  color: var(--text-primary);
  font-size: 16px;
  font-weight: 600;
  margin: 0 0 var(--spacing-sm) 0;
}

.status-details p {
  color: var(--text-secondary);
  font-size: 14px;
  margin: 4px 0;
  line-height: 1.4;
}

.rejection-reason {
  color: #FF3B30 !important;
  font-weight: 500;
}

/* 响应式设计 */
@media (max-width: 480px) {
  .apple-login-container {
    padding: var(--spacing-md);
  }
  
  .apple-login-box {
    padding: var(--spacing-xl);
  }
  
  .system-title {
    font-size: 24px;
  }
  
  .system-subtitle {
    font-size: 12px;
  }
  
  .logo-icon {
    width: 64px;
    height: 64px;
    font-size: 28px;
  }
  
  .apple-register-links {
    flex-direction: column;
    gap: var(--spacing-xs);
  }
  
  .link-divider {
    display: none;
  }
}

@media (max-width: 360px) {
  .apple-login-box {
    padding: var(--spacing-lg);
  }
  
  .system-title {
    font-size: 20px;
  }
}
</style>