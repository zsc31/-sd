<template>
  <el-dialog 
    v-model="visible" 
    title="提前归还设备"
    width="600px"
    @close="handleClose"
  >
    <div class="early-return-form">
      <!-- 设备信息 -->
      <el-card class="equipment-info" shadow="never">
        <h4>设备信息</h4>
        <el-descriptions :column="2" border>
          <el-descriptions-item label="设备名称">
            {{ booking?.equipment_name }}
          </el-descriptions-item>
          <el-descriptions-item label="设备型号">
            {{ booking?.equipment_model }}
          </el-descriptions-item>
          <el-descriptions-item label="预约时间">
            {{ formatDateTime(booking?.start_time) }} - {{ formatDateTime(booking?.end_time) }}
          </el-descriptions-item>
          <el-descriptions-item label="剩余时间">
            {{ getRemainingTime() }}
          </el-descriptions-item>
        </el-descriptions>
      </el-card>

      <!-- 反馈表单 -->
      <el-form 
        ref="feedbackFormRef"
        :model="feedbackForm" 
        :rules="feedbackRules"
        label-width="120px"
        class="feedback-form"
      >
        <h4>使用反馈</h4>
        
        <el-form-item label="设备状态" prop="equipment_condition">
          <el-radio-group v-model="feedbackForm.equipment_condition">
            <el-radio label="GOOD">良好</el-radio>
            <el-radio label="MINOR_ISSUE">轻微问题</el-radio>
            <el-radio label="MAJOR_ISSUE">严重问题</el-radio>
            <el-radio label="BROKEN">损坏</el-radio>
          </el-radio-group>
        </el-form-item>

        <el-form-item label="使用体验" prop="usage_experience">
          <el-radio-group v-model="feedbackForm.usage_experience">
            <el-radio label="VERY_DISSATISFIED">很不满意</el-radio>
            <el-radio label="DISSATISFIED">不满意</el-radio>
            <el-radio label="NEUTRAL">一般</el-radio>
            <el-radio label="SATISFIED">满意</el-radio>
            <el-radio label="VERY_SATISFIED">很满意</el-radio>
          </el-radio-group>
        </el-form-item>

        <el-form-item label="反馈内容" prop="feedback_content">
          <el-input 
            v-model="feedbackForm.feedback_content"
            type="textarea"
            :rows="4"
            placeholder="请详细描述设备使用情况、遇到的问题或建议..."
          />
        </el-form-item>

        <el-form-item label="需要维修">
          <el-switch 
            v-model="feedbackForm.needs_maintenance"
            active-text="是"
            inactive-text="否"
          />
          <div class="form-tip">
            <el-text type="info" size="small">如果设备需要维修，系统将自动创建维修申请并通知管理员</el-text>
          </div>
        </el-form-item>

        <el-form-item 
          v-if="feedbackForm.needs_maintenance"
          label="维修描述" 
          prop="maintenance_description"
        >
          <el-input 
            v-model="feedbackForm.maintenance_description"
            type="textarea"
            :rows="3"
            placeholder="请详细描述需要维修的问题..."
          />
        </el-form-item>

        <el-form-item label="紧急程度" v-if="feedbackForm.needs_maintenance">
          <el-radio-group v-model="feedbackForm.maintenance_priority">
            <el-radio label="LOW">低</el-radio>
            <el-radio label="MEDIUM">中</el-radio>
            <el-radio label="HIGH">高</el-radio>
            <el-radio label="URGENT">紧急</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
    </div>

    <template #footer>
      <el-button @click="handleClose">取消</el-button>
      <el-button 
        type="primary" 
        @click="handleSubmit"
        :loading="submitting"
      >
        确认归还
      </el-button>
    </template>
  </el-dialog>
</template>

<script>
import { ref, reactive, computed, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { formatDateTime } from '@/utils/date'

export default {
  name: 'EarlyReturnDialog',
  props: {
    modelValue: {
      type: Boolean,
      default: false
    },
    booking: {
      type: Object,
      default: null
    }
  },
  emits: ['update:modelValue', 'submit'],
  setup(props, { emit }) {
    const feedbackFormRef = ref()
    const submitting = ref(false)
    
    const feedbackForm = reactive({
      equipment_condition: 'GOOD',
      usage_experience: 'SATISFIED',
      feedback_content: '',
      needs_maintenance: false,
      maintenance_description: '',
      maintenance_priority: 'MEDIUM'
    })
    
    const feedbackRules = {
      equipment_condition: [
        { required: true, message: '请选择设备状态', trigger: 'change' }
      ],
      usage_experience: [
        { required: true, message: '请评价使用体验', trigger: 'change' }
      ],
      feedback_content: [
        { required: true, message: '请填写反馈内容', trigger: 'blur' },
        { min: 10, message: '反馈内容至少10个字符', trigger: 'blur' }
      ],
      maintenance_description: [
        { 
          validator: (rule, value, callback) => {
            if (feedbackForm.needs_maintenance && !value) {
              callback(new Error('请描述需要维修的问题'))
            } else {
              callback()
            }
          }, 
          trigger: 'blur' 
        }
      ]
    }
    
    const visible = computed({
      get: () => props.modelValue,
      set: (value) => emit('update:modelValue', value)
    })
    
    const getRemainingTime = () => {
      if (!props.booking) return ''
      
      const now = new Date()
      const endTime = new Date(props.booking.end_time)
      const diffMs = endTime - now
      
      if (diffMs <= 0) return '已超时'
      
      const diffHours = Math.floor(diffMs / (1000 * 60 * 60))
      const diffMinutes = Math.floor((diffMs % (1000 * 60 * 60)) / (1000 * 60))
      
      return `${diffHours}小时${diffMinutes}分钟`
    }
    
    const resetForm = () => {
      Object.assign(feedbackForm, {
        equipment_condition: 'GOOD',
        usage_experience: 'SATISFIED',
        feedback_content: '',
        needs_maintenance: false,
        maintenance_description: '',
        maintenance_priority: 'MEDIUM'
      })
      feedbackFormRef.value?.clearValidate()
    }
    
    const handleClose = () => {
      visible.value = false
      resetForm()
    }
    
    const handleSubmit = async () => {
      try {
        await feedbackFormRef.value.validate()
        
        await ElMessageBox.confirm(
          '确定要提前归还设备吗？归还后将无法继续使用。',
          '确认归还',
          {
            confirmButtonText: '确定',
            cancelButtonText: '取消',
            type: 'warning'
          }
        )
        
        submitting.value = true
        
        const submitData = {
          booking_id: props.booking.id,
          ...feedbackForm
        }
        
        emit('submit', submitData)
        
      } catch (error) {
        if (error !== 'cancel') {
          console.error('表单验证失败:', error)
        }
      } finally {
        submitting.value = false
      }
    }
    
    // 监听needs_maintenance变化，清空维修相关字段
    watch(() => feedbackForm.needs_maintenance, (newVal) => {
      if (!newVal) {
        feedbackForm.maintenance_description = ''
        feedbackForm.maintenance_priority = 'MEDIUM'
      }
    })
    
    return {
      feedbackFormRef,
      submitting,
      feedbackForm,
      feedbackRules,
      visible,
      formatDateTime,
      getRemainingTime,
      handleClose,
      handleSubmit
    }
  }
}
</script>

<style scoped>
.early-return-form {
  max-height: 60vh;
  overflow-y: auto;
}

.equipment-info {
  margin-bottom: 20px;
}

.equipment-info h4 {
  margin: 0 0 15px 0;
  color: #303133;
  font-weight: 600;
}

.feedback-form h4 {
  margin: 0 0 20px 0;
  color: #303133;
  font-weight: 600;
}

.el-rate {
  height: 20px;
}

:deep(.el-descriptions__label) {
  font-weight: 600;
}

.form-tip {
  margin-top: 5px;
  padding: 8px 12px;
  background-color: #f4f4f5;
  border-radius: 4px;
  border-left: 3px solid #409eff;
}
</style>