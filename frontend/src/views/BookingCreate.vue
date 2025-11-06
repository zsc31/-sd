<template>
  <div class="booking-create">
    <div class="page-header">
      <h2>新建预约</h2>
      <el-button @click="$router.go(-1)">
        <el-icon><ArrowLeft /></el-icon>
        返回
      </el-button>
    </div>

    <el-card>
      <el-form 
        ref="bookingFormRef"
        :model="bookingForm" 
        :rules="formRules"
        label-width="120px"
        @submit.prevent="handleSubmit"
      >
        <!-- 设备选择 -->
        <el-form-item label="选择设备" prop="equipment_id">
          <el-select 
            v-model="bookingForm.equipment_id"
            placeholder="请选择设备"
            filterable
            @change="handleEquipmentChange"
            style="width: 100%"
          >
            <el-option
              v-for="equipment in equipmentList"
              :key="equipment.id"
              :label="`${equipment.name} - ${equipment.laboratory?.name || '未分配'}`"
              :value="equipment.id"
              :disabled="equipment.status !== 'AVAILABLE'"
            >
              <span>{{ equipment.name }}</span>
              <span style="float: right; color: #8492a6; font-size: 13px">
                {{ getEquipmentStatusText(equipment.status) }}
              </span>
            </el-option>
          </el-select>
        </el-form-item>

        <!-- 项目名称 -->
        <el-form-item label="项目名称" prop="project_name">
          <el-input 
            v-model="bookingForm.project_name"
            placeholder="请输入项目名称"
            maxlength="100"
            show-word-limit
          />
        </el-form-item>

        <!-- 预约时间 -->
        <el-form-item label="预约时间" prop="timeRange">
          <el-date-picker
            v-model="bookingForm.timeRange"
            type="datetimerange"
            range-separator="至"
            start-placeholder="开始时间"
            end-placeholder="结束时间"
            format="YYYY-MM-DD HH:mm"
            value-format="YYYY-MM-DD HH:mm:ss"
            :disabled-date="disabledDate"
            :disabled-hours="disabledHours"
            :disabled-minutes="disabledMinutes"
            style="width: 100%"
          />
        </el-form-item>

        <!-- 使用目的 -->
        <el-form-item label="使用目的" prop="purpose">
          <el-input 
            v-model="bookingForm.purpose"
            type="textarea"
            :rows="3"
            placeholder="请详细描述设备使用目的和实验内容"
            maxlength="500"
            show-word-limit
          />
        </el-form-item>

        <!-- 指导教师 -->
        <el-form-item label="指导教师" prop="supervisor_name">
          <el-input 
            v-model="bookingForm.supervisor_name"
            placeholder="请输入指导教师姓名"
            maxlength="50"
            show-word-limit
            clearable
          />
        </el-form-item>

        <!-- 特殊要求 -->
        <el-form-item label="特殊要求">
          <el-input 
            v-model="bookingForm.special_requirements"
            type="textarea"
            :rows="2"
            placeholder="如有特殊要求请说明（可选）"
            maxlength="200"
            show-word-limit
          />
        </el-form-item>

        <!-- 高风险设备提示 -->
        <el-form-item v-if="selectedEquipment?.category?.is_high_risk">
          <el-alert
            title="高风险设备提示"
            type="warning"
            :description="`该设备为高风险设备，预约成功后需要签署风险同意书才能继续审批流程。`"
            show-icon
            :closable="false"
          />
        </el-form-item>

        <!-- 提交按钮 -->
        <el-form-item>
          <el-button 
            type="primary" 
            @click="handleSubmit"
            :loading="submitting"
            size="large"
          >
            提交预约申请
          </el-button>
          <el-button @click="handleReset" size="large">
            重置
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useStore } from 'vuex'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'

export default {
  name: 'BookingCreate',
  components: {
    ArrowLeft
  },
  setup() {
    const router = useRouter()
    const route = useRoute()
    const store = useStore()
    
    // 检查用户认证状态
    if (!store.state.user?.isAuthenticated) {
      console.log('用户未认证，重定向到登录页面')
      ElMessage.warning('请先登录')
      router.push('/login')
      return
    }
    
    const bookingFormRef = ref(null)
    const submitting = ref(false)
    const equipmentList = ref([])
    
    const bookingForm = reactive({
      equipment_id: null,
      project_name: '',
      timeRange: null,
      purpose: '',
      supervisor_name: '',
      special_requirements: ''
    })
    
    const formRules = {
      equipment_id: [
        { required: true, message: '请选择设备', trigger: 'change' }
      ],
      project_name: [
        { required: true, message: '请输入项目名称', trigger: 'blur' },
        { min: 2, max: 100, message: '项目名称长度在2-100个字符', trigger: 'blur' }
      ],
      timeRange: [
        { required: true, message: '请选择预约时间', trigger: 'change' }
      ],
      purpose: [
        { required: true, message: '请输入使用目的', trigger: 'blur' },
        { min: 10, max: 500, message: '使用目的长度在10-500个字符', trigger: 'blur' }
      ],
      supervisor_name: [
        { required: true, message: '请输入指导教师姓名', trigger: 'blur' },
        { min: 2, max: 50, message: '指导教师姓名长度在2-50个字符', trigger: 'blur' }
      ]
    }
    
    const selectedEquipment = computed(() => {
      if (!Array.isArray(equipmentList.value)) return null
      return equipmentList.value.find(eq => eq.id === bookingForm.equipment_id)
    })
    
    // 禁用过去的日期
    const disabledDate = (time) => {
      return time.getTime() < Date.now() - 8.64e7 // 禁用昨天之前的日期
    }
    
    // 允许全天24小时预约
    const disabledHours = () => {
      return [] // 不禁用任何小时，允许全天24小时预约
    }
    
    const disabledMinutes = (hour) => {
      // 允许选择每个分钟
      return [] // 不禁用任何分钟，允许选择0-59分钟
    }
    
    const getEquipmentStatusText = (status) => {
      const texts = {
        'AVAILABLE': '可用',
        'OCCUPIED': '使用中',
        'MAINTENANCE': '维护中',
        'OFFLINE': '离线'
      }
      return texts[status] || status
    }
    
    const loadEquipmentList = async () => {
      try {
        const response = await store.dispatch('equipment/fetchEquipmentList')
        equipmentList.value = response || []
        
        // 如果URL中有设备ID参数，自动选择
        const equipmentId = route.query.equipment
        if (equipmentId) {
          bookingForm.equipment_id = parseInt(equipmentId)
        }
      } catch (error) {
        ElMessage.error('加载设备列表失败')
      }
    }
    

    
    const handleEquipmentChange = (equipmentId) => {
      if (!Array.isArray(equipmentList.value)) return
      const equipment = equipmentList.value.find(eq => eq.id === equipmentId)
      if (equipment && equipment.status !== 'AVAILABLE') {
        ElMessage.warning('所选设备当前不可用')
      }
    }
    
    const handleSubmit = async () => {
      try {
        await bookingFormRef.value.validate()
        
        if (!bookingForm.timeRange || bookingForm.timeRange.length !== 2) {
          ElMessage.error('请选择有效的预约时间')
          return
        }
        
        const [startTime, endTime] = bookingForm.timeRange
        const duration = (new Date(endTime) - new Date(startTime)) / (1000 * 60 * 60)
        
        if (duration < 0.5) {
          ElMessage.error('预约时长不能少于30分钟')
          return
        }
        
        if (duration > 8) {
          ElMessage.error('单次预约时长不能超过8小时')
          return
        }
        
        submitting.value = true
        
        const bookingData = {
          equipment: bookingForm.equipment_id,  // 后端期望的字段名是equipment
          project_name: bookingForm.project_name,
          start_time: startTime,
          end_time: endTime,
          project_description: bookingForm.purpose,  // 后端期望的字段名是project_description
          supervisor_name: bookingForm.supervisor_name.trim(),
          special_requirements: bookingForm.special_requirements || ''
        }
        
        // 详细调试信息
        console.log('=== 预约数据提交调试信息 ===')
        console.log('原始表单数据:', bookingForm)
        console.log('处理后的预约数据:', bookingData)
        console.log('开始时间:', startTime)
        console.log('结束时间:', endTime)
        console.log('时长(小时):', duration)
        console.log('选中的设备:', selectedEquipment.value)
        console.log('Store状态:', store.state)
        console.log('User状态:', store.state.user)
        console.log('用户信息:', store.state.user?.userInfo)
        console.log('认证状态:', store.state.user?.isAuthenticated)
        
        const result = await store.dispatch('booking/createBooking', bookingData)
        
        // 检查是否为高风险设备，需要签署风险同意书
        if (selectedEquipment.value?.category?.is_high_risk) {
          ElMessage.success('预约申请提交成功，请签署风险同意书')
          // 跳转到风险同意书签署页面
          router.push(`/booking/risk-agreement/${result.id}`)
        } else {
          ElMessage.success('预约申请提交成功')
          router.push('/booking')
        }
        
      } catch (error) {
        console.error('=== 预约提交错误详情 ===')
        console.error('完整错误对象:', error)
        console.error('错误响应:', error.response)
        console.error('错误响应数据:', error.response?.data)
        console.error('错误状态码:', error.response?.status)
        console.error('错误消息:', error.message)
        
        if (error.response?.data?.message) {
          ElMessage.error(error.response.data.message)
        } else if (error.response?.data) {
          // 显示详细的验证错误
          const errorData = error.response.data
          if (typeof errorData === 'object') {
            const errorMessages = []
            for (const [field, messages] of Object.entries(errorData)) {
              if (Array.isArray(messages)) {
                errorMessages.push(`${field}: ${messages.join(', ')}`)
              } else {
                errorMessages.push(`${field}: ${messages}`)
              }
            }
            ElMessage.error(`提交失败: ${errorMessages.join('; ')}`)
          } else {
            ElMessage.error(`提交失败: ${errorData}`)
          }
        } else {
          ElMessage.error('提交预约申请失败')
        }
      } finally {
        submitting.value = false
      }
    }
    
    const handleReset = async () => {
      try {
        await ElMessageBox.confirm('确定要重置表单吗？', '确认重置', {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        })
        
        bookingFormRef.value.resetFields()
        bookingForm.equipment_id = null
        bookingForm.project_name = ''
        bookingForm.timeRange = null
        bookingForm.purpose = ''
        bookingForm.supervisor_name = ''
        bookingForm.special_requirements = ''
      } catch {
        // 用户取消重置
      }
    }
    
    onMounted(() => {
      loadEquipmentList()
    })
    
    return {
      bookingFormRef,
      submitting,
      equipmentList,
      bookingForm,
      formRules,
      selectedEquipment,
      disabledDate,
      disabledHours,
      disabledMinutes,
      getEquipmentStatusText,
      handleEquipmentChange,
      handleSubmit,
      handleReset
    }
  }
}
</script>

<style scoped>
.booking-create {
  padding: 20px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.page-header h2 {
  margin: 0;
  color: #303133;
}

.el-form {
  max-width: 800px;
}

.el-form-item {
  margin-bottom: 24px;
}

.el-button {
  margin-right: 10px;
}
</style>