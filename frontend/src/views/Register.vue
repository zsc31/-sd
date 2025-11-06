<template>
  <div class="register-wrapper">
    <!-- 背景装饰 -->
    <div class="background-decoration"></div>

    <div class="register-container">
      <n-card class="register-card" :bordered="false" size="large">
        <!-- 头部 -->
        <div class="card-header">
          <div class="header-icon">
            <n-icon size="56" color="rgba(255, 255, 255, 0.95)">
              <PersonAddOutline />
            </n-icon>
          </div>
          <h1 class="title">创建账户</h1>
          <p class="subtitle">填写信息开始使用实验室管理系统</p>
        </div>

        <!-- 注册表单 -->
        <n-form
          ref="registerFormRef"
          :model="formData"
          :rules="rules"
          label-placement="top"
          label-width="auto"
          require-mark-placement="right-hanging"
          @submit.prevent="handleRegister"
        >
          <!-- 基本信息区域 -->
          <div class="form-section">
            <h3 class="section-title">
              <n-icon><PersonOutline /></n-icon>
              基本信息
            </h3>

            <n-form-item path="username" label="用户名">
              <n-input
                v-model:value="formData.username"
                placeholder="请输入用户名"
                :disabled="loading"
                clearable
              >
                <template #prefix>
                  <n-icon><PersonOutline /></n-icon>
                </template>
              </n-input>
            </n-form-item>

            <n-form-item path="real_name" label="真实姓名">
              <n-input
                v-model:value="formData.real_name"
                placeholder="请输入真实姓名"
                :disabled="loading"
                clearable
              >
                <template #prefix>
                  <n-icon><PersonOutline /></n-icon>
                </template>
              </n-input>
            </n-form-item>

            <div class="form-row">
              <n-form-item path="password" label="密码" class="form-col">
                <n-input
                  v-model:value="formData.password"
                  type="password"
                  show-password-on="click"
                  placeholder="至少 8 位密码"
                  :disabled="loading"
                >
                  <template #prefix>
                    <n-icon><LockClosedOutline /></n-icon>
                  </template>
                </n-input>
              </n-form-item>

              <n-form-item path="confirm_password" label="确认密码" class="form-col">
                <n-input
                  v-model:value="formData.confirm_password"
                  type="password"
                  show-password-on="click"
                  placeholder="再次输入密码"
                  :disabled="loading"
                >
                  <template #prefix>
                    <n-icon><LockClosedOutline /></n-icon>
                  </template>
                </n-input>
              </n-form-item>
            </div>
          </div>

          <!-- 联系方式区域 -->
          <div class="form-section">
            <h3 class="section-title">
              <n-icon><CallOutline /></n-icon>
              联系方式
            </h3>

            <n-form-item path="phone" label="联系电话">
              <n-input
                v-model:value="formData.phone"
                placeholder="请输入手机号码"
                :disabled="loading"
                clearable
              >
                <template #prefix>
                  <n-icon><CallOutline /></n-icon>
                </template>
              </n-input>
            </n-form-item>

            <n-form-item path="email" label="邮箱">
              <n-input
                v-model:value="formData.email"
                placeholder="请输入邮箱地址"
                :disabled="loading"
                clearable
              >
                <template #prefix>
                  <n-icon><MailOutline /></n-icon>
                </template>
              </n-input>
            </n-form-item>
          </div>

          <!-- 角色信息区域 -->
          <div class="form-section">
            <h3 class="section-title">
              <n-icon><ShieldCheckmarkOutline /></n-icon>
              角色信息
            </h3>

            <n-form-item path="role" label="申请角色">
              <n-select
                v-model:value="formData.role"
                :options="roleOptions"
                placeholder="请选择申请角色（可多选）"
                multiple
                :disabled="loading"
                clearable
              >
                <template #header>
                  <div style="padding: 8px 12px; color: #909399; font-size: 12px;">
                    默认已选择"学生"角色，您可以选择多个角色
                  </div>
                </template>
              </n-select>
            </n-form-item>

            <!-- 实验室管理员特定选项 -->
            <n-form-item
              v-if="formData.role.includes('LAB_ADMIN')"
              path="managed_labs"
              label="管理实验室"
            >
              <n-select
                v-model:value="formData.managed_labs"
                :options="labOptions"
                placeholder="请选择要管理的实验室"
                multiple
                filterable
                :disabled="loading"
                clearable
              />
            </n-form-item>
          </div>

          <!-- 详细信息区域 -->
          <div class="form-section">
            <h3 class="section-title">
              <n-icon><BusinessOutline /></n-icon>
              详细信息
            </h3>

            <div class="form-row">
              <n-form-item path="student_id" label="学号/工号" class="form-col">
                <n-input
                  v-model:value="formData.student_id"
                  placeholder="请输入学号或工号"
                  :disabled="loading"
                  clearable
                >
                  <template #prefix>
                    <n-icon><IdCardOutline /></n-icon>
                  </template>
                </n-input>
              </n-form-item>

              <n-form-item path="department" label="院系" class="form-col">
                <n-input
                  v-model:value="formData.department"
                  placeholder="请输入所属院系"
                  :disabled="loading"
                  clearable
                >
                  <template #prefix>
                    <n-icon><BusinessOutline /></n-icon>
                  </template>
                </n-input>
              </n-form-item>
            </div>
          </div>

          <!-- 提交按钮 -->
          <n-form-item>
            <n-button
              type="primary"
              size="large"
              :loading="loading"
              block
              @click="handleRegister"
              class="submit-button"
            >
              <template #icon>
                <n-icon><CheckmarkCircleOutline /></n-icon>
              </template>
              提交注册申请
            </n-button>
          </n-form-item>
        </n-form>

        <!-- 底部链接 -->
        <div class="register-footer">
          <n-divider />
          <div class="footer-content">
            <span class="footer-text">已有账户？</span>
            <n-button text type="primary" @click="$router.push('/login')">
              立即登录
            </n-button>
            <n-button text type="info" @click="statusDialogVisible = true">
              查询注册状态
            </n-button>
          </div>
        </div>
      </n-card>
    </div>

    <!-- 注册状态查询对话框 -->
    <n-modal v-model:show="statusDialogVisible" preset="card" title="注册状态查询" style="width: 550px">
      <n-form @submit.prevent="checkStatus">
        <n-form-item label="用户名">
          <n-input
            v-model:value="statusUsername"
            placeholder="请输入用户名"
            clearable
          >
            <template #prefix>
              <n-icon><PersonOutline /></n-icon>
            </template>
          </n-input>
        </n-form-item>
        <div style="text-align: right;">
          <n-button @click="statusDialogVisible = false">取消</n-button>
          <n-button type="primary" :loading="statusLoading" @click="checkStatus" style="margin-left: 8px;">
            查询状态
          </n-button>
        </div>
      </n-form>

      <div v-if="statusResult" class="status-result">
        <n-divider />
        <n-alert
          :type="getStatusType(statusResult.status)"
          :title="statusResult.status_display"
          :bordered="true"
          show-icon
        >
          <template #default>
            <div class="status-details">
              <p><strong>申请时间：</strong>{{ formatDate(statusResult.created_at) }}</p>
              <p v-if="statusResult.processed_at"><strong>处理时间：</strong>{{ formatDate(statusResult.processed_at) }}</p>
              <p v-if="statusResult.rejection_reason" class="rejection-reason">
                <strong>拒绝原因：</strong>{{ statusResult.rejection_reason }}
              </p>
            </div>
          </template>
        </n-alert>
      </div>
    </n-modal>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useMessage } from 'naive-ui'
import {
  PersonOutline,
  LockClosedOutline,
  CallOutline,
  MailOutline,
  ShieldCheckmarkOutline,
  BusinessOutline,
  IdCardOutline,
  CheckmarkCircleOutline,
  PersonAddOutline
} from '@vicons/ionicons5'
import { NIcon } from 'naive-ui'
import api from '@/utils/api'

const router = useRouter()
const message = useMessage()
const registerFormRef = ref(null)
const loading = ref(false)
const statusDialogVisible = ref(false)
const statusLoading = ref(false)
const statusUsername = ref('')
const statusResult = ref(null)
const labList = ref([])

const formData = reactive({
  username: '',
  real_name: '',
  password: '',
  confirm_password: '',
  phone: '',
  role: ['STUDENT'],
  managed_labs: [],
  student_id: '',
  department: '',
  email: ''
})

// 确保role字段在组件加载时不为空
const ensureRoleSelected = () => {
  if (!formData.role || formData.role.length === 0) {
    formData.role = ['STUDENT']
  }
}

const validatePassword = (rule, value, callback) => {
  if (value === '') {
    callback(new Error('请输入密码'))
  } else if (value.length < 8) {
    callback(new Error('密码长度至少 8 位'))
  } else {
    callback()
  }
}

const validateConfirmPassword = (rule, value, callback) => {
  if (value === '') {
    callback(new Error('请再次输入密码'))
  } else if (value !== formData.password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const validateManagedLabs = (rule, value, callback) => {
  if (formData.role.includes('LAB_ADMIN') && (!value || value.length === 0)) {
    callback(new Error('选择实验室管理员角色必须选择管理实验室'))
  } else {
    callback()
  }
}

const rules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '用户名长度在 3 到 20 个字符', trigger: 'blur' }
  ],
  real_name: [
    { required: true, message: '请输入真实姓名', trigger: 'blur' },
    { min: 2, max: 50, message: '真实姓名长度在 2 到 50 个字符', trigger: 'blur' }
  ],
  password: [{ validator: validatePassword, trigger: 'blur' }],
  confirm_password: [{ validator: validateConfirmPassword, trigger: 'blur' }],
  phone: [
    { required: true, message: '请输入联系电话', trigger: 'blur' },
    { pattern: /^1[3-9]\d{9}$/, message: '请输入正确的手机号码', trigger: 'blur' }
  ],
  role: [
    {
      validator: (rule, value) => {
        // 检查是否为有效数组且不为空
        return Array.isArray(value) && value.length > 0
      },
      message: '请选择申请角色',
      trigger: ['change', 'blur']
    }
  ],
  managed_labs: [
    { validator: validateManagedLabs, trigger: 'change' }
  ],
  email: [
    { required: true, message: '请输入邮箱地址', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱地址', trigger: 'blur' }
  ],
  student_id: [
    { required: true, message: '请输入学号或工号', trigger: 'blur' }
  ],
  department: [
    { required: true, message: '请输入所属院系', trigger: 'blur' }
  ]
}

const roleOptions = [
  { label: '学生', value: 'STUDENT' },
  { label: '教师', value: 'TEACHER' },
  { label: '实验室管理员', value: 'LAB_ADMIN' }
]

const labOptions = ref([])

const handleRegister = async () => {
  if (!registerFormRef.value) return

  // 确保role字段有值
  ensureRoleSelected()

  try {
    await registerFormRef.value.validate()
    loading.value = true

    const response = await api.post('/auth/register/', formData)
    message.success(response.data.message)

    // 注册成功，跳转到登录页面
    setTimeout(() => {
      router.push('/login')
    }, 1500)

  } catch (error) {
    console.error('注册错误:', error)
    if (error.response?.data) {
      const errors = error.response.data
      if (typeof errors === 'object') {
        Object.keys(errors).forEach(key => {
          if (Array.isArray(errors[key])) {
            message.error(`${key}: ${errors[key][0]}`)
          }
        })
      } else {
        message.error(errors.message || '注册失败')
      }
    } else {
      message.error('网络错误，请稍后重试')
    }
  } finally {
    loading.value = false
  }
}

const fetchLabs = async () => {
  try {
    const response = await api.get('/labs/')
    labList.value = (response.data.results || []).filter(lab => lab && lab.id && lab.name)
    labOptions.value = labList.value.map(lab => ({
      label: lab.name,
      value: lab.id
    }))
  } catch (error) {
    console.error('获取实验室列表失败:', error)
    labList.value = []
    labOptions.value = []
  }
}

onMounted(() => {
  ensureRoleSelected()  // 确保role有默认值
  fetchLabs()
})

const checkStatus = async () => {
  if (!statusUsername.value) {
    message.warning('请输入用户名')
    return
  }

  try {
    statusLoading.value = true
    const response = await api.get(`/auth/registration-status/${statusUsername.value}/`)
    statusResult.value = response.data
  } catch (error) {
    message.error(error.response?.data?.error || '查询失败')
    statusResult.value = null
  } finally {
    statusLoading.value = false
  }
}

const getStatusType = (status) => {
  switch (status) {
    case 'PENDING': return 'warning'
    case 'APPROVED': return 'success'
    case 'REJECTED': return 'error'
    default: return 'info'
  }
}

const formatDate = (dateString) => {
  return new Date(dateString).toLocaleString('zh-CN')
}
</script>

<style scoped>
.register-wrapper {
  min-height: 100vh;
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  background: linear-gradient(135deg, #1e40af 0%, #3b82f6 50%, #60a5fa 100%);
}

.background-decoration {
  position: absolute;
  width: 100%;
  height: 100%;
  overflow: hidden;
  pointer-events: none;
}

.background-decoration::before,
.background-decoration::after {
  content: '';
  position: absolute;
  width: 400px;
  height: 400px;
  border-radius: 50%;
  filter: blur(80px);
  opacity: 0.5;
  animation: float 20s infinite ease-in-out;
}

.background-decoration::before {
  background: #3b82f6;
  top: -200px;
  left: -200px;
  animation-delay: 0s;
}

.background-decoration::after {
  background: #60a5fa;
  bottom: -200px;
  right: -200px;
  animation-delay: -10s;
}

@keyframes float {
  0%, 100% {
    transform: translateY(0) translateX(0);
  }
  25% {
    transform: translateY(-30px) translateX(30px);
  }
  50% {
    transform: translateY(0) translateX(0);
  }
  75% {
    transform: translateY(30px) translateX(-30px);
  }
}

.register-container {
  width: 100%;
  max-width: 700px;
  position: relative;
  z-index: 1;
}

.register-card {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px) saturate(180%);
  border-radius: 20px;
  box-shadow: 0 24px 80px rgba(30, 64, 175, 0.25), 0 8px 32px rgba(59, 130, 246, 0.15);
  overflow: hidden;
  animation: slideUp 0.5s ease-out;
  border: 1px solid rgba(255, 255, 255, 0.3);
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

.card-header {
  text-align: center;
  padding: 40px 32px 32px;
  background: linear-gradient(135deg, #1e40af 0%, #3b82f6 50%, #60a5fa 100%);
  color: white;
  margin: -24px -24px 40px -24px;
  position: relative;
  overflow: hidden;
}

.card-header::before {
  content: '';
  position: absolute;
  top: -50%;
  left: -50%;
  width: 200%;
  height: 200%;
  background: radial-gradient(circle, rgba(255, 255, 255, 0.1) 0%, transparent 70%);
  animation: shimmer 3s infinite linear;
  pointer-events: none;
}

@keyframes shimmer {
  0% {
    transform: rotate(0deg);
  }
  100% {
    transform: rotate(360deg);
  }
}

.header-icon {
  margin-bottom: 20px;
  display: flex;
  justify-content: center;
  position: relative;
  z-index: 1;
}

.header-icon .n-icon {
  filter: drop-shadow(0 4px 12px rgba(255, 255, 255, 0.3));
}

.title {
  font-size: 32px;
  font-weight: 800;
  margin: 0 0 12px 0;
  letter-spacing: -1px;
  text-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
  position: relative;
  z-index: 1;
}

.subtitle {
  font-size: 15px;
  opacity: 0.95;
  margin: 0;
  font-weight: 500;
  letter-spacing: 0.3px;
  position: relative;
  z-index: 1;
}

.form-section {
  margin-bottom: 36px;
  padding: 28px;
  background: linear-gradient(180deg, rgba(59, 130, 246, 0.03) 0%, rgba(96, 165, 250, 0.02) 100%);
  border-radius: 16px;
  transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
  border: 1px solid rgba(59, 130, 246, 0.08);
  position: relative;
  overflow: hidden;
}

.form-section::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(59, 130, 246, 0.04), transparent);
  transition: left 0.5s ease;
}

.form-section:hover {
  background: linear-gradient(180deg, rgba(59, 130, 246, 0.05) 0%, rgba(96, 165, 250, 0.03) 100%);
  border-color: rgba(59, 130, 246, 0.15);
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(59, 130, 246, 0.12);
}

.form-section:hover::before {
  left: 100%;
}

.section-title {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 17px;
  font-weight: 700;
  color: #1e40af;
  margin: 0 0 24px 0;
  padding-bottom: 16px;
  border-bottom: 2px solid rgba(59, 130, 246, 0.15);
  position: relative;
  z-index: 1;
}

.section-title .n-icon {
  color: #3b82f6;
  filter: drop-shadow(0 2px 4px rgba(59, 130, 246, 0.2));
}

.form-row {
  display: flex;
  gap: 16px;
}

.form-col {
  flex: 1;
}

:deep(.n-form-item) {
  margin-bottom: 20px;
}

:deep(.n-form-item-label) {
  font-weight: 500;
  color: #303133;
}

:deep(.n-input), :deep(.n-select) {
  border-radius: 8px;
}

:deep(.n-input:hover), :deep(.n-select:hover) {
  border-color: #3b82f6;
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.15);
}

:deep(.n-input--focus), :deep(.n-select:focus) {
  border-color: #3b82f6;
  box-shadow: 0 0 0 4px rgba(59, 130, 246, 0.15), 0 4px 12px rgba(59, 130, 246, 0.2);
}

.submit-button {
  height: 52px;
  font-size: 17px;
  font-weight: 700;
  border-radius: 12px;
  background: linear-gradient(135deg, #1e40af 0%, #3b82f6 50%, #60a5fa 100%);
  border: none;
  transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
  letter-spacing: 0.5px;
  text-transform: uppercase;
  box-shadow: 0 8px 24px rgba(30, 64, 175, 0.3), 0 4px 12px rgba(59, 130, 246, 0.2);
  position: relative;
  overflow: hidden;
}

.submit-button::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.3), transparent);
  transition: left 0.5s ease;
}

.submit-button:hover {
  transform: translateY(-3px);
  box-shadow: 0 12px 32px rgba(30, 64, 175, 0.4), 0 8px 20px rgba(59, 130, 246, 0.3);
}

.submit-button:hover::before {
  left: 100%;
}

.submit-button:active {
  transform: translateY(-1px);
}

:deep(.n-divider) {
  margin: 32px 0 16px 0;
}

.register-footer {
  padding: 0 24px 8px;
}

.footer-content {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 16px;
}

.footer-text {
  color: #909399;
  font-size: 14px;
}

.status-result {
  padding-top: 24px;
}

.status-details {
  margin-top: 12px;
}

.status-details p {
  margin: 8px 0;
  color: #606266;
  line-height: 1.6;
}

.status-details strong {
  color: #303133;
}

.rejection-reason {
  color: #f56c6c;
}

@media (max-width: 768px) {
  .register-wrapper {
    padding: 12px;
  }

  .card-header {
    padding: 24px 16px 16px;
    margin: -16px -16px 24px -16px;
  }

  .title {
    font-size: 24px;
  }

  .form-section {
    padding: 16px;
  }

  .form-row {
    flex-direction: column;
    gap: 0;
  }

  .footer-content {
    flex-direction: column;
    gap: 8px;
  }
}
</style>
