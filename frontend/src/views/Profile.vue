<template>
  <div class="apple-profile">
    <!-- 页面标题 -->
    <div class="profile-header">
      <div class="header-content">
        <h1 class="text-display-small">个人信息</h1>
        <p class="text-body-large text-secondary">管理您的个人资料和账户设置</p>
      </div>
      <div class="header-actions">
        <button
          v-if="!isEditing"
          class="apple-button-primary"
          @click="startEdit"
        >
          <el-icon><Edit /></el-icon>
          编辑资料
        </button>
        <template v-else>
          <button
            class="apple-button-secondary"
            @click="cancelEdit"
          >
            <el-icon><Close /></el-icon>
            取消
          </button>
          <button
            class="apple-button-primary"
            :loading="saving"
            @click="saveProfile"
          >
            <el-icon><Check /></el-icon>
            保存更改
          </button>
        </template>
      </div>
    </div>

    <!-- 个人信息卡片 -->
    <div class="profile-content">
      <!-- 基本信息卡片 -->
      <div class="apple-content-card profile-card">
        <div class="card-header">
          <div class="header-content">
            <h3 class="card-title">基本信息</h3>
            <p class="card-subtitle">您的个人身份信息</p>
          </div>
        </div>
        <div class="card-content">
          <div class="profile-avatar-section">
            <div class="avatar-wrapper">
              <el-avatar
                :size="120"
                :src="getAvatarUrl(formData && formData.avatar)"
                :alt="(formData && formData.user && formData.user.real_name) || '用户头像'"
              />
              <div v-if="isEditing" class="avatar-upload-overlay">
                <el-button
                  circle
                  type="primary"
                  size="large"
                  @click="triggerUpload"
                >
                  <el-icon><Camera /></el-icon>
                </el-button>
                <input
                  ref="fileInput"
                  type="file"
                  accept="image/*"
                  style="display: none"
                  @change="handleAvatarChange"
                />
              </div>
            </div>
            <div v-if="formData && formData.score !== undefined" class="profile-score">
              <div class="score-label">信用评分</div>
              <div class="score-value">{{ formData.score }}</div>
            </div>
          </div>

          <el-form
            ref="formRef"
            :model="formData"
            :rules="rules"
            label-width="120px"
            class="profile-form"
          >
            <template v-if="formData.user">
              <el-row :gutter="20">
                <el-col :span="12">
                  <el-form-item label="真实姓名" prop="user.real_name">
                    <el-input
                      v-model="formData.user.real_name"
                      :disabled="!isEditing"
                      placeholder="请输入真实姓名"
                    />
                  </el-form-item>
                </el-col>
                <el-col :span="12">
                  <el-form-item label="用户名" prop="user.username">
                    <el-input
                      v-model="formData.user.username"
                      disabled
                      placeholder="用户名不可修改"
                    />
                  </el-form-item>
                </el-col>
              </el-row>

              <el-row :gutter="20">
                <el-col :span="12">
                  <el-form-item label="学号/工号" prop="user.student_id">
                    <el-input
                      v-model="formData.user.student_id"
                      :disabled="!isEditing"
                      placeholder="请输入学号或工号"
                    />
                  </el-form-item>
                </el-col>
                <el-col :span="12">
                  <el-form-item label="邮箱" prop="user.email">
                    <el-input
                      v-model="formData.user.email"
                      :disabled="!isEditing"
                      type="email"
                      placeholder="请输入邮箱地址"
                    />
                  </el-form-item>
                </el-col>
              </el-row>

              <el-row :gutter="20">
                <el-col :span="12">
                  <el-form-item label="手机号" prop="user.phone">
                    <el-input
                      v-model="formData.user.phone"
                      :disabled="!isEditing"
                      placeholder="请输入手机号"
                    />
                  </el-form-item>
                </el-col>
                <el-col :span="12">
                  <el-form-item label="所属部门" prop="user.department">
                    <el-input
                      v-model="formData.user.department"
                      :disabled="!isEditing"
                      placeholder="请输入所属部门"
                    />
                  </el-form-item>
                </el-col>
              </el-row>

              <el-row :gutter="20">
                <el-col :span="12">
                  <el-form-item label="角色">
                    <el-input
                      :value="getRoleText(formData.user.role)"
                      disabled
                    />
                  </el-form-item>
                </el-col>
                <el-col :span="12">
                  <el-form-item label="个人简介" prop="bio">
                    <el-input
                      v-model="formData.bio"
                      :disabled="!isEditing"
                      type="textarea"
                      :rows="3"
                      placeholder="介绍一下您自己..."
                      maxlength="200"
                      show-word-limit
                    />
                  </el-form-item>
                </el-col>
              </el-row>
            </template>
          </el-form>
        </div>
      </div>

      <!-- 账户信息卡片 -->
      <div class="apple-content-card account-info-card">
        <div class="card-header">
          <div class="header-content">
            <h3 class="card-title">账户信息</h3>
            <p class="card-subtitle">账户状态和登录信息</p>
          </div>
        </div>
        <div class="card-content">
          <div class="info-grid">
            <div class="info-item">
              <div class="info-label">账户状态</div>
              <div class="info-value">
                <el-tag v-if="formData.user?.is_active" type="success" size="large">
                  <el-icon><CircleCheck /></el-icon>
                  正常
                </el-tag>
                <el-tag v-else type="danger" size="large">
                  <el-icon><CircleClose /></el-icon>
                  已禁用
                </el-tag>
              </div>
            </div>
            <div class="info-item">
              <div class="info-label">注册时间</div>
              <div class="info-value">
                {{ formatDateTime(formData.user?.created_at) }}
              </div>
            </div>
            <div class="info-item">
              <div class="info-label">最后登录IP</div>
              <div class="info-value">
                {{ formData.last_login_ip || '未知' }}
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 密码修改卡片 -->
      <div class="apple-content-card password-card">
        <div class="card-header">
          <div class="header-content">
            <h3 class="card-title">密码修改</h3>
            <p class="card-subtitle">定期修改密码以保护账户安全</p>
          </div>
        </div>
        <div class="card-content">
          <el-form
            ref="passwordFormRef"
            :model="passwordForm"
            :rules="passwordRules"
            label-width="120px"
          >
            <el-form-item label="当前密码" prop="old_password">
              <el-input
                v-model="passwordForm.old_password"
                type="password"
                placeholder="请输入当前密码"
                show-password
              />
            </el-form-item>
            <el-form-item label="新密码" prop="new_password">
              <el-input
                v-model="passwordForm.new_password"
                type="password"
                placeholder="请输入新密码"
                show-password
              />
            </el-form-item>
            <el-form-item label="确认密码" prop="confirm_password">
              <el-input
                v-model="passwordForm.confirm_password"
                type="password"
                placeholder="请再次输入新密码"
                show-password
              />
            </el-form-item>
            <el-form-item>
              <el-button
                type="primary"
                :loading="changingPassword"
                @click="changePassword"
              >
                <el-icon><Lock /></el-icon>
                修改密码
              </el-button>
            </el-form-item>
          </el-form>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { mapGetters } from 'vuex'
import { formatDateTime } from '@/utils/date'

export default {
  name: 'Profile',
  data() {
    const validatePass = (rule, value, callback) => {
      if (value !== this.passwordForm.new_password) {
        callback(new Error('两次输入密码不一致'))
      } else {
        callback()
      }
    }

    return {
      isEditing: false,
      saving: false,
      changingPassword: false,
      formData: {
        user: {
          real_name: '',
          username: '',
          email: '',
          student_id: '',
          phone: '',
          department: '',
          role: '',
          is_active: true,
          created_at: ''
        },
        avatar: null,
        bio: '',
        score: 100,
        last_login_ip: ''
      },
      originalData: null,
      passwordForm: {
        old_password: '',
        new_password: '',
        confirm_password: ''
      },
      rules: {
        'user.real_name': [
          { required: true, message: '请输入真实姓名', trigger: 'blur' }
        ],
        'user.username': [
          { required: true, message: '请输入用户名', trigger: 'blur' },
          { min: 3, max: 20, message: '用户名长度在 3 到 20 个字符', trigger: 'blur' }
        ],
        'user.email': [
          { required: true, message: '请输入邮箱地址', trigger: 'blur' },
          { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
        ],
        'user.phone': [
          { required: true, message: '请输入手机号', trigger: 'blur' },
          { pattern: /^1[3-9]\d{9}$/, message: '请输入正确的手机号', trigger: 'blur' }
        ],
        'user.student_id': [
          { required: true, message: '请输入学号或工号', trigger: 'blur' }
        ],
        'user.department': [
          { required: true, message: '请输入所属院系', trigger: 'blur' }
        ],
        bio: [
          { max: 200, message: '个人简介不能超过200个字符', trigger: 'blur' }
        ]
      },
      passwordRules: {
        old_password: [
          { required: true, message: '请输入当前密码', trigger: 'blur' }
        ],
        new_password: [
          { required: true, message: '请输入新密码', trigger: 'blur' },
          { min: 8, message: '密码长度不能少于8位', trigger: 'blur' }
        ],
        confirm_password: [
          { required: true, message: '请确认新密码', trigger: 'blur' },
          { validator: validatePass, trigger: 'blur' }
        ]
      },
      defaultAvatar: 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTIwIiBoZWlnaHQ9IjEyMCIgdmlld0JveD0iMCAwIDEyMCAxMjAiIGZpbGw9Im5vbmUiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyI+CjxyZWN0IHdpZHRoPSIxMjAiIGhlaWdodD0iMTIwIiByeD0iNjAiIGZpbGw9IiNGM0Y0RjYiLz4KPHN2ZyB4PSI0MCIgeT0iNDAiIHdpZHRoPSI0MCIgaGVpZ2h0PSI0MCIgdmlld0JveD0iMCAwIDI0IDI0IiBmaWxsPSIjOUI5QkEwIj4KPHBhdGggZD0iTTIwIDIyVjE5QTQgNCAwIDAgMCAxNiAxNUE0IDQgMCAwIDAgMTIgMTlWMTJhNCA0IDAgMCAwLTQgNEg0YTQgNCAwIDAgMCA0IDRWMjIiLz4KPGNpcmNsZSBjeD0iMTIiIGN5PSIxMiIgcj0iNCIvPgo8cGF0aCBkPSJNMyAxNEE3IDcgMCAwIDAgMTYgMjIiLz4KPC9zdmc+Cjwvc3ZnPgo='
    }
  },
  computed: {
    ...mapGetters('user', ['userInfo', 'token'])
  },
  async mounted() {
    await this.loadProfile()
  },
  methods: {
    formatDateTime,

    async loadProfile() {
      try {
        const response = await this.$http.get('/auth/profile/')
        this.formData = response.data
        this.originalData = JSON.parse(JSON.stringify(response.data))
      } catch (error) {
        console.error('加载用户档案失败:', error)
        this.$message.error('加载用户档案失败')
      }
    },

    getRoleText(role) {
      const roleMap = {
        'STUDENT': '学生',
        'TEACHER': '教师',
        'LAB_ADMIN': '实验室管理员',
        'SYS_ADMIN': '系统管理员',
        'ADMIN': '超级管理员'
      }
      return roleMap[role] || role
    },

    getAvatarUrl(avatar) {
      if (!avatar) return this.defaultAvatar
      // 如果是相对路径，添加完整的URL前缀
      if (typeof avatar === 'string' && avatar.startsWith('/media/')) {
        const baseURL = this.$http.defaults.baseURL || window.location.origin
        return baseURL.replace(/\/$/, '') + avatar
      }
      return avatar || this.defaultAvatar
    },

    startEdit() {
      this.isEditing = true
    },

    cancelEdit() {
      this.isEditing = false
      this.formData = JSON.parse(JSON.stringify(this.originalData))
    },

    triggerUpload() {
      this.$refs.fileInput.click()
    },

    async handleAvatarChange(event) {
      const file = event.target.files[0]
      if (!file) return

      // 验证文件类型
      if (!file.type.startsWith('image/')) {
        this.$message.error('请选择图片文件')
        return
      }

      // 验证文件大小（限制5MB）
      if (file.size > 5 * 1024 * 1024) {
        this.$message.error('图片大小不能超过5MB')
        return
      }

      // 创建FormData并上传 - 只上传头像文件
      const avatarFormData = new FormData()
      avatarFormData.append('avatar', file)

      // 保存原始头像URL
      const originalAvatar = this.formData.avatar

      try {
        // 使用临时预览
        const reader = new FileReader()
        reader.onload = (e) => {
          this.formData.avatar = e.target.result
        }
        reader.readAsDataURL(file)

        // 实际上传文件 - 只上传头像字段
        const response = await this.$http.put('/auth/profile/', avatarFormData, {
          headers: {
            'Content-Type': 'multipart/form-data'
          },
          transformRequest: [
            function(data) {
              // 对于FormData，让浏览器自动设置Content-Type
              return data
            }
          ]
        })

        // 更新数据，确保数据结构正确
        const responseData = response.data
        // 保持原有的formData结构，只更新avatar字段
        this.formData = {
          ...this.formData,
          avatar: responseData.avatar,
          user: responseData.user || this.formData.user,
          bio: responseData.bio !== undefined ? responseData.bio : this.formData.bio,
          score: responseData.score || this.formData.score,
          last_login_ip: responseData.last_login_ip || this.formData.last_login_ip
        }

        this.originalData = JSON.parse(JSON.stringify(this.formData))
        this.$message.success('头像上传成功')
      } catch (error) {
        console.error('头像上传失败:', error)
        this.$message.error('头像上传失败: ' + (error.response?.data?.message || error.message))
        // 恢复原头像
        this.formData.avatar = originalAvatar
      }

      // 清空input - 使用安全的方式
      if (event && event.target) {
        event.target.value = ''
      }
      // 额外清空refs中的fileInput
      if (this.$refs.fileInput) {
        this.$refs.fileInput.value = ''
      }
    },

    async saveProfile() {
      try {
        await this.$refs.formRef.validate()
        this.saving = true

        // 分离用户信息和档案信息（不包含头像文件）
        const dataToSend = {
          user: this.formData.user,
          bio: this.formData.bio
        }

        console.log('发送的数据:', dataToSend)

        const response = await this.$http.put('/auth/profile/', dataToSend)
        const responseData = response.data

        // 更新本地数据，确保所有字段都正确更新
        this.formData = {
          ...this.formData,
          user: responseData.user || this.formData.user,
          avatar: responseData.avatar || this.formData.avatar,
          bio: responseData.bio !== undefined ? responseData.bio : this.formData.bio,
          score: responseData.score || this.formData.score,
          last_login_ip: responseData.last_login_ip || this.formData.last_login_ip
        }

        this.originalData = JSON.parse(JSON.stringify(this.formData))
        this.isEditing = false

        // 更新Vuex中的用户信息
        if (responseData.user) {
          this.$store.commit('user/SET_USER_INFO', responseData.user)
        }

        this.$message.success('个人信息保存成功')
      } catch (error) {
        console.error('保存失败:', error)
        if (error.response?.data) {
          const errors = error.response.data

          // 遍历所有错误字段
          const errorMessages = []
          const processErrors = (obj, prefix = '') => {
            if (typeof obj === 'object' && obj !== null) {
              Object.keys(obj).forEach(key => {
                const value = obj[key]
                const fieldName = prefix ? `${prefix}.${key}` : key
                if (Array.isArray(value)) {
                  errorMessages.push(`${fieldName}: ${value.join(', ')}`)
                } else if (typeof value === 'object') {
                  processErrors(value, fieldName)
                } else {
                  errorMessages.push(`${fieldName}: ${value}`)
                }
              })
            }
          }

          processErrors(errors)

          if (errorMessages.length > 0) {
            this.$message.error('保存失败: ' + errorMessages[0])
          } else {
            this.$message.error(errors.message || '保存失败')
          }
        } else {
          this.$message.error('保存失败，请检查输入信息')
        }
      } finally {
        this.saving = false
      }
    },

    async changePassword() {
      try {
        await this.$refs.passwordFormRef.validate()
        this.changingPassword = true

        await this.$http.post('/auth/change-password/', {
          old_password: this.passwordForm.old_password,
          new_password: this.passwordForm.new_password
        })

        this.passwordForm = {
          old_password: '',
          new_password: '',
          confirm_password: ''
        }
        this.$message.success('密码修改成功')
      } catch (error) {
        console.error('密码修改失败:', error)
        if (error.response?.data?.error) {
          this.$message.error(error.response.data.error)
        } else {
          this.$message.error('密码修改失败')
        }
      } finally {
        this.changingPassword = false
      }
    }
  }
}
</script>

<style scoped>
@import '../styles/apple-theme.css';

/* Apple 个人信息主容器 */
.apple-profile {
  padding: 0;
  min-height: 100%;
  background: transparent;
}

/* 页面标题区域 */
.profile-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: var(--spacing-2xl);
  padding: var(--spacing-lg) 0;
}

.header-content h1 {
  margin: 0 0 var(--spacing-xs) 0;
  background: linear-gradient(135deg, var(--text-primary) 0%, var(--text-secondary) 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.header-content p {
  margin: 0;
}

.header-actions {
  display: flex;
  gap: var(--spacing-md);
}

/* 个人信息内容区域 */
.profile-content {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-xl);
}

/* Apple 风格内容卡片 */
.apple-content-card {
  background: var(--bg-glass);
  backdrop-filter: blur(20px) saturate(180%);
  -webkit-backdrop-filter: blur(20px) saturate(180%);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-sm);
  overflow: hidden;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.apple-content-card:hover {
  box-shadow: var(--shadow-md);
  border-color: var(--border-medium);
}

/* 卡片头部 */
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding: var(--spacing-lg);
  border-bottom: 1px solid var(--border-light);
  background: rgba(255, 255, 255, 0.5);
}

.card-title {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 var(--spacing-xs) 0;
  line-height: 1.3;
}

.card-subtitle {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0;
  font-weight: 400;
}

/* 卡片内容 */
.card-content {
  padding: var(--spacing-xl);
}

/* 头像区域 */
.profile-avatar-section {
  display: flex;
  align-items: center;
  gap: var(--spacing-xl);
  margin-bottom: var(--spacing-xl);
  padding: var(--spacing-lg);
  background: rgba(255, 255, 255, 0.3);
  border-radius: var(--radius-lg);
}

.avatar-wrapper {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--spacing-md);
}

.avatar-upload-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(0, 0, 0, 0.5);
  border-radius: 50%;
  opacity: 0;
  transition: opacity 0.3s ease;
  cursor: pointer;
}

.avatar-wrapper:hover .avatar-upload-overlay {
  opacity: 1;
}

.profile-score {
  text-align: center;
}

.score-label {
  font-size: 14px;
  color: var(--text-secondary);
  margin-bottom: var(--spacing-xs);
}

.score-value {
  font-size: 36px;
  font-weight: 700;
  color: var(--apple-blue);
  font-variant-numeric: tabular-nums;
}

/* 表单样式 */
.profile-form {
  max-width: 100%;
}

/* 账户信息网格 */
.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: var(--spacing-lg);
}

.info-item {
  padding: var(--spacing-lg);
  background: rgba(255, 255, 255, 0.3);
  border-radius: var(--radius-md);
  border: 1px solid var(--border-light);
}

.info-label {
  font-size: 14px;
  color: var(--text-secondary);
  margin-bottom: var(--spacing-xs);
  font-weight: 500;
}

.info-value {
  font-size: 16px;
  color: var(--text-primary);
  font-weight: 600;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .profile-header {
    flex-direction: column;
    gap: var(--spacing-lg);
    align-items: stretch;
  }

  .header-actions {
    flex-direction: column;
  }

  .profile-avatar-section {
    flex-direction: column;
    text-align: center;
  }

  .info-grid {
    grid-template-columns: 1fr;
  }

  .card-content {
    padding: var(--spacing-lg);
  }
}
</style>
