<template>
  <div class="qr-scan-page">
    <!-- 页面头部 -->
    <el-card class="header-card">
      <h2>设备扫码使用</h2>
      <p>扫描设备上的二维码开始使用或归还设备</p>
    </el-card>

    <!-- 扫码区域 -->
    <el-card class="scan-card">
      <div class="scanner-container">
        <div id="qr-reader" class="qr-reader"></div>

        <!-- 扫码控制按钮 -->
        <div class="scan-controls">
          <el-button
            type="primary"
            @click="toggleScanner"
            :icon="isScanning ? VideoPause : VideoCamera"
            size="large"
          >
            {{ isScanning ? '停止扫码' : '开始扫码' }}
          </el-button>
          <el-button
            @click="switchCamera"
            :disabled="!isScanning"
            :icon="Refresh"
            size="large"
          >
            切换摄像头
          </el-button>
        </div>

        <!-- 手动输入 -->
        <div class="manual-input">
          <el-input
            v-model="manualCode"
            placeholder="或手动输入完整的二维码内容（如：equipment:39:uuid）"
            size="large"
            @keyup.enter="handleManualInput"
          >
            <template #append>
              <el-button @click="handleManualInput">验证</el-button>
            </template>
          </el-input>
        </div>
      </div>
    </el-card>

    <!-- 扫码结果 -->
    <el-card v-if="scanResult" class="result-card">
      <div class="result-header">
        <el-icon
          :class="scanResult.valid ? 'success-icon' : 'error-icon'"
          :size="60"
        >
          <Check v-if="scanResult.valid" />
          <Close v-else />
        </el-icon>
        <h3>{{ scanResult.valid ? '验证成功' : '验证失败' }}</h3>
        <p class="result-message">{{ scanResult.message }}</p>
      </div>

      <!-- 设备信息 -->
      <div v-if="scanResult.valid" class="equipment-info">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="设备名称">
            {{ scanResult.equipment.name }}
          </el-descriptions-item>
          <el-descriptions-item label="设备编号">
            {{ scanResult.equipment.code }}
          </el-descriptions-item>
          <el-descriptions-item label="位置">
            {{ scanResult.equipment.location }}
          </el-descriptions-item>
          <el-descriptions-item label="设备状态">
            <el-tag :type="getEquipmentStatusType(scanResult.equipment.status)">
              {{ getEquipmentStatusText(scanResult.equipment.status) }}
            </el-tag>
          </el-descriptions-item>
        </el-descriptions>

        <!-- 用户预约信息 -->
        <div v-if="scanResult.user_booking" class="booking-info">
          <h4>您的预约信息</h4>
          <el-descriptions :column="2" border>
            <el-descriptions-item label="预约时间">
              {{ formatDateTime(scanResult.user_booking.start_time) }}
            </el-descriptions-item>
            <el-descriptions-item label="结束时间">
              {{ formatDateTime(scanResult.user_booking.end_time) }}
            </el-descriptions-item>
            <el-descriptions-item label="预约状态">
              <el-tag :type="getBookingStatusType(scanResult.user_booking.status)">
                {{ getBookingStatusText(scanResult.user_booking.status) }}
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="预约编号">
              {{ scanResult.user_booking.booking_code }}
            </el-descriptions-item>
          </el-descriptions>
        </div>

        <div v-else class="no-booking">
          <el-empty description="您暂无该设备的预约记录" />
        </div>

        <!-- 操作按钮 -->
        <div class="action-buttons">
          <el-button
            v-if="scanResult.user_booking?.can_start"
            type="primary"
            size="large"
            @click="handleStartUse"
            :loading="actionLoading"
            :icon="VideoPlay"
          >
            开始使用
          </el-button>

          <el-button
            v-if="scanResult.user_booking?.can_return"
            type="success"
            size="large"
            @click="handleReturnEquipment"
            :loading="actionLoading"
            :icon="Check"
          >
            归还设备
          </el-button>

          <el-button
            @click="resetScan"
            :icon="RefreshLeft"
          >
            重新扫码
          </el-button>

          <el-button
            v-if="!scanResult.user_booking"
            type="primary"
            @click="$router.push('/booking/create')"
            :icon="Plus"
          >
            预约该设备
          </el-button>
        </div>
      </div>
    </el-card>

    <!-- 开始使用确认对话框 -->
    <el-dialog
      v-model="showStartDialog"
      title="确认开始使用"
      width="500px"
    >
      <el-alert
        title="请确认您将开始使用该设备"
        type="info"
        :closable="false"
        style="margin-bottom: 20px;"
      />
      <div class="confirm-content">
        <p><strong>设备：</strong>{{ scanResult?.equipment?.name }}</p>
        <p><strong>预约时间：</strong>{{ formatDateTime(scanResult?.user_booking?.start_time) }}</p>
        <p><strong>预约编号：</strong>{{ scanResult?.user_booking?.booking_code }}</p>
      </div>
      <template #footer>
        <el-button @click="showStartDialog = false">取消</el-button>
        <el-button
          type="primary"
          @click="confirmStartUse"
          :loading="actionLoading"
        >
          确认开始
        </el-button>
      </template>
    </el-dialog>

    <!-- 归还设备对话框（复用现有组件） -->
    <EarlyReturnDialog
      v-model="showReturnDialog"
      :booking="scanResult?.user_booking"
      @submit="handleSubmitReturn"
    />
  </div>
</template>

<script>
import { ref, reactive, onMounted, onUnmounted } from 'vue'
import { useStore } from 'vuex'
import { ElMessage } from 'element-plus'
import { Html5Qrcode } from 'html5-qrcode'
import {
  Check,
  Close,
  VideoPlay,
  RefreshLeft,
  VideoCamera,
  VideoPause,
  Refresh,
  Plus
} from '@element-plus/icons-vue'
import { formatDateTime } from '@/utils/date'
import api from '@/utils/api'

export default {
  name: 'QRScan',
  components: {
    Check,
    Close,
    VideoPlay,
    RefreshLeft,
    VideoCamera,
    VideoPause,
    Refresh,
    Plus,
    EarlyReturnDialog: () => import('@/components/EarlyReturnDialog.vue')
  },
  setup() {
    const store = useStore()

    // 响应式数据
    const isScanning = ref(false)
    const scanResult = ref(null)
    const manualCode = ref('')
    const actionLoading = ref(false)
    const showStartDialog = ref(false)
    const showReturnDialog = ref(false)
    const scanner = ref(null)
    const cameras = ref([])
    const currentCameraIndex = ref(0)

    // 初始化扫码器
    const initScanner = async () => {
      try {
        scanner.value = new Html5Qrcode("qr-reader")
        const devices = await Html5Qrcode.getCameras()
        cameras.value = devices
        if (devices.length > 0) {
          currentCameraIndex.value = 0
        }
      } catch (error) {
        console.error('扫码器初始化失败:', error)
        ElMessage.error('扫码器初始化失败，请检查摄像头权限')
      }
    }

    // 开始扫码
    const startScanning = async () => {
      if (isScanning.value || cameras.value.length === 0) return

      try {
        await scanner.value.start(
          cameras.value[currentCameraIndex.value].id,
          {
            fps: 10,
            qrbox: { width: 250, height: 250 }
          },
          onScanSuccess,
          onScanError
        )
        isScanning.value = true
        ElMessage.success('扫码已启动，请将二维码对准扫描框')
      } catch (error) {
        console.error('启动扫码失败:', error)
        ElMessage.error('启动扫码失败')
      }
    }

    // 扫码成功回调
    const onScanSuccess = async (decodedText) => {
      try {
        // 停止扫码
        await stopScanning()

        // 直接使用完整的二维码内容（包含equipment:前缀）
        const qrData = decodedText.trim()

        // 验证用户预约
        await verifyUserBooking(qrData)

      } catch (error) {
        console.error('扫码验证失败:', error)
        ElMessage.error('扫码验证失败')
      }
    }

    // 扫码错误回调（静默处理）
    const onScanError = (error) => {
      // 静默处理，避免控制台刷屏
    }

    // 停止扫码
    const stopScanning = async () => {
      if (scanner.value && isScanning.value) {
        try {
          await scanner.value.stop()
          isScanning.value = false
        } catch (error) {
          console.error('停止扫码失败:', error)
        }
      }
    }

    // 切换摄像头
    const switchCamera = async () => {
      if (!isScanning.value) return

      await stopScanning()
      currentCameraIndex.value = (currentCameraIndex.value + 1) % cameras.value.length
      await startScanning()
      ElMessage.success(`已切换到摄像头 ${currentCameraIndex.value + 1}`)
    }

    // 切换扫码状态
    const toggleScanner = async () => {
      if (isScanning.value) {
        await stopScanning()
      } else {
        await startScanning()
      }
    }

    // 手动输入验证
    const handleManualInput = async () => {
      if (!manualCode.value) return

      await verifyUserBooking(manualCode.value.trim())
    }

    // 验证用户预约
    const verifyUserBooking = async (qrData) => {
      try {
        actionLoading.value = true
        const userInfo = store.getters['user/userInfo']

        // 调用后端API验证预约
        const response = await api.post('/equipment/scan/verify/', {
          qr_data: qrData
        }, {
          headers: { 'Authorization': `Bearer ${userInfo.token}` }
        })

        const data = response.data

        scanResult.value = {
          valid: data.success,
          message: data.success ? '设备验证成功' : '验证失败',
          equipment: data.equipment,
          user_booking: data.booking,
          can_start_use: data.can_start_use,
          can_return: data.can_return,
          available_actions: data.can_start_use ? ['START_USE'] : (data.can_return ? ['RETURN'] : [])
        }

        actionLoading.value = false

      } catch (error) {
        console.error('验证失败:', error)
        const message = error.response?.data?.error || '验证失败，请检查二维码'
        scanResult.value = {
          valid: false,
          message: message
        }
        actionLoading.value = false
      }
    }

    // 开始使用设备
    const handleStartUse = () => {
      showStartDialog.value = true
    }

    const confirmStartUse = async () => {
      try {
        actionLoading.value = true
        const userInfo = store.getters['user/userInfo']

        // 调用开始使用API
        await api.post('/equipment/scan/start-use/', {
          qr_data: scanResult.value.equipment.id ? `equipment:${scanResult.value.equipment.id}:${scanResult.value.equipment.qr_code || ''}` : ''
        }, {
          headers: { 'Authorization': `Bearer ${userInfo.token}` }
        })

        ElMessage.success('已开始使用设备')
        showStartDialog.value = false
        resetScan()

      } catch (error) {
        const msg = error.response?.data?.error || '开始使用失败'
        ElMessage.error(msg)
      } finally {
        actionLoading.value = false
      }
    }

    // 归还设备
    const handleReturnEquipment = () => {
      showReturnDialog.value = true
    }

    const handleSubmitReturn = async (feedbackData) => {
      try {
        actionLoading.value = true
        const userInfo = store.getters['user/userInfo']

        // 调用归还API
        await api.post('/equipment/scan/return/', {
          qr_data: scanResult.value.equipment.id ? `equipment:${scanResult.value.equipment.id}:${scanResult.value.equipment.qr_code || ''}` : '',
          usage_notes: feedbackData.notes || ''
        }, {
          headers: { 'Authorization': `Bearer ${userInfo.token}` }
        })

        ElMessage.success('设备归还成功')
        showReturnDialog.value = false
        resetScan()

      } catch (error) {
        const msg = error.response?.data?.error || '设备归还失败'
        ElMessage.error(msg)
      } finally {
        actionLoading.value = false
      }
    }

    // 重置扫码
    const resetScan = () => {
      scanResult.value = null
      manualCode.value = ''
      if (!isScanning.value && cameras.value.length > 0) {
        startScanning()
      }
    }

    // 状态类型获取
    const getBookingStatusType = (status) => {
      const typeMap = {
        'APPROVED': 'success',
        'PENDING': 'warning',
        'IN_USE': 'primary',
        'COMPLETED': 'info'
      }
      return typeMap[status] || ''
    }

    const getBookingStatusText = (status) => {
      const textMap = {
        'APPROVED': '已通过',
        'PENDING': '待审批',
        'IN_USE': '使用中',
        'COMPLETED': '已完成'
      }
      return textMap[status] || status
    }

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

    // 生命周期
    onMounted(() => {
      initScanner()
    })

    onUnmounted(() => {
      stopScanning()
      if (scanner.value) {
        scanner.value.clear()
      }
    })

    return {
      isScanning,
      scanResult,
      manualCode,
      actionLoading,
      showStartDialog,
      showReturnDialog,
      toggleScanner,
      switchCamera,
      handleManualInput,
      handleStartUse,
      confirmStartUse,
      handleReturnEquipment,
      handleSubmitReturn,
      resetScan,
      getBookingStatusType,
      getBookingStatusText,
      getEquipmentStatusType,
      getEquipmentStatusText,
      formatDateTime
    }
  }
}
</script>

<style scoped>
.qr-scan-page {
  padding: 20px;
}

.header-card {
  margin-bottom: 20px;
  text-align: center;
}

.scan-card {
  margin-bottom: 20px;
}

.scanner-container {
  padding: 20px;
  text-align: center;
}

.qr-reader {
  width: 100%;
  max-width: 400px;
  margin: 0 auto 20px;
  border: 2px solid #409eff;
  border-radius: 8px;
}

.scan-controls {
  display: flex;
  justify-content: center;
  gap: 10px;
  margin-bottom: 20px;
  flex-wrap: wrap;
}

.manual-input {
  max-width: 400px;
  margin: 0 auto;
}

.result-card {
  max-width: 800px;
  margin: 0 auto;
}

.result-header {
  text-align: center;
  padding: 20px;
}

.success-icon {
  color: #67c23a;
}

.error-icon {
  color: #f56c6c;
}

.result-message {
  color: #909399;
  margin-top: 10px;
}

.equipment-info {
  margin-top: 30px;
}

.booking-info {
  margin-top: 30px;
}

.booking-info h4 {
  margin-bottom: 15px;
  color: #303133;
}

.no-booking {
  margin: 30px 0;
}

.action-buttons {
  margin-top: 30px;
  display: flex;
  justify-content: center;
  gap: 10px;
  flex-wrap: wrap;
}

.confirm-content {
  text-align: left;
}

.confirm-content p {
  margin: 10px 0;
  font-size: 14px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .scan-controls {
    flex-direction: column;
    align-items: center;
  }

  .scan-controls .el-button {
    width: 100%;
    max-width: 300px;
  }

  .action-buttons {
    flex-direction: column;
    align-items: center;
  }

  .action-buttons .el-button {
    width: 100%;
    max-width: 300px;
  }
}
</style>
