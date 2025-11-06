<template>
  <div class="feedback-container">
    <div class="header">
      <h2>实验室反馈</h2>
      <el-button type="primary" @click="showCreateDialog = true">提交反馈</el-button>
    </div>

    <!-- 筛选器 -->
    <div class="filters">
      <el-select v-model="laboratoryFilter" placeholder="选择实验室" style="width: 200px; margin-right: 16px" @change="loadFeedbacks">
        <el-option label="全部实验室" value="" />
        <el-option
          v-for="lab in laboratories"
          :key="lab.id"
          :label="lab.name"
          :value="lab.id"
        />
      </el-select>
      <el-select v-model="ratingFilter" placeholder="满意度筛选" style="width: 150px; margin-right: 16px" @change="loadFeedbacks">
        <el-option label="全部评分" value="" />
        <el-option label="非常满意" value="5" />
        <el-option label="满意" value="4" />
        <el-option label="一般" value="3" />
        <el-option label="不满意" value="2" />
        <el-option label="非常不满意" value="1" />
      </el-select>
      <el-checkbox v-model="maintenanceFilter" @change="loadFeedbacks">仅显示需要维护的</el-checkbox>
    </div>

    <!-- 反馈列表 -->
    <el-table :data="feedbacks" v-loading="loading" stripe>
      <el-table-column prop="laboratory_name" label="实验室" width="150" />
      <el-table-column prop="user_name" label="反馈人" width="120" />
      <el-table-column label="预约信息" width="200">
        <template #default="{ row }">
          <div>
            <div>编号: {{ row.booking_info.booking_id }}</div>
            <div>时间: {{ formatDate(row.booking_info.start_time) }}</div>
            <div>人数: {{ row.booking_info.participant_count }}人</div>
          </div>
        </template>
      </el-table-column>
      <el-table-column label="评分" width="300">
        <template #default="{ row }">
          <div class="ratings">
            <div><span>环境:</span> <el-rate v-model="row.environment_rating" disabled size="small" /></div>
            <div><span>设备:</span> <el-rate v-model="row.equipment_availability" disabled size="small" /></div>
            <div><span>清洁:</span> <el-rate v-model="row.cleanliness_rating" disabled size="small" /></div>
            <div><span>安全:</span> <el-rate v-model="row.safety_rating" disabled size="small" /></div>
            <div><span>总体:</span> <el-rate v-model="row.overall_satisfaction" disabled size="small" /></div>
          </div>
        </template>
      </el-table-column>
      <el-table-column prop="feedback_content" label="反馈内容" min-width="200">
        <template #default="{ row }">
          <div class="feedback-content">
            {{ row.feedback_content || '无' }}
          </div>
        </template>
      </el-table-column>
      <el-table-column label="维护需求" width="100">
        <template #default="{ row }">
          <el-tag v-if="row.needs_maintenance" type="warning">需要维护</el-tag>
          <span v-else>无</span>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="提交时间" width="150">
        <template #default="{ row }">
          {{ formatDateTime(row.created_at) }}
        </template>
      </el-table-column>
      <el-table-column label="操作" width="150">
        <template #default="{ row }">
          <el-button size="small" @click="viewDetail(row)">详情</el-button>
          <el-button 
            v-if="canEdit(row)" 
            size="small" 
            type="primary" 
            @click="editFeedback(row)"
          >编辑</el-button>
          <el-button 
            v-if="canDelete(row)" 
            size="small" 
            type="danger" 
            @click="deleteFeedback(row)"
          >删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 创建/编辑反馈对话框 -->
    <el-dialog 
      v-model="showCreateDialog" 
      :title="editingFeedback ? '编辑反馈' : '提交反馈'" 
      width="700px"
    >
      <el-form :model="feedbackForm" :rules="feedbackRules" ref="feedbackFormRef" label-width="120px">
        <el-form-item label="选择预约" prop="booking" v-if="!editingFeedback">
          <el-select v-model="feedbackForm.booking" placeholder="选择已完成的预约" style="width: 100%">
            <el-option
              v-for="booking in completedBookings"
              :key="booking.id"
              :label="`${booking.laboratory_name} - ${formatDate(booking.start_time)} (${booking.booking_id})`"
              :value="booking.id"
            />
          </el-select>
        </el-form-item>
        
        <div class="rating-section">
          <h4>评分项目</h4>
          <el-form-item label="环境评分" prop="environment_rating">
            <el-rate v-model="feedbackForm.environment_rating" show-text />
          </el-form-item>
          <el-form-item label="设备可用性" prop="equipment_availability">
            <el-rate v-model="feedbackForm.equipment_availability" show-text />
          </el-form-item>
          <el-form-item label="清洁度" prop="cleanliness_rating">
            <el-rate v-model="feedbackForm.cleanliness_rating" show-text />
          </el-form-item>
          <el-form-item label="安全性" prop="safety_rating">
            <el-rate v-model="feedbackForm.safety_rating" show-text />
          </el-form-item>
          <el-form-item label="总体满意度" prop="overall_satisfaction">
            <el-rate v-model="feedbackForm.overall_satisfaction" show-text />
          </el-form-item>
        </div>

        <el-form-item label="反馈内容" prop="feedback_content">
          <el-input
            v-model="feedbackForm.feedback_content"
            type="textarea"
            :rows="4"
            placeholder="请详细描述您的使用体验..."
          />
        </el-form-item>

        <el-form-item label="改进建议">
          <el-input
            v-model="feedbackForm.suggestions"
            type="textarea"
            :rows="3"
            placeholder="请提出改进建议（可选）"
          />
        </el-form-item>

        <el-form-item label="维护需求">
          <el-checkbox v-model="feedbackForm.needs_maintenance">需要维护</el-checkbox>
        </el-form-item>

        <el-form-item v-if="feedbackForm.needs_maintenance" label="维护描述" prop="maintenance_description">
          <el-input
            v-model="feedbackForm.maintenance_description"
            type="textarea"
            :rows="3"
            placeholder="请描述需要维护的具体问题"
          />
        </el-form-item>

        <el-form-item v-if="feedbackForm.needs_maintenance" label="优先级" prop="maintenance_priority">
          <el-select v-model="feedbackForm.maintenance_priority" style="width: 100%">
            <el-option label="低" value="LOW" />
            <el-option label="中" value="MEDIUM" />
            <el-option label="高" value="HIGH" />
            <el-option label="紧急" value="URGENT" />
          </el-select>
        </el-form-item>

        <el-form-item label="匿名反馈">
          <el-checkbox v-model="feedbackForm.is_anonymous">匿名提交</el-checkbox>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="cancelEdit">取消</el-button>
        <el-button type="primary" @click="submitFeedback" :loading="submitting">
          {{ editingFeedback ? '更新' : '提交' }}
        </el-button>
      </template>
    </el-dialog>

    <!-- 反馈详情对话框 -->
    <el-dialog v-model="showDetailDialog" title="反馈详情" width="600px">
      <div v-if="selectedFeedback" class="feedback-detail">
        <div class="detail-section">
          <h4>基本信息</h4>
          <p><strong>实验室:</strong> {{ selectedFeedback.laboratory_name }}</p>
          <p><strong>反馈人:</strong> {{ selectedFeedback.user_name }}</p>
          <p><strong>预约编号:</strong> {{ selectedFeedback.booking_info.booking_id }}</p>
          <p><strong>使用时间:</strong> {{ formatDate(selectedFeedback.booking_info.start_time) }}</p>
          <p><strong>参与人数:</strong> {{ selectedFeedback.booking_info.participant_count }}人</p>
        </div>

        <div class="detail-section">
          <h4>评分详情</h4>
          <div class="rating-detail">
            <div><span>环境评分:</span> <el-rate v-model="selectedFeedback.environment_rating" disabled /> ({{ selectedFeedback.environment_rating_display }})</div>
            <div><span>设备可用性:</span> <el-rate v-model="selectedFeedback.equipment_availability" disabled /> ({{ selectedFeedback.equipment_availability_display }})</div>
            <div><span>清洁度:</span> <el-rate v-model="selectedFeedback.cleanliness_rating" disabled /> ({{ selectedFeedback.cleanliness_rating_display }})</div>
            <div><span>安全性:</span> <el-rate v-model="selectedFeedback.safety_rating" disabled /> ({{ selectedFeedback.safety_rating_display }})</div>
            <div><span>总体满意度:</span> <el-rate v-model="selectedFeedback.overall_satisfaction" disabled /> ({{ selectedFeedback.overall_satisfaction_display }})</div>
          </div>
        </div>

        <div class="detail-section" v-if="selectedFeedback.feedback_content">
          <h4>反馈内容</h4>
          <p>{{ selectedFeedback.feedback_content }}</p>
        </div>

        <div class="detail-section" v-if="selectedFeedback.suggestions">
          <h4>改进建议</h4>
          <p>{{ selectedFeedback.suggestions }}</p>
        </div>

        <div class="detail-section" v-if="selectedFeedback.needs_maintenance">
          <h4>维护需求</h4>
          <p><strong>需要维护:</strong> 是</p>
          <p><strong>维护描述:</strong> {{ selectedFeedback.maintenance_description }}</p>
          <p><strong>优先级:</strong> {{ selectedFeedback.maintenance_priority_display }}</p>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { laboratoryApi } from '@/utils/api'
import api from '@/utils/api'
import { formatDateTime, formatDate } from '@/utils/date'
import { useStore } from 'vuex'

export default {
  name: 'LaboratoryFeedback',
  setup() {
    const store = useStore()
    const currentUser = computed(() => store.state.user.userInfo)
    
    const feedbacks = ref([])
    const laboratories = ref([])
    const completedBookings = ref([])
    const loading = ref(false)
    const submitting = ref(false)
    
    const laboratoryFilter = ref('')
    const ratingFilter = ref('')
    const maintenanceFilter = ref(false)
    
    const showCreateDialog = ref(false)
    const showDetailDialog = ref(false)
    const editingFeedback = ref(null)
    const selectedFeedback = ref(null)
    
    const feedbackForm = reactive({
      booking: null,
      environment_rating: 5,
      equipment_availability: 5,
      cleanliness_rating: 5,
      safety_rating: 5,
      overall_satisfaction: 5,
      feedback_content: '',
      suggestions: '',
      needs_maintenance: false,
      maintenance_description: '',
      maintenance_priority: 'MEDIUM',
      is_anonymous: false
    })
    
    const feedbackRules = {
      booking: [{ required: true, message: '请选择预约', trigger: 'change' }],
      environment_rating: [{ required: true, message: '请评分', trigger: 'change' }],
      equipment_availability: [{ required: true, message: '请评分', trigger: 'change' }],
      cleanliness_rating: [{ required: true, message: '请评分', trigger: 'change' }],
      safety_rating: [{ required: true, message: '请评分', trigger: 'change' }],
      overall_satisfaction: [{ required: true, message: '请评分', trigger: 'change' }],
      feedback_content: [{ required: true, message: '请填写反馈内容', trigger: 'blur' }],
      maintenance_description: [
        { 
          validator: (rule, value, callback) => {
            if (feedbackForm.needs_maintenance && !value) {
              callback(new Error('请描述维护需求'))
            } else {
              callback()
            }
          }, 
          trigger: 'blur' 
        }
      ]
    }
    
    const feedbackFormRef = ref(null)

    // 加载反馈列表
    const loadFeedbacks = async () => {
      try {
        loading.value = true
        const params = {}
        if (laboratoryFilter.value) params.laboratory = laboratoryFilter.value
        if (ratingFilter.value) params.rating = ratingFilter.value
        if (maintenanceFilter.value) params.needs_maintenance = 'true'
        
        const response = await laboratoryApi.getLaboratoryFeedbacks(params)
        feedbacks.value = response.data.results || response.data
      } catch (error) {
        ElMessage.error('加载反馈列表失败')
      } finally {
        loading.value = false
      }
    }

    // 加载实验室列表
    const loadLaboratories = async () => {
      try {
        const response = await laboratoryApi.getLaboratories()
        laboratories.value = response.data.results || response.data
      } catch (error) {
        console.error('加载实验室列表失败:', error)
      }
    }

    // 加载已完成的预约
    const loadCompletedBookings = async () => {
      try {
        const response = await laboratoryApi.getLaboratoryBookings({ status: 'COMPLETED' })
        completedBookings.value = response.data.results || response.data
      } catch (error) {
        console.error('加载已完成预约失败:', error)
      }
    }

    // 提交反馈
    const submitFeedback = async () => {
      try {
        await feedbackFormRef.value.validate()
        
        submitting.value = true
        
        if (editingFeedback.value) {
          await laboratoryApi.updateLaboratoryFeedback(editingFeedback.value.id, feedbackForm)
          ElMessage.success('反馈更新成功')
        } else {
          await laboratoryApi.createLaboratoryFeedback(feedbackForm)
          ElMessage.success('反馈提交成功')
        }
        
        showCreateDialog.value = false
        resetForm()
        loadFeedbacks()
      } catch (error) {
        const msg = error.response?.data?.error || error.response?.data?.message || '操作失败'
        ElMessage.error(msg)
      } finally {
        submitting.value = false
      }
    }

    // 重置表单
    const resetForm = () => {
      Object.assign(feedbackForm, {
        booking: null,
        environment_rating: 5,
        equipment_availability: 5,
        cleanliness_rating: 5,
        safety_rating: 5,
        overall_satisfaction: 5,
        feedback_content: '',
        suggestions: '',
        needs_maintenance: false,
        maintenance_description: '',
        maintenance_priority: 'MEDIUM',
        is_anonymous: false
      })
      editingFeedback.value = null
    }

    // 查看详情
    const viewDetail = (feedback) => {
      selectedFeedback.value = feedback
      showDetailDialog.value = true
    }

    // 编辑反馈
    const editFeedback = (feedback) => {
      editingFeedback.value = feedback
      Object.assign(feedbackForm, {
        booking: feedback.booking,
        environment_rating: feedback.environment_rating,
        equipment_availability: feedback.equipment_availability,
        cleanliness_rating: feedback.cleanliness_rating,
        safety_rating: feedback.safety_rating,
        overall_satisfaction: feedback.overall_satisfaction,
        feedback_content: feedback.feedback_content,
        suggestions: feedback.suggestions || '',
        needs_maintenance: feedback.needs_maintenance,
        maintenance_description: feedback.maintenance_description || '',
        maintenance_priority: feedback.maintenance_priority || 'MEDIUM',
        is_anonymous: feedback.is_anonymous
      })
      showCreateDialog.value = true
    }

    // 删除反馈
    const deleteFeedback = async (feedback) => {
      try {
        await ElMessageBox.confirm('确定要删除这条反馈吗？', '确认删除', {
          type: 'warning'
        })
        
        await laboratoryApi.deleteLaboratoryFeedback(feedback.id)
        ElMessage.success('反馈已删除')
        loadFeedbacks()
      } catch (error) {
        if (error !== 'cancel') {
          const msg = error.response?.data?.error || '删除失败'
          ElMessage.error(msg)
        }
      }
    }

    // 取消编辑
    const cancelEdit = () => {
      showCreateDialog.value = false
      resetForm()
    }

    // 权限检查
    const canEdit = (feedback) => {
      return feedback.user === currentUser.value?.id
    }

    const canDelete = (feedback) => {
      return feedback.user === currentUser.value?.id || currentUser.value?.role === 'SYS_ADMIN'
    }

    onMounted(() => {
      loadFeedbacks()
      loadLaboratories()
      loadCompletedBookings()
    })

    return {
      feedbacks,
      laboratories,
      completedBookings,
      loading,
      submitting,
      laboratoryFilter,
      ratingFilter,
      maintenanceFilter,
      showCreateDialog,
      showDetailDialog,
      editingFeedback,
      selectedFeedback,
      feedbackForm,
      feedbackRules,
      feedbackFormRef,
      loadFeedbacks,
      submitFeedback,
      resetForm,
      viewDetail,
      editFeedback,
      deleteFeedback,
      cancelEdit,
      canEdit,
      canDelete,
      formatDateTime,
      formatDate
    }
  }
}
</script>

<style scoped>
.feedback-container {
  padding: 20px;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.filters {
  margin-bottom: 20px;
  display: flex;
  align-items: center;
}

.ratings {
  font-size: 12px;
}

.ratings > div {
  display: flex;
  align-items: center;
  margin-bottom: 4px;
}

.ratings span {
  width: 40px;
  display: inline-block;
}

.feedback-content {
  max-width: 200px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.rating-section {
  border: 1px solid #e4e7ed;
  border-radius: 4px;
  padding: 15px;
  margin-bottom: 20px;
}

.rating-section h4 {
  margin: 0 0 15px 0;
  color: #303133;
}

.feedback-detail {
  max-height: 500px;
  overflow-y: auto;
}

.detail-section {
  margin-bottom: 20px;
  padding-bottom: 15px;
  border-bottom: 1px solid #f0f0f0;
}

.detail-section:last-child {
  border-bottom: none;
}

.detail-section h4 {
  margin: 0 0 10px 0;
  color: #303133;
}

.detail-section p {
  margin: 5px 0;
  color: #606266;
}

.rating-detail > div {
  display: flex;
  align-items: center;
  margin-bottom: 8px;
}

.rating-detail span {
  width: 100px;
  display: inline-block;
}
</style>