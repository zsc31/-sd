<template>
  <div class="qr-batch-generate-page">
    <!-- 页面头部 -->
    <el-card class="header-card">
      <h2>设备二维码批量生成</h2>
      <p>为所有设备生成可打印的二维码标签</p>
    </el-card>

    <!-- 操作区域 -->
    <el-card class="action-card">
      <div class="action-bar">
        <el-button
          type="primary"
          @click="generateAllQR"
          :loading="generating"
          :icon="Refresh"
        >
          {{ generating ? '正在生成...' : '生成所有二维码' }}
        </el-button>
        <el-button
          @click="clearAllQR"
          :disabled="generatedQRs.length === 0"
          type="warning"
        >
          清空
        </el-button>
      </div>

      <div class="progress-info" v-if="generating">
        <el-progress
          :percentage="progressPercentage"
          :status="progressPercentage === 100 ? 'success' : ''"
        />
        <p class="progress-text">
          已生成 {{ generatedCount }} / {{ totalCount }} 个二维码
        </p>
      </div>
    </el-card>

    <!-- 设备列表 -->
    <el-card class="list-card">
      <el-table
        :data="equipmentList"
        v-loading="loading"
        stripe
        style="width: 100%"
      >
        <el-table-column prop="id" label="设备ID" width="80" />
        <el-table-column prop="name" label="设备名称" min-width="150" />
        <el-table-column prop="model" label="型号" width="120" />
        <el-table-column prop="location" label="位置" width="120" />
        <el-table-column label="设备编号" width="120">
          <template #default="{ row }">
            <el-tag>{{ getEquipmentCode(row) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="二维码" width="100">
          <template #default="{ row }">
            <el-button
              size="small"
              @click="showSingleQR(row)"
              :icon="QrCode"
            >
              查看
            </el-button>
          </template>
        </el-table-column>
        <el-table-column label="生成状态" width="120">
          <template #default="{ row }">
            <el-tag
              :type="isGenerated(row.id) ? 'success' : 'info'"
            >
              {{ isGenerated(row.id) ? '已生成' : '未生成' }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 单个二维码预览对话框 -->
    <el-dialog
      v-model="showSingleQRDialog"
      title="设备二维码"
      width="400px"
      @close="closeSingleQR"
    >
      <div class="qr-preview" v-if="currentQREquipment">
        <div ref="qrContainer" class="qr-container"></div>
        <div class="qr-info">
          <p><strong>{{ currentQREquipment.name }}</strong></p>
          <p>设备编号: {{ getEquipmentCode(currentQREquipment) }}</p>
          <p>位置: {{ currentQREquipment.location || '未设置' }}</p>
        </div>
      </div>
      <template #footer>
        <el-button @click="closeSingleQR">关闭</el-button>
        <el-button @click="downloadSingleQR" type="primary">
          下载
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted } from 'vue'
import { useStore } from 'vuex'
import { ElMessage } from 'element-plus'
import QRCode from 'qrcode'
import { Refresh, QrCode } from '@element-plus/icons-vue'

export default {
  name: 'QRBatchGenerate',
  components: {
    Refresh,
    QrCode
  },
  setup() {
    const store = useStore()

    // 响应式数据
    const loading = ref(false)
    const generating = ref(false)
    const showSingleQRDialog = ref(false)
    const currentQREquipment = ref(null)
    const qrContainer = ref(null)

    // 生成的二维码列表
    const generatedQRs = reactive([])
    const progressPercentage = ref(0)
    const generatedCount = ref(0)
    const totalCount = ref(0)

    // 设备列表
    const equipmentList = computed(() => store.getters['equipment/equipmentList'] || [])

    // 生成设备编号
    const getEquipmentCode = (equipment) => {
      return equipment.code || `EQ${String(equipment.id).padStart(3, '0')}`
    }

    // 检查是否已生成
    const isGenerated = (equipmentId) => {
      return generatedQRs.some(qr => qr.equipment.id === equipmentId)
    }

    // 生成单个二维码
    const generateSingleQR = async (equipment) => {
      const equipmentCode = getEquipmentCode(equipment)

      try {
        // 生成SVG二维码
        const svgString = await QRCode.toString(equipmentCode, {
          type: 'svg',
          width: 200,
          margin: 2,
          color: {
            dark: '#000000',
            light: '#FFFFFF'
          }
        })

        return {
          equipment,
          svg: svgString,
          code: equipmentCode
        }
      } catch (error) {
        console.error(`生成设备 ${equipment.name} 二维码失败:`, error)
        return null
      }
    }

    // 批量生成所有二维码
    const generateAllQR = async () => {
      if (generating.value) return

      generating.value = true
      progressPercentage.value = 0
      generatedCount.value = 0
      totalCount.value = equipmentList.value.length
      generatedQRs.splice(0, generatedQRs.length) // 清空现有二维码

      try {
        for (let i = 0; i < equipmentList.value.length; i++) {
          const equipment = equipmentList.value[i]
          const qrData = await generateSingleQR(equipment)

          if (qrData) {
            generatedQRs.push(qrData)
          }

          generatedCount.value++
          progressPercentage.value = Math.round((generatedCount.value / totalCount.value) * 100)

          // 添加延迟避免界面卡顿
          await new Promise(resolve => setTimeout(resolve, 50))
        }

        ElMessage.success(`成功生成 ${generatedQRs.length} 个二维码`)
      } catch (error) {
        console.error('批量生成二维码失败:', error)
        ElMessage.error('批量生成二维码失败')
      } finally {
        generating.value = false
      }
    }

    // 下载单个二维码
    const downloadSingleQR = () => {
      if (!currentQREquipment.value) return

      const equipmentCode = getEquipmentCode(currentQREquipment.value)
      const equipmentName = currentQREquipment.value.name

      // 创建一个临时的canvas来导出二维码
      const canvas = document.createElement('canvas')
      QRCode.toCanvas(canvas, equipmentCode, { width: 300 }, (error) => {
        if (error) {
          ElMessage.error('生成二维码失败')
          return
        }

        // 下载图片
        const link = document.createElement('a')
        link.download = `${equipmentName}-二维码.png`
        link.href = canvas.toDataURL('image/png')
        link.click()

        ElMessage.success('二维码下载成功')
      })
    }

    // 显示单个二维码
    const showSingleQR = async (equipment) => {
      currentQREquipment.value = equipment
      showSingleQRDialog.value = true

      // 延迟渲染以确保DOM更新
      setTimeout(() => {
        if (qrContainer.value) {
          qrContainer.value.innerHTML = ''
          const equipmentCode = getEquipmentCode(equipment)
          QRCode.toCanvas(equipmentCode, { width: 200 }, (error, canvas) => {
            if (!error && canvas) {
              qrContainer.value.appendChild(canvas)
            }
          })
        }
      }, 100)
    }

    // 关闭单个二维码对话框
    const closeSingleQR = () => {
      showSingleQRDialog.value = false
      currentQREquipment.value = null
      if (qrContainer.value) {
        qrContainer.value.innerHTML = ''
      }
    }

    // 清空所有二维码
    const clearAllQR = () => {
      generatedQRs.splice(0, generatedQRs.length)
      progressPercentage.value = 0
      generatedCount.value = 0
      totalCount.value = 0
      ElMessage.success('已清空所有二维码')
    }

    // 生命周期
    onMounted(() => {
      loading.value = true
      store.dispatch('equipment/fetchEquipmentList')
        .finally(() => {
          loading.value = false
        })
    })

    return {
      loading,
      generating,
      showSingleQRDialog,
      currentQREquipment,
      qrContainer,
      equipmentList,
      generatedQRs,
      progressPercentage,
      generatedCount,
      totalCount,
      getEquipmentCode,
      isGenerated,
      generateAllQR,
      downloadSingleQR,
      showSingleQR,
      closeSingleQR,
      clearAllQR
    }
  }
}
</script>

<style scoped>
.qr-batch-generate-page {
  padding: 20px;
}

.header-card {
  margin-bottom: 20px;
  text-align: center;
}

.action-card {
  margin-bottom: 20px;
}

.action-bar {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
}

.progress-info {
  margin-top: 20px;
}

.progress-text {
  text-align: center;
  margin-top: 10px;
  color: #666;
}

.list-card {
  min-height: 400px;
}

.qr-preview {
  text-align: center;
}

.qr-container {
  display: flex;
  justify-content: center;
  margin: 20px 0;
}

.qr-info {
  margin-top: 20px;
  text-align: center;
}

.qr-info p {
  margin: 5px 0;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .action-bar {
    flex-direction: column;
  }

  .action-bar .el-button {
    width: 100%;
  }
}
</style>
