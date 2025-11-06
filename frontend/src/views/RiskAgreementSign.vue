<template>
  <div class="risk-agreement-container">
    <el-card class="agreement-card">
      <template #header>
        <div class="card-header">
          <h2>高风险设备使用风险同意书</h2>
          <el-tag type="danger" size="large">必须签署</el-tag>
        </div>
      </template>

      <div v-if="loading" class="loading-container">
        <el-skeleton :rows="10" animated />
      </div>

      <div v-else-if="agreement && booking" class="agreement-content">
        <!-- 设备信息 -->
        <el-alert
          :title="`设备：${booking.equipment.name} (${booking.equipment.model})`"
          type="warning"
          :closable="false"
          show-icon
          class="equipment-info"
        />

        <!-- 风险同意书内容 -->
        <div class="agreement-text">
          <h3>{{ agreement.title }}</h3>
          <div class="content" v-html="agreement.content"></div>
        </div>

        <!-- 签名区域 -->
        <div class="signature-section">
          <h4>移动端电子签名</h4>
          <p class="signature-note">
            <el-icon><Download /></el-icon>
            请使用手机扫描下方二维码进行手写签名
          </p>

          <!-- QR码签名区域 -->
          <div class="qr-signature-section">
            <div v-if="!qrCodeUrl" class="qr-generate">
              <el-icon class="qr-icon"><QrCode /></el-icon>
              <h3>点击生成签名二维码</h3>
              <p class="qr-hint">生成后请使用手机扫描</p>
              <el-button
                type="primary"
                size="large"
                :loading="generatingQR"
                @click="generateQRCode"
                class="generate-qr-btn"
              >
                立即生成二维码
              </el-button>
            </div>
            <div v-else class="qr-display">
              <div class="qr-container">
                <img :src="qrCodeUrl" alt="签名二维码" class="qr-code" />
                <div class="qr-status" :class="qrStatus.class">
                  <el-icon v-if="qrStatus.type === 'signed'"><SuccessFilled /></el-icon>
                  <el-icon v-else-if="qrStatus.type === 'expired'"><CircleClose /></el-icon>
                  <el-icon v-else-if="qrStatus.type === 'loading'"><Loading /></el-icon>
                  <el-icon v-else><Timer /></el-icon>
                  <span>{{ qrStatus.text }}</span>
                </div>
              </div>
              <el-button @click="generateQRCode" class="regenerate-btn" size="large">
                <el-icon><Refresh /></el-icon>
                重新生成二维码
              </el-button>
            </div>
          </div>

          <!-- 确认条款 -->
          <div class="confirmation-section">
            <el-checkbox v-model="confirmed" size="large">
              我已仔细阅读并完全理解上述风险告知内容，自愿承担使用该设备的所有风险，并严格遵守安全操作规程。
            </el-checkbox>
          </div>

          <!-- 签名状态显示 -->
          <div class="signature-status">
            <el-alert
              v-if="mobileSigned"
              title="✓ 移动端签名已完成"
              type="success"
              :closable="false"
              show-icon
            />
            <el-alert
              v-else
              title="等待移动端签名..."
              type="info"
              :closable="false"
              show-icon
            />
          </div>

          <!-- 操作按钮 -->
          <div class="action-buttons">
            <el-button @click="goBack" size="large">返回</el-button>
            <el-button
              type="primary"
              size="large"
              :disabled="!canSubmit"
              :loading="submitting"
              @click="submitSignature"
            >
              确认签署
            </el-button>
          </div>
        </div>
      </div>

      <div v-else class="error-container">
        <el-result
          icon="error"
          title="加载失败"
          sub-title="无法加载风险同意书信息，请稍后重试"
        >
          <template #extra>
            <el-button type="primary" @click="loadData">重新加载</el-button>
          </template>
        </el-result>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useStore } from 'vuex'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Warning, Download, SuccessFilled, CircleClose, Timer, Loading, QrCode, Refresh } from '@element-plus/icons-vue'
import api from '@/utils/api'
import QRCode from 'qrcode'

const route = useRoute()
const router = useRouter()
const store = useStore()

// 响应式数据
const loading = ref(true)
const submitting = ref(false)
const agreement = ref(null)
const booking = ref(null)
const confirmed = ref(false)
const csrfToken = ref('')

// QR码签名相关数据
const qrCodeUrl = ref('')
const generatingQR = ref(false)
const checkInterval = ref(null)
const qrToken = ref('')
const mobileSigned = ref(false)  // 移动端签名完成标记

// 计算属性
const bookingId = computed(() => route.params.id)
const canSubmit = computed(() => {
  const result = mobileSigned.value && confirmed.value
  console.log('=== Button State ===')
  console.log('mobileSigned:', mobileSigned.value)
  console.log('confirmed:', confirmed.value)
  console.log('canSubmit:', result)
  console.log('==================')
  return result
})

// QR码状态计算属性
const qrStatus = computed(() => {
  if (!qrToken.value) {
    return { type: 'pending', text: '请点击生成二维码', class: 'status-pending' }
  }
  return { type: 'waiting', text: '请使用手机扫码签名', class: 'status-waiting' }
})

// 获取CSRF token的函数
const getCsrfTokenFromCookie = () => {
  const name = 'csrftoken'
  let cookieValue = null
  if (document.cookie && document.cookie !== '') {
    const cookies = document.cookie.split(';')
    for (let i = 0; i < cookies.length; i++) {
      const cookie = cookies[i].trim()
      if (cookie.substring(0, name.length + 1) === (name + '=')) {
        cookieValue = decodeURIComponent(cookie.substring(name.length + 1))
        break
      }
    }
  }
  return cookieValue
}

// 异步获取CSRF token
const fetchCsrfToken = async () => {
  try {
    // 首先尝试从cookie获取
    const cookieToken = getCsrfTokenFromCookie()
    if (cookieToken) {
      csrfToken.value = cookieToken
      return
    }
    
    // 如果cookie中没有，则请求API获取
    const response = await api.get('/csrf/')
    const newCookieToken = getCsrfTokenFromCookie()
    csrfToken.value = newCookieToken || response.data.csrfToken
  } catch (error) {
    console.error('获取CSRF token失败:', error)
  }
}

// 上传配置
const uploadUrl = computed(() => `${api.defaults.baseURL}/booking/risk-agreement-signatures/`)
const uploadHeaders = computed(() => {
  const headers = {}
  if (csrfToken.value) {
    headers['X-CSRFToken'] = csrfToken.value
  }
  return headers
})
const uploadData = computed(() => ({
  booking: bookingId.value,
  agreement: agreement.value?.id
}))

// 生成QR码
const generateQRCode = async () => {
  try {
    generatingQR.value = true

    // 调用后端API生成二维码
    const response = await api.post(`/booking/${bookingId.value}/generate-mobile-signature/`, {
      signature_type: 'RISK_AGREEMENT'
    })

    const data = response.data
    if (data.success) {
      // 保存token
      qrToken.value = data.token

      // 生成二维码图片
      const fullUrl = window.location.origin + data.qr_code_url
      qrCodeUrl.value = await QRCode.toDataURL(fullUrl, {
        width: 300,
        margin: 2
      })

      ElMessage.success('二维码生成成功，请使用手机扫码')

      // 开始检查签名状态
      startCheckingSignature()
    } else {
      ElMessage.error(data.message || '生成二维码失败')
    }
  } catch (error) {
    console.error('生成二维码失败:', error)
    ElMessage.error('生成二维码失败，请重试')
  } finally {
    generatingQR.value = false
  }
}

// 开始检查签名状态
const startCheckingSignature = () => {
  // 清除之前的定时器
  if (checkInterval.value) {
    clearInterval(checkInterval.value)
  }

  // 设置定时检查
  checkInterval.value = setInterval(async () => {
    try {
      const response = await api.get(`/booking/api/check-signature-status/${qrToken.value}/`)
      const data = response.data

      if (data.signed) {
        // 签名成功
        clearInterval(checkInterval.value)
        console.log('Mobile signature detected! Setting mobileSigned = true')
        qrStatus.value = {
          type: 'signed',
          text: '签名已完成',
          class: 'status-signed'
        }
        mobileSigned.value = true  // 设置签名完成标记
        console.log('mobileSigned.value:', mobileSigned.value)
        ElMessage.success('移动端签名完成！')
      } else if (data.expired) {
        // 二维码过期
        clearInterval(checkInterval.value)
        qrStatus.value = {
          type: 'expired',
          text: '二维码已过期',
          class: 'status-expired'
        }
        ElMessage.warning('二维码已过期，请重新生成')
      }
    } catch (error) {
      console.error('检查签名状态失败:', error)
    }
  }, 2000) // 每2秒检查一次
}

// 方法
const loadData = async () => {
  try {
    loading.value = true

    // 并行加载预约信息和风险同意书
    const [bookingRes, agreementRes] = await Promise.all([
      api.get(`/booking/${bookingId.value}/`),
      api.get('/booking/risk-agreements/active/')
    ])

    booking.value = bookingRes.data
    agreement.value = agreementRes.data

    // 检查是否已经签署
    if (booking.value.risk_agreement_signed) {
      ElMessage.warning('您已经签署过风险同意书，正在跳转到预约列表...')
      setTimeout(() => {
        router.push('/booking')
      }, 2000)
      return
    }

    // 检查是否需要签署风险同意书
    if (!booking.value.requires_risk_agreement) {
      ElMessage.info('该设备无需签署风险同意书')
      router.push('/booking')
      return
    }

  } catch (error) {
    console.error('加载数据失败:', error)
    ElMessage.error('加载数据失败，请稍后重试')
  } finally {
    loading.value = false
  }
}

const submitSignature = async () => {
  try {
    // 检查移动端签名是否完成
    if (!mobileSigned.value) {
      ElMessage.error('请先完成移动端签名')
      return
    }

    // 确认条款是否勾选
    if (!confirmed.value) {
      ElMessage.error('请先阅读并勾选确认条款')
      return
    }

    await ElMessageBox.confirm(
      '确认签署风险同意书？签署后将继续预约审批流程。',
      '确认签署',
      {
        confirmButtonText: '确认签署',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    submitting.value = true

    // 提交签名确认
    await api.post(`/booking/${bookingId.value}/sign-risk/`)

    ElMessage.success('风险同意书签署成功，预约申请已提交审批')
    router.push('/booking')

  } catch (error) {
    if (error !== 'cancel') {
      console.error('=== 签署失败 ===')
      console.error('完整错误对象:', error)
      console.error('响应数据:', error.response?.data)
      console.error('状态码:', error.response?.status)
      console.error('请求URL:', `/booking/${bookingId.value}/sign-risk/`)

      // 显示详细的错误信息
      let errorMsg = '签署失败'
      if (error.response) {
        // 服务器返回的错误
        errorMsg = error.response.data?.error || JSON.stringify(error.response.data) || `HTTP ${error.response.status}`
      } else if (error.request) {
        // 网络错误
        errorMsg = '网络错误，请检查网络连接'
      } else {
        // 其他错误
        errorMsg = error.message || '未知错误'
      }

      ElMessage.error(`签署失败: ${errorMsg}`)
    }
  } finally {
    submitting.value = false
  }
}

const goBack = () => {
  router.go(-1)
}

// 生命周期
onMounted(async () => {
  await fetchCsrfToken()
  loadData()
})

// 组件卸载时清理
onUnmounted(() => {
  if (checkInterval.value) {
    clearInterval(checkInterval.value)
  }
})
</script>

<style scoped>
.risk-agreement-container {
  max-width: 800px;
  margin: 0 auto;
  padding: 20px;
}

.agreement-card {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-header h2 {
  margin: 0;
  color: #303133;
}

.loading-container {
  padding: 20px;
}

.equipment-info {
  margin-bottom: 20px;
}

.agreement-text {
  margin-bottom: 30px;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
  border-left: 4px solid #e6a23c;
}

.agreement-text h3 {
  margin-top: 0;
  color: #303133;
}

.agreement-text .content {
  line-height: 1.8;
  color: #606266;
}

.signature-section {
  border-top: 1px solid #ebeef5;
  padding-top: 20px;
}

.signature-section h4 {
  margin-bottom: 10px;
  color: #303133;
  font-size: 18px;
  font-weight: 600;
}

.signature-note {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 30px;
  color: #409eff;
  font-size: 15px;
  font-weight: 500;
}

/* QR码签名区域 */
.qr-signature-section {
  margin-bottom: 30px;
}

.qr-generate {
  text-align: center;
  padding: 60px 40px;
  border: 2px dashed #409eff;
  border-radius: 12px;
  background: linear-gradient(135deg, #ecf5ff 0%, #f0f9ff 100%);
  transition: all 0.3s;
}

.qr-generate:hover {
  border-color: #66b1ff;
  background: linear-gradient(135deg, #d9edff 0%, #e6f3ff 100%);
}

.qr-icon {
  font-size: 80px;
  color: #409eff;
  margin-bottom: 20px;
}

.qr-generate h3 {
  color: #303133;
  font-size: 20px;
  margin: 0 0 10px 0;
  font-weight: 600;
}

.qr-hint {
  color: #606266;
  font-size: 14px;
  margin: 0 0 30px 0;
}

.generate-qr-btn {
  padding: 14px 50px;
  font-size: 16px;
  font-weight: 600;
  box-shadow: 0 4px 12px rgba(64, 158, 255, 0.3);
  transition: all 0.3s;
}

.generate-qr-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 16px rgba(64, 158, 255, 0.4);
}

.qr-display {
  text-align: center;
  padding: 30px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
}

.qr-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: 25px;
}

.qr-code {
  width: 280px;
  height: 280px;
  border-radius: 12px;
  box-shadow: 0 8px 24px rgba(64, 158, 255, 0.2);
  background: white;
  padding: 15px;
  transition: all 0.3s;
}

.qr-code:hover {
  transform: scale(1.02);
  box-shadow: 0 12px 32px rgba(64, 158, 255, 0.3);
}

.qr-status {
  margin-top: 20px;
  padding: 12px 24px;
  border-radius: 8px;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-size: 15px;
  font-weight: 500;
}

.qr-status.status-pending {
  background: #f4f4f5;
  color: #606266;
}

.qr-status.status-waiting {
  background: #ecf5ff;
  color: #409eff;
  animation: pulse 2s infinite;
}

.qr-status.status-signed {
  background: #f0f9ff;
  color: #67c23a;
}

.qr-status.status-expired {
  background: #fef0f0;
  color: #f56c6c;
}

@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.7;
  }
}

.regenerate-btn {
  margin-top: 15px;
  padding: 10px 30px;
  font-size: 14px;
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.confirmation-section {
  margin-bottom: 30px;
  padding: 20px;
  background: #fff7e6;
  border-radius: 8px;
  border: 1px solid #ffd666;
}

.action-buttons {
  display: flex;
  justify-content: center;
  gap: 20px;
}

.error-container {
  padding: 40px 20px;
}

:deep(.el-checkbox__label) {
  line-height: 1.6;
  font-size: 14px;
}
</style>