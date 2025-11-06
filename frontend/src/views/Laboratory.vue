<template>
  <div class="laboratory-container">
    <div class="header">
      <h2>实验室预约</h2>
      <div class="header-actions">
        <el-input
          v-model="searchQuery"
          placeholder="搜索实验室..."
          style="width: 300px; margin-right: 16px"
          clearable
          @input="handleSearch"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        <el-select v-model="typeFilter" placeholder="实验室类型" style="width: 150px; margin-right: 16px" @change="loadLaboratories">
          <el-option label="全部" value="" />
          <el-option label="物理实验室" value="PHYSICS" />
          <el-option label="化学实验室" value="CHEMISTRY" />
          <el-option label="生物实验室" value="BIOLOGY" />
          <el-option label="计算机实验室" value="COMPUTER" />
          <el-option label="工程实验室" value="ENGINEERING" />
          <el-option label="其他" value="OTHER" />
        </el-select>
        <el-button type="primary" @click="showMyBookings = !showMyBookings">
          {{ showMyBookings ? '查看所有实验室' : '我的预约' }}
        </el-button>
      </div>
    </div>

    <!-- 我的预约列表 -->
    <div v-if="showMyBookings" class="my-bookings-section">
      <h3>我的实验室预约</h3>
      <el-table :data="myBookings" v-loading="bookingsLoading" stripe>
        <el-table-column prop="booking_id" label="预约编号" width="120" />
        <el-table-column prop="laboratory_name" label="实验室" />
        <el-table-column label="预约时间" width="300">
          <template #default="{ row }">
            {{ formatDateTime(row.start_time) }} - {{ formatTime(row.end_time) }}
          </template>
        </el-table-column>
        <el-table-column prop="participant_count" label="参与人数" width="100" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">{{ getStatusText(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200">
          <template #default="{ row }">
            <el-button size="small" @click="viewBookingDetail(row)">详情</el-button>
            <el-button 
              v-if="row.can_cancel" 
              size="small" 
              type="danger" 
              @click="cancelBooking(row)"
            >取消</el-button>
            <el-button 
              v-if="row.status === 'COMPLETED'" 
              size="small" 
              type="success" 
              @click="submitFeedback(row)"
            >反馈</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- 实验室列表 -->
    <div v-else class="laboratories-section">
      <el-row :gutter="20">
        <el-col :span="8" v-for="lab in laboratories" :key="lab.id">
          <el-card class="laboratory-card" shadow="hover" @click="selectLaboratory(lab)">
            <div class="lab-header">
              <h3>{{ lab.name }}</h3>
              <el-tag :type="lab.is_active ? 'success' : 'danger'">
                {{ lab.is_active ? '可用' : '停用' }}
              </el-tag>
            </div>
            <div class="lab-info">
              <p><strong>类型:</strong> {{ getLabTypeText(lab.lab_type) }}</p>
              <p><strong>容量:</strong> {{ lab.capacity }}人</p>
              <p><strong>位置:</strong> {{ lab.location }}</p>
              <p class="lab-description">{{ lab.description || '暂无描述' }}</p>
            </div>
            <div class="lab-actions">
              <el-button type="primary" size="small" :disabled="!lab.is_active">立即预约</el-button>
              <el-button size="small" @click.stop="viewSchedule(lab)">查看时间表</el-button>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <!-- 预约对话框 -->
    <el-dialog v-model="bookingDialogVisible" title="实验室预约" width="600px">
      <el-form :model="bookingForm" :rules="bookingRules" ref="bookingFormRef" label-width="100px">
        <el-form-item label="实验室" prop="laboratory">
          <el-input :value="selectedLab?.name" disabled />
        </el-form-item>
        <el-form-item prop="start_time" required>
          <template #label>
            <span style="color: red;">*</span> 开始时间
          </template>
          <el-date-picker
            v-model="bookingForm.start_time"
            type="datetime"
            placeholder="选择开始时间"
            :disabled-date="disabledDate"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item prop="end_time" required>
          <template #label>
            结束时间
          </template>
          <el-date-picker
            v-model="bookingForm.end_time"
            type="datetime"
            placeholder="选择结束时间"
            :disabled-date="disabledDate"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="参与人数" prop="participant_count" required>
          <el-input-number
            v-model="bookingForm.participant_count"
            :min="1"
            :max="selectedLab?.capacity || 50"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="项目名称" prop="project_name" required>
          <el-input v-model="bookingForm.project_name" placeholder="请输入项目名称" />
        </el-form-item>
        <el-form-item label="项目描述" prop="project_description">
          <el-input
            v-model="bookingForm.project_description"
            type="textarea"
            :rows="3"
            placeholder="请描述实验内容和目的"
          />
        </el-form-item>
        <el-form-item prop="supervisor_name">
          <template #label>
            指导教师
          </template>
          <el-input 
            v-model="bookingForm.supervisor_name" 
            placeholder="请输入指导教师姓名" 
            maxlength="50"
            show-word-limit
            clearable
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="bookingDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitBooking" :loading="submitting">提交预约</el-button>
      </template>
    </el-dialog>

    <!-- 时间表对话框 -->
    <el-dialog v-model="scheduleDialogVisible" title="实验室时间表" width="800px">
      <div class="schedule-header">
        <h4>{{ selectedLab?.name }} - 预约时间表</h4>
        <el-date-picker
          v-model="scheduleDate"
          type="week"
          placeholder="选择周"
          @change="loadSchedule"
        />
      </div>
      <el-table :data="scheduleData" v-loading="scheduleLoading">
        <el-table-column prop="booking_id" label="预约编号" width="120" />
        <el-table-column prop="user_name" label="预约人" />
        <el-table-column prop="project_name" label="项目名称" />
        <el-table-column label="时间" width="300">
          <template #default="{ row }">
            {{ formatDateTime(row.start_time) }} - {{ formatTime(row.end_time) }}
          </template>
        </el-table-column>
        <el-table-column prop="participant_count" label="人数" width="80" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">{{ getStatusText(row.status) }}</el-tag>
          </template>
        </el-table-column>
      </el-table>
    </el-dialog>

    <!-- 取消预约对话框 -->
    <el-dialog v-model="cancelDialogVisible" title="取消预约" width="500px">
      <el-form :model="cancelForm" label-width="100px">
        <el-form-item label="取消原因">
          <el-input
            v-model="cancelForm.reason"
            type="textarea"
            :rows="3"
            placeholder="请输入取消原因（可选）"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="cancelDialogVisible = false">取消</el-button>
        <el-button type="danger" @click="confirmCancel" :loading="cancelling">确认取消</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search } from '@element-plus/icons-vue'
import { laboratoryApi } from '@/utils/api'
import api from '@/utils/api'
import { formatDateTime, formatTime } from '@/utils/date'

export default {
  name: 'Laboratory',
  components: {
    Search
  },
  setup() {
    const laboratories = ref([])
    const myBookings = ref([])
    const loading = ref(false)
    const bookingsLoading = ref(false)
    const scheduleLoading = ref(false)
    const submitting = ref(false)
    const cancelling = ref(false)
    
    const searchQuery = ref('')
    const typeFilter = ref('')
    const showMyBookings = ref(false)
    
    const bookingDialogVisible = ref(false)
    const scheduleDialogVisible = ref(false)
    const cancelDialogVisible = ref(false)
    
    const selectedLab = ref(null)
    const selectedBooking = ref(null)
    const scheduleDate = ref(new Date())
    const scheduleData = ref([])
    
    const bookingForm = reactive({
      laboratory: null,
      start_time: null,
      end_time: null,
      participant_count: 1,
      project_name: '',
      project_description: '',
      supervisor_name: ''
    })
    
    const cancelForm = reactive({
      reason: ''
    })
    
    const bookingRules = {
      start_time: [{ required: true, message: '请选择开始时间', trigger: 'change' }],
      end_time: [{ required: true, message: '请选择结束时间', trigger: 'change' }],
      participant_count: [{ required: true, message: '请输入参与人数', trigger: 'blur' }],
      project_name: [{ required: true, message: '请输入项目名称', trigger: 'blur' }],
      supervisor_name: [
        { required: true, message: '请输入指导教师姓名', trigger: 'blur' },
        { min: 2, max: 50, message: '指导教师姓名长度在2-50个字符', trigger: 'blur' }
      ]
    }
    
    const bookingFormRef = ref(null)

    // 加载实验室列表
    const loadLaboratories = async () => {
      try {
        loading.value = true
        const params = {}
        if (typeFilter.value) params.lab_type = typeFilter.value
        if (searchQuery.value) params.search = searchQuery.value
        
        const response = await laboratoryApi.getLaboratories(params)
        laboratories.value = response.data.results || response.data
      } catch (error) {
        ElMessage.error('加载实验室列表失败')
      } finally {
        loading.value = false
      }
    }

    // 加载我的预约
    const loadMyBookings = async () => {
      try {
        bookingsLoading.value = true
        const response = await laboratoryApi.getLaboratoryBookings()
        myBookings.value = response.data.results || response.data
      } catch (error) {
        ElMessage.error('加载预约列表失败')
      } finally {
        bookingsLoading.value = false
      }
    }

    // 加载教师列表
    const loadTeachers = async () => {
      try {
        const response = await api.get('/auth/teachers/')
        teachers.value = response.data.results || response.data
      } catch (error) {
        console.error('加载教师列表失败:', error)
      }
    }

    // 选择实验室
    const selectLaboratory = (lab) => {
      if (!lab.is_active) {
        ElMessage.warning('该实验室暂时不可用')
        return
      }
      selectedLab.value = lab
      bookingForm.laboratory = lab.id
      bookingDialogVisible.value = true
    }

    // 提交预约
    const submitBooking = async () => {
      try {
        await bookingFormRef.value.validate()
        
        submitting.value = true
        const bookingData = {
          laboratory: selectedLab.value.id,
          start_time: bookingForm.start_time.toISOString(),
          end_time: bookingForm.end_time.toISOString(),
          participant_count: bookingForm.participant_count,
          project_name: bookingForm.project_name,
          project_description: bookingForm.project_description,
          supervisor: null,
          supervisor_name: bookingForm.supervisor_name.trim()
        }
        
        await laboratoryApi.createLaboratoryBooking(bookingData)
        ElMessage.success('预约提交成功')
        bookingDialogVisible.value = false
        resetBookingForm()
        if (showMyBookings.value) loadMyBookings()
      } catch (error) {
        console.error('实验室预约失败:', error)
        let errorMsg = '预约失败'
        
        if (error.response?.data) {
          const errorData = error.response.data
          if (errorData.non_field_errors && Array.isArray(errorData.non_field_errors)) {
            errorMsg = errorData.non_field_errors.join('; ')
          } else if (errorData.message) {
            errorMsg = errorData.message
          } else if (errorData.error) {
            errorMsg = errorData.error
          } else if (typeof errorData === 'object') {
            // 处理字段验证错误
            const errorMessages = []
            for (const [field, messages] of Object.entries(errorData)) {
              if (Array.isArray(messages)) {
                errorMessages.push(`${field}: ${messages.join(', ')}`)
              } else {
                errorMessages.push(`${field}: ${messages}`)
              }
            }
            if (errorMessages.length > 0) {
              errorMsg = errorMessages.join('; ')
            }
          }
        }
        
        ElMessage.error(errorMsg)
      } finally {
        submitting.value = false
      }
    }

    // 重置预约表单
    const resetBookingForm = () => {
      Object.assign(bookingForm, {
        laboratory: null,
        start_time: null,
        end_time: null,
        participant_count: 1,
        project_name: '',
        project_description: '',
        supervisor_name: ''
      })
    }

    // 查看时间表
    const viewSchedule = async (lab) => {
      selectedLab.value = lab
      scheduleDialogVisible.value = true
      await loadSchedule()
    }

    // 加载时间表
    const loadSchedule = async () => {
      if (!selectedLab.value) return
      
      try {
        scheduleLoading.value = true
        const params = {
          start_date: scheduleDate.value.toISOString().split('T')[0]
        }
        const response = await laboratoryApi.getLaboratorySchedule(selectedLab.value.id, params)
        scheduleData.value = response.data.schedule || []
      } catch (error) {
        ElMessage.error('加载时间表失败')
      } finally {
        scheduleLoading.value = false
      }
    }

    // 取消预约
    const cancelBooking = (booking) => {
      selectedBooking.value = booking
      cancelDialogVisible.value = true
    }

    // 确认取消
    const confirmCancel = async () => {
      try {
        cancelling.value = true
        await laboratoryApi.cancelLaboratoryBooking(selectedBooking.value.id, {
          reason: cancelForm.reason
        })
        ElMessage.success('预约已取消')
        cancelDialogVisible.value = false
        cancelForm.reason = ''
        loadMyBookings()
      } catch (error) {
        const msg = error.response?.data?.error || '取消失败'
        ElMessage.error(msg)
      } finally {
        cancelling.value = false
      }
    }

    // 工具函数
    const getLabTypeText = (type) => {
      const types = {
        'PHYSICS': '物理实验室',
        'CHEMISTRY': '化学实验室',
        'BIOLOGY': '生物实验室',
        'COMPUTER': '计算机实验室',
        'ENGINEERING': '工程实验室',
        'OTHER': '其他'
      }
      return types[type] || type
    }

    const getStatusType = (status) => {
      const types = {
        'PENDING': 'warning',
        'APPROVED': 'success',
        'REJECTED': 'danger',
        'CANCELLED': 'info',
        'COMPLETED': 'success'
      }
      return types[status] || 'info'
    }

    const getStatusText = (status) => {
      const texts = {
        'PENDING': '待审批',
        'APPROVED': '已批准',
        'REJECTED': '已拒绝',
        'CANCELLED': '已取消',
        'COMPLETED': '已完成'
      }
      return texts[status] || status
    }

    const disabledDate = (time) => {
      return time.getTime() < Date.now() - 8.64e7 // 不能选择过去的日期
    }

    const handleSearch = () => {
      loadLaboratories()
    }

    const viewBookingDetail = (booking) => {
      // 跳转到预约详情页面或显示详情对话框
      this.$router.push(`/booking/${booking.id}`)
    }

    const submitFeedback = (booking) => {
      // 跳转到反馈页面
      this.$router.push(`/laboratory-feedback/${booking.id}`)
    }

    onMounted(() => {
      loadLaboratories()
    })

    return {
      laboratories,
      myBookings,
      loading,
      bookingsLoading,
      scheduleLoading,
      submitting,
      cancelling,
      searchQuery,
      typeFilter,
      showMyBookings,
      bookingDialogVisible,
      scheduleDialogVisible,
      cancelDialogVisible,
      selectedLab,
      selectedBooking,
      scheduleDate,
      scheduleData,
      bookingForm,
      cancelForm,
      bookingRules,
      bookingFormRef,
      loadLaboratories,
      loadMyBookings,
      selectLaboratory,
      submitBooking,
      resetBookingForm,
      viewSchedule,
      loadSchedule,
      cancelBooking,
      confirmCancel,
      getLabTypeText,
      getStatusType,
      getStatusText,
      disabledDate,
      handleSearch,
      viewBookingDetail,
      submitFeedback,
      formatDateTime,
      formatTime
    }
  }
}
</script>

<style scoped>
.laboratory-container {
  padding: 20px;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.header-actions {
  display: flex;
  align-items: center;
}

.my-bookings-section {
  margin-bottom: 30px;
}

.laboratory-card {
  margin-bottom: 20px;
  cursor: pointer;
  transition: transform 0.2s;
}

.laboratory-card:hover {
  transform: translateY(-2px);
}

.lab-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
}

.lab-header h3 {
  margin: 0;
  color: #303133;
}

.lab-info p {
  margin: 8px 0;
  color: #606266;
}

.lab-description {
  color: #909399;
  font-size: 14px;
  line-height: 1.4;
  max-height: 40px;
  overflow: hidden;
}

.lab-actions {
  margin-top: 15px;
  text-align: right;
}

.schedule-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.schedule-header h4 {
  margin: 0;
}
</style>