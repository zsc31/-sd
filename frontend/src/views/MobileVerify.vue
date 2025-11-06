<template>
  <div class="mobile-verify-page">
    <div class="container">
      <div class="card">
        <div class="card-header">
          <h1>设备验证</h1>
          <p>请输入您的姓名以验证预约</p>
        </div>
        <div class="card-body">
          <el-alert
            v-if="alertMessage"
            :title="alertMessage"
            :type="alertType"
            :closable="false"
            show-icon
            style="margin-bottom: 16px"
          />

          <div v-if="equipmentInfo" class="equipment-info">
            <h3>设备信息</h3>
            <el-descriptions :column="1" border>
              <el-descriptions-item label="设备名称">
                {{ equipmentInfo.name }}
              </el-descriptions-item>
              <el-descriptions-item label="设备型号">
                {{ equipmentInfo.model || '未设置' }}
              </el-descriptions-item>
              <el-descriptions-item label="位置">
                {{ equipmentInfo.location || '未设置' }}
              </el-descriptions-item>
              <el-descriptions-item label="状态">
                <el-tag :type="getEquipmentStatusType(equipmentInfo.status)">
                  {{ getEquipmentStatusText(equipmentInfo.status) }}
                </el-tag>
              </el-descriptions-item>
            </el-descriptions>
          </div>

          <el-form v-if="!showResults" @submit.prevent="handleVerify" :model="form" class="verify-form">
            <el-form-item>
              <el-input
                v-model="form.userName"
                placeholder="请输入与预约时一致的姓名"
                size="large"
              />
            </el-form-item>
            <el-form-item>
              <el-button
                type="primary"
                size="large"
                style="width: 100%"
                :loading="loading"
                @click="handleVerify"
              >
                {{ loading ? '验证中...' : '验证预约' }}
              </el-button>
            </el-form-item>
          </el-form>

          <div v-if="bookingInfo" class="booking-info">
            <h4>预约信息</h4>
            <el-descriptions :column="1" border>
              <el-descriptions-item label="预约人">
                {{ bookingInfo.user_name }}
              </el-descriptions-item>
              <el-descriptions-item label="开始时间">
                {{ formatDateTime(bookingInfo.start_time) }}
              </el-descriptions-item>
              <el-descriptions-item label="结束时间">
                {{ formatDateTime(bookingInfo.end_time) }}
              </el-descriptions-item>
              <el-descriptions-item label="使用状态">
                {{ getUsageStatusText(bookingInfo.usage_status) }}
              </el-descriptions-item>
            </el-descriptions>
          </div>

          <div v-if="showResults" class="action-section">
            <!-- 预约流程：签名成功后显示提交成功，不显示操作按钮 -->
            <div v-if="isBookingFlow">
              <!-- 低风险设备：直接显示提交成功 -->
              <div v-if="!equipmentInfo.category?.is_high_risk" class="action-buttons">
                <el-result
                  icon="success"
                  title="验证成功"
                  :sub-title="`设备：${equipmentInfo.name}`"
                ></el-result>

                <el-button
                  size="large"
                  style="width: 100%; margin-top: 20px"
                  @click="resetForm"
                >
                  重新验证
                </el-button>
              </div>

              <!-- 高风险设备：未签名时显示风险同意书，签名成功后显示提交成功 -->
              <div v-else class="high-risk-section">
                <!-- 签名成功后显示提交成功 -->
                <div v-if="riskSignatureSubmitted" class="signature-success">
                  <el-result
                    icon="success"
                    title="风险同意书签署成功"
                    :sub-title="`设备：${equipmentInfo.name}，已确认了解设备风险`"
                  ></el-result>

                  <el-button
                    size="large"
                    style="width: 100%; margin-top: 20px"
                    @click="resetForm"
                  >
                    完成
                  </el-button>
                </div>

                <!-- 未签名时显示风险同意书 -->
                <div v-else>
                  <el-alert
                    title="高风险设备"
                    type="warning"
                    :description="`该设备属于高风险设备（${equipmentInfo.category.name}），使用前必须签署风险同意书`"
                    show-icon
                    :closable="false"
                    style="margin-bottom: 16px"
                  />

                  <div class="risk-agreement-card">
                    <h3>⚠️ 风险告知书</h3>

                    <div class="risk-content">
                      <p class="risk-intro">
                        <strong>{{ equipmentInfo.name }}</strong>
                      </p>
                      <p class="risk-intro" v-if="equipmentInfo.model">
                        型号：{{ equipmentInfo.model }}
                      </p>

                      <div class="safety-notice" v-if="equipmentInfo.safety_notice">
                        <h4>安全须知：</h4>
                        <p>{{ equipmentInfo.safety_notice }}</p>
                      </div>
                      <div class="safety-notice" v-else>
                        <h4>使用风险：</h4>
                        <p>本设备为高风险设备，使用过程中可能存在安全风险。请严格遵守操作规程，做好防护措施。</p>
                      </div>

                      <div class="risk-checklist">
                        <el-checkbox v-model="riskAccepted" size="large">
                          我已阅读并理解设备风险，同意承担相应责任
                        </el-checkbox>
                      </div>
                    </div>

                    <el-button
                      type="danger"
                      size="large"
                      style="width: 100%; margin-top: 20px"
                      :disabled="!riskAccepted"
                      @click="openSignaturePad"
                    >
                      手写签名确认
                    </el-button>
                  </div>
                </div>
              </div>
            </div>

            <!-- 使用流程：正常显示操作按钮 -->
            <div v-else>
              <!-- 低风险设备：直接显示操作按钮 -->
              <div v-if="!equipmentInfo.category?.is_high_risk || riskSignatureSubmitted" class="action-buttons">
                <el-button
                  v-if="canStartUse"
                  type="primary"
                  size="large"
                  style="width: 100%; margin-bottom: 12px"
                  :loading="actionLoading"
                  @click="handleStartUse"
                >
                  开始使用
                </el-button>

                <el-button
                  v-if="canReturn"
                  type="success"
                  size="large"
                  style="width: 100%; margin-bottom: 12px"
                  :loading="actionLoading"
                  @click="handleReturnEquipment"
                >
                  归还设备
                </el-button>

                <el-button
                  size="large"
                  style="width: 100%"
                  @click="resetForm"
                >
                  重新验证
                </el-button>
              </div>

              <!-- 高风险设备：未签名时显示风险同意书，签名成功后显示操作按钮 -->
              <div v-if="equipmentInfo.category?.is_high_risk && !riskSignatureSubmitted" class="high-risk-section">
                <el-alert
                  title="高风险设备"
                  type="warning"
                  :description="`该设备属于高风险设备（${equipmentInfo.category.name}），使用前必须签署风险同意书`"
                  show-icon
                  :closable="false"
                  style="margin-bottom: 16px"
                />

                <div class="risk-agreement-card">
                  <h3>⚠️ 风险告知书</h3>

                  <div class="risk-content">
                    <p class="risk-intro">
                      <strong>{{ equipmentInfo.name }}</strong>
                    </p>
                    <p class="risk-intro" v-if="equipmentInfo.model">
                      型号：{{ equipmentInfo.model }}
                    </p>

                    <div class="safety-notice" v-if="equipmentInfo.safety_notice">
                      <h4>安全须知：</h4>
                      <p>{{ equipmentInfo.safety_notice }}</p>
                    </div>
                    <div class="safety-notice" v-else>
                      <h4>使用风险：</h4>
                      <p>本设备为高风险设备，使用过程中可能存在安全风险。请严格遵守操作规程，做好防护措施。</p>
                    </div>

                    <div class="risk-checklist">
                      <el-checkbox v-model="riskAccepted" size="large">
                        我已阅读并理解设备风险，同意承担相应责任
                      </el-checkbox>
                    </div>
                  </div>

                  <el-button
                    type="danger"
                    size="large"
                    style="width: 100%; margin-top: 20px"
                    :disabled="!riskAccepted"
                    @click="openSignaturePad"
                  >
                    手写签名确认
                  </el-button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 手写签名板 -->
    <el-dialog
      v-model="showSignaturePad"
      title="手写签名"
      width="95%"
      :close-on-click-modal="false"
      :close-on-press-escape="false"
    >
      <div class="signature-container">
        <div class="signature-pad-wrapper">
          <canvas
            ref="signatureCanvas"
            class="signature-pad"
            @mousedown="startDrawing"
            @mousemove="draw"
            @mouseup="stopDrawing"
            @touchstart="handleTouchStart"
            @touchmove="handleTouchMove"
            @touchend="handleTouchEnd"
          ></canvas>
          <div class="signature-pad-placeholder" v-if="!hasSignature">
            请在此区域签名
          </div>
        </div>

        <div class="signature-actions">
          <el-button @click="clearSignature" size="large">清空重签</el-button>
          <el-button
            type="primary"
            size="large"
            :disabled="!hasSignature"
            @click="submitSignature"
          >
            确认签名
          </el-button>
        </div>

        <div class="signature-info">
          <p>签名人：{{ form.userName }}</p>
          <p>设备：{{ equipmentInfo.name }}</p>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import api from '@/utils/api'
import { formatDateTime } from '@/utils/date'

export default {
  name: 'MobileVerify',
  setup() {
    const route = useRoute()

    // 响应式数据
    const form = reactive({
      userName: ''
    })
    const loading = ref(false)
    const actionLoading = ref(false)
    const alertMessage = ref('')
    const alertType = ref('error')
    const equipmentInfo = ref(null)
    const bookingInfo = ref(null)
    const canStartUse = ref(false)
    const canReturn = ref(false)
    const showResults = ref(false)

    // 签名相关数据
    const showSignaturePad = ref(false)
    const riskAccepted = ref(false)
    const hasSignature = ref(false)
    const signatureCanvas = ref(null)
    const isDrawing = ref(false)
    const riskSignatureSubmitted = ref(false)
    const isBookingFlow = ref(false)
    let ctx = null

    // 获取URL参数中的qr_data
    const getQrData = () => {
      return route.query.qr_data
    }

    // 检测是否来自预约流程
    const checkBookingFlow = () => {
      const flowType = route.query.type
      console.log('=== DEBUG isBookingFlow ===')
      console.log('URL type parameter:', flowType)
      console.log('Checking: flowType === "booking"', flowType === 'booking')
      isBookingFlow.value = flowType === 'booking'
      console.log('Final isBookingFlow.value:', isBookingFlow.value)
      console.log('=== END DEBUG ===')
    }

    checkBookingFlow()

    // 显示提示信息
    const showAlert = (message, type = 'error') => {
      alertMessage.value = message
      alertType.value = type
      setTimeout(() => {
        alertMessage.value = ''
      }, 5000)
    }

    // 验证预约
    const handleVerify = async () => {
      const qrData = getQrData()
      const userName = form.userName.trim()

      if (!qrData) {
        showAlert('缺少二维码数据，请重新扫码')
        return
      }

      if (!userName) {
        showAlert('请输入您的姓名')
        return
      }

      loading.value = true

      try {
        let response
        let data

        if (isBookingFlow.value) {
          // 预约流程：使用专门的API，允许查询所有状态的预约
          response = await api.post('booking/api/verify-for-signature/', {
            qr_data: qrData,
            real_name: userName
          })
          data = response.data
        } else {
          // 设备使用流程：使用原有的API，查询已批准的预约
          response = await api.post('equipment/scan/verify/', {
            qr_data: qrData,
            real_name: userName
          })
          data = response.data
        }

        if (data.success) {
          equipmentInfo.value = data.equipment

          if (data.booking && data.booking.booking_id) {
            bookingInfo.value = data.booking
            canStartUse.value = data.can_start_use
            canReturn.value = data.can_return
            showResults.value = true
          }

          showAlert('验证成功！', 'success')
        } else {
          showAlert(data.error || '验证失败')
        }
      } catch (error) {
        showAlert('网络错误，请稍后重试')
      } finally {
        loading.value = false
      }
    }

    // 开始使用
    const handleStartUse = async () => {
      const qrData = getQrData()
      const userName = form.userName.trim()

      actionLoading.value = true

      try {
        const response = await api.post('/equipment/scan/start-use/', {
          qr_data: qrData,
          real_name: userName
        })

        if (response.data.success) {
          ElMessage.success('开始使用成功！')
          resetForm()
        } else {
          showAlert(response.data.error || '操作失败')
        }
      } catch (error) {
        showAlert('网络错误，请稍后重试')
      } finally {
        actionLoading.value = false
      }
    }

    // 归还设备
    const handleReturnEquipment = async () => {
      if (!confirm('确定要归还设备吗？')) {
        return
      }

      const qrData = getQrData()
      const userName = form.userName.trim()

      actionLoading.value = true

      try {
        const response = await api.post('/equipment/scan/return/', {
          qr_data: qrData,
          real_name: userName
        })

        if (response.data.success) {
          ElMessage.success('设备归还成功！')
          resetForm()
        } else {
          showAlert(response.data.error || '操作失败')
        }
      } catch (error) {
        showAlert('网络错误，请稍后重试')
      } finally {
        actionLoading.value = false
      }
    }

    // 重置表单
    const resetForm = () => {
      form.userName = ''
      equipmentInfo.value = null
      bookingInfo.value = null
      canStartUse.value = false
      canReturn.value = false
      showResults.value = false
      alertMessage.value = ''
      // 重置签名相关状态
      riskAccepted.value = false
      hasSignature.value = false
      riskSignatureSubmitted.value = false
      if (signatureCanvas.value && ctx) {
        ctx.clearRect(0, 0, signatureCanvas.value.width, signatureCanvas.value.height)
      }
    }

    // 状态类型获取
    const getEquipmentStatusType = (status) => {
      const typeMap = {
        'AVAILABLE': 'success',
        'OCCUPIED': 'warning',
        'MAINTENANCE': 'danger'
      }
      return typeMap[status] || ''
    }

    const getEquipmentStatusText = (status) => {
      const textMap = {
        'AVAILABLE': '可用',
        'OCCUPIED': '使用中',
        'MAINTENANCE': '维护中'
      }
      return textMap[status] || status
    }

    const getUsageStatusText = (status) => {
      const textMap = {
        'NOT_STARTED': '未开始',
        'NORMAL': '使用中',
        'SUSPENDED': '已暂停',
        'COMPLETED': '已完成'
      }
      return textMap[status] || status
    }

    // 页面加载时检查
    const checkQrData = () => {
      const qrData = getQrData()
      if (!qrData) {
        showAlert('缺少二维码数据，请重新扫码')
      }
    }

    checkQrData()

    // 打开签名板
    const openSignaturePad = () => {
      showSignaturePad.value = true
      // 延迟初始化画布，确保DOM已渲染
      setTimeout(() => {
        initSignaturePad()
      }, 100)
    }

    // 初始化签名画布
    const initSignaturePad = () => {
      if (!signatureCanvas.value) return

      const canvas = signatureCanvas.value
      canvas.width = canvas.offsetWidth
      canvas.height = 250

      ctx = canvas.getContext('2d')
      ctx.strokeStyle = '#000'
      ctx.lineWidth = 2
      ctx.lineCap = 'round'
      ctx.lineJoin = 'round'
    }

    // 鼠标事件
    const startDrawing = (e) => {
      isDrawing.value = true
      const rect = signatureCanvas.value.getBoundingClientRect()
      const x = e.clientX - rect.left
      const y = e.clientY - rect.top
      ctx.beginPath()
      ctx.moveTo(x, y)
    }

    const draw = (e) => {
      if (!isDrawing.value) return
      const rect = signatureCanvas.value.getBoundingClientRect()
      const x = e.clientX - rect.left
      const y = e.clientY - rect.top
      ctx.lineTo(x, y)
      ctx.stroke()
      hasSignature.value = true
    }

    const stopDrawing = () => {
      isDrawing.value = false
    }

    // 触摸事件
    const handleTouchStart = (e) => {
      e.preventDefault()
      if (e.touches.length === 1) {
        const touch = e.touches[0]
        const rect = signatureCanvas.value.getBoundingClientRect()
        const x = touch.clientX - rect.left
        const y = touch.clientY - rect.top
        ctx.beginPath()
        ctx.moveTo(x, y)
        isDrawing.value = true
      }
    }

    const handleTouchMove = (e) => {
      e.preventDefault()
      if (!isDrawing.value) return
      if (e.touches.length === 1) {
        const touch = e.touches[0]
        const rect = signatureCanvas.value.getBoundingClientRect()
        const x = touch.clientX - rect.left
        const y = touch.clientY - rect.top
        ctx.lineTo(x, y)
        ctx.stroke()
        hasSignature.value = true
      }
    }

    const handleTouchEnd = (e) => {
      e.preventDefault()
      isDrawing.value = false
    }

    // 清空签名
    const clearSignature = () => {
      if (signatureCanvas.value && ctx) {
        ctx.clearRect(0, 0, signatureCanvas.value.width, signatureCanvas.value.height)
        hasSignature.value = false
      }
    }

    // 提交签名
    const submitSignature = async () => {
      if (!hasSignature.value) {
        showAlert('请先签名', 'warning')
        return
      }

      try {
        // 获取签名图片的Base64数据
        const signatureData = signatureCanvas.value.toDataURL('image/png')

        const qrData = getQrData()
        const userName = form.userName.trim()

        const response = await api.post('/equipment/scan/submit-risk-signature/', {
          qr_data: qrData,
          real_name: userName,
          signature_data: signatureData,
          booking_id: bookingInfo.value?.booking_id
        })

        if (response.data.success) {
          ElMessage.success('风险同意书签署成功！')
          showSignaturePad.value = false
          riskAccepted.value = false
          hasSignature.value = false
          riskSignatureSubmitted.value = true

          // 签名成功后重新验证，显示操作按钮
          // 通过修改 riskSignatureSubmitted 来触发界面更新
        } else {
          showAlert(response.data.error || '签名提交失败')
        }
      } catch (error) {
        showAlert('签名提交失败：' + (error.response?.data?.error || error.message))
      }
    }

    return {
      form,
      loading,
      actionLoading,
      alertMessage,
      alertType,
      equipmentInfo,
      bookingInfo,
      canStartUse,
      canReturn,
      showResults,
      // 签名相关
      showSignaturePad,
      riskAccepted,
      hasSignature,
      signatureCanvas,
      riskSignatureSubmitted,
      isBookingFlow,
      handleVerify,
      handleStartUse,
      handleReturnEquipment,
      resetForm,
      getEquipmentStatusType,
      getEquipmentStatusText,
      getUsageStatusText,
      formatDateTime,
      // 签名方法
      openSignaturePad,
      initSignaturePad,
      startDrawing,
      draw,
      stopDrawing,
      handleTouchStart,
      handleTouchMove,
      handleTouchEnd,
      clearSignature,
      submitSignature
    }
  }
}
</script>

<style scoped>
.mobile-verify-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.container {
  width: 100%;
  max-width: 450px;
}

.card {
  background: white;
  border-radius: 20px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  overflow: hidden;
  animation: slideUp 0.5s ease-out;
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
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 30px 20px;
  text-align: center;
}

.card-header h1 {
  font-size: 24px;
  margin-bottom: 8px;
}

.card-header p {
  font-size: 14px;
  opacity: 0.9;
}

.card-body {
  padding: 30px 20px;
}

.equipment-info {
  margin-bottom: 20px;
}

.equipment-info h3 {
  color: #333;
  margin-bottom: 12px;
  font-size: 18px;
}

.booking-info {
  margin-top: 20px;
  padding: 15px;
  background: #e7f3ff;
  border-radius: 8px;
}

.booking-info h4 {
  margin-bottom: 12px;
  color: #333;
}

.action-buttons {
  margin-top: 20px;
}

.verify-form {
  margin-top: 20px;
}

.high-risk-section {
  margin-top: 20px;
}

.risk-agreement-card {
  background: #fff5f5;
  border: 2px solid #f56565;
  border-radius: 12px;
  padding: 20px;
  margin-bottom: 20px;
}

.risk-agreement-card h3 {
  color: #c53030;
  margin-bottom: 16px;
  font-size: 18px;
  text-align: center;
}

.risk-content {
  margin: 16px 0;
}

.risk-intro {
  color: #2d3748;
  margin: 8px 0;
  font-size: 15px;
}

.safety-notice {
  background: white;
  padding: 16px;
  border-radius: 8px;
  margin: 16px 0;
  border-left: 4px solid #f56565;
}

.safety-notice h4 {
  color: #c53030;
  margin-bottom: 8px;
  font-size: 15px;
}

.safety-notice p {
  color: #4a5568;
  line-height: 1.6;
  margin: 0;
}

.risk-checklist {
  margin: 20px 0;
  padding: 16px;
  background: white;
  border-radius: 8px;
  border: 1px solid #e2e8f0;
}

.risk-checklist .el-checkbox {
  font-size: 15px;
}

.signature-container {
  padding: 10px 0;
}

.signature-pad-wrapper {
  position: relative;
  border: 2px dashed #cbd5e0;
  border-radius: 8px;
  background: white;
  margin-bottom: 20px;
}

.signature-pad {
  display: block;
  width: 100%;
  height: 250px;
  cursor: crosshair;
}

.signature-pad-placeholder {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  color: #a0aec0;
  font-size: 16px;
  pointer-events: none;
}

.signature-actions {
  display: flex;
  gap: 12px;
  justify-content: space-between;
  margin-bottom: 16px;
}

.signature-actions .el-button {
  flex: 1;
}

.signature-info {
  background: #f7fafc;
  padding: 12px;
  border-radius: 6px;
  font-size: 14px;
  color: #4a5568;
}

.signature-info p {
  margin: 4px 0;
}

.signature-success {
  text-align: center;
  padding: 20px;
}
</style>
