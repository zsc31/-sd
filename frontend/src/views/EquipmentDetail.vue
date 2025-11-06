<template>
  <div class="equipment-detail-page">
    <div class="page-header">
      <el-button @click="goBack" type="default">
        <el-icon><ArrowLeft /></el-icon>
        返回
      </el-button>
      <h2>设备详情</h2>
    </div>

    <el-card v-loading="loading" class="detail-card">
      <div v-if="equipment" class="equipment-info">
        <div class="info-section">
          <h3>基本信息</h3>
          <el-descriptions :column="2" border>
            <el-descriptions-item label="设备名称">{{ equipment.name }}</el-descriptions-item>
            <el-descriptions-item label="设备型号">{{ equipment.model }}</el-descriptions-item>
            <el-descriptions-item label="设备分类">{{ equipment.category?.name || '未分类' }}</el-descriptions-item>
            <el-descriptions-item label="所属实验室">{{ equipment.laboratory?.name || '未指定' }}</el-descriptions-item>
            <el-descriptions-item label="设备位置">{{ equipment.location }}</el-descriptions-item>
            <el-descriptions-item label="设备状态">
              <el-tag :type="getStatusType(equipment.status)" size="small">
                {{ getStatusText(equipment.status) }}
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="设备价格">¥{{ equipment.price?.toLocaleString() || '未知' }}</el-descriptions-item>
            <el-descriptions-item label="购买日期">{{ equipment.purchase_date }}</el-descriptions-item>
          </el-descriptions>
        </div>

        <div class="info-section" v-if="equipment.description">
          <h3>设备描述</h3>
          <p class="description">{{ equipment.description }}</p>
        </div>

        <div class="action-section">
          <el-button 
            type="primary" 
            size="large"
            @click="bookEquipment"
            :disabled="equipment.status !== 'AVAILABLE'"
          >
            预约设备
          </el-button>
          <el-button 
            type="success" 
            size="large"
            @click="editEquipment"
            v-if="canManageEquipment"
          >
            编辑设备
          </el-button>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useStore } from 'vuex'
import { ElMessage } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'

export default {
  name: 'EquipmentDetail',
  components: {
    ArrowLeft
  },
  setup() {
    const route = useRoute()
    const router = useRouter()
    const store = useStore()
    
    const equipment = ref(null)
    const loading = ref(false)
    
    const userRole = computed(() => store.getters['user/userInfo']?.role)
    const canManageEquipment = computed(() => {
      return ['SYS_ADMIN', 'LAB_ADMIN', 'ADMIN'].includes(userRole.value)
    })
    
    const getStatusType = (status) => {
      const statusMap = {
        'AVAILABLE': 'success',
        'OCCUPIED': 'warning',
        'MAINTENANCE': 'warning',
        'DISABLED': 'info'
      }
      return statusMap[status] || 'info'
    }
    
    const getStatusText = (status) => {
      const statusMap = {
        'AVAILABLE': '可用',
        'OCCUPIED': '使用中',
        'MAINTENANCE': '维修中',
        'DISABLED': '已禁用'
      }
      return statusMap[status] || '未知'
    }
    
    const fetchEquipmentDetail = async () => {
      loading.value = true
      try {
        const response = await store.dispatch('equipment/fetchEquipmentDetail', route.params.id)
        equipment.value = response
      } catch (error) {
        if (error.response?.status === 403) {
          ElMessage.error('权限不足，无法查看设备详情')
        } else if (error.response?.status === 404) {
          ElMessage.error('设备不存在')
        } else {
          ElMessage.error('获取设备详情失败')
        }
        router.push('/equipment')
      } finally {
        loading.value = false
      }
    }
    
    const goBack = () => {
      router.push('/equipment')
    }
    
    const bookEquipment = () => {
      router.push(`/booking/create?equipment=${equipment.value.id}`)
    }
    
    const editEquipment = () => {
      router.push(`/equipment?edit=${equipment.value.id}`)
    }
    
    onMounted(() => {
      fetchEquipmentDetail()
    })
    
    return {
      equipment,
      loading,
      canManageEquipment,
      getStatusType,
      getStatusText,
      goBack,
      bookEquipment,
      editEquipment
    }
  }
}
</script>

<style scoped>
.equipment-detail-page {
  padding: 20px;
}

.page-header {
  display: flex;
  align-items: center;
  gap: 20px;
  margin-bottom: 20px;
}

.page-header h2 {
  margin: 0;
  color: #303133;
}

.detail-card {
  margin-bottom: 20px;
}

.equipment-info {
  max-width: 800px;
}

.info-section {
  margin-bottom: 30px;
}

.info-section h3 {
  margin-bottom: 15px;
  color: #303133;
  font-size: 18px;
}

.description {
  line-height: 1.6;
  color: #606266;
  background: #f5f7fa;
  padding: 15px;
  border-radius: 4px;
  margin: 0;
}

.action-section {
  display: flex;
  gap: 15px;
  padding-top: 20px;
  border-top: 1px solid #ebeef5;
}
</style>