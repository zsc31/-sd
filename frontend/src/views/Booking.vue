<template>
  <div class="booking-page">
    <!-- 页面头部卡片 -->
    <el-card class="header-card">
      <h2>设备预约管理</h2>
      <p>管理您的设备预约申请和审批</p>
    </el-card>

    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-number">{{ stats.myTotal }}</div>
            <div class="stat-label">我的预约</div>
          </div>
          <el-icon class="stat-icon my-bookings"><Document /></el-icon>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-number">{{ stats.pending }}</div>
            <div class="stat-label">审批中</div>
          </div>
          <el-icon class="stat-icon pending"><Clock /></el-icon>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-number">{{ stats.approved }}</div>
            <div class="stat-label">已通过</div>
          </div>
          <el-icon class="stat-icon approved"><Check /></el-icon>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-number">{{ stats.monthlyTotal }}</div>
            <div class="stat-label">本月预约</div>
          </div>
          <el-icon class="stat-icon monthly"><Calendar /></el-icon>
        </el-card>
      </el-col>
    </el-row>

    <!-- 筛选区域 -->
    <el-card class="filter-card">
      <el-form :model="filterForm" inline>
        <el-form-item label="设备名称">
          <el-input v-model="filterForm.equipment_name" placeholder="请输入设备名称" clearable />
        </el-form-item>
        <el-form-item label="预约状态">
          <el-select v-model="filterForm.status" placeholder="请选择状态" clearable>
            <el-option label="待审批" value="PENDING" />
            <el-option label="已通过" value="APPROVED" />
            <el-option label="已拒绝" value="REJECTED" />
            <el-option label="已完成" value="COMPLETED" />
            <el-option label="已取消" value="CANCELLED" />
          </el-select>
        </el-form-item>
        <el-form-item label="预约日期">
          <el-date-picker v-model="filterForm.dateRange" type="daterange" range-separator="至" start-placeholder="开始日期" end-placeholder="结束日期" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleFilter">筛选</el-button>
          <el-button @click="handleReset">重置</el-button>
          <el-button type="primary" @click="$router.push('/booking/create')">
            <el-icon><Plus /></el-icon>
            新建预约
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 标签页 -->
    <el-card class="list-card">
      <el-tabs v-model="activeTab" @tab-change="handleTabChange">
        <el-tab-pane label="我的预约" name="my">
          <BookingList
            :bookings="filteredMyBookings"
            :loading="loading"
            @refresh="fetchMyBookings"
            @cancel="handleCancelBooking"
            @view="viewBooking"
            @start-usage="handleStartUsage"
            @early-return="handleEarlyReturn"
            :hide-search="true"
          />
        </el-tab-pane>
        
        <el-tab-pane 
          label="待审批" 
          name="pending"
          v-if="canApprove"
        >
          <BookingList 
            :bookings="filteredPendingBookings"
            :loading="loading"
            @refresh="fetchPendingBookings"
            @approve="handleApproveBooking"
            @reject="handleRejectBooking"
            @view="viewBooking"
            show-approval-actions
            :hide-search="true"
          />
        </el-tab-pane>
        
        <el-tab-pane 
          label="全部预约" 
          name="all"
          v-if="canViewAll"
        >
          <BookingList 
            :bookings="filteredAllBookings"
            :loading="loading"
            @refresh="fetchAllBookings"
            @view="viewBooking"
            :hide-search="true"
          />
        </el-tab-pane>
      </el-tabs>
    </el-card>

    <!-- 预约详情对话框 -->
    <el-dialog 
      v-model="showDetailDialog" 
      title="预约详情"
      width="600px"
    >
      <BookingDetail 
        v-if="currentBooking"
        :booking="currentBooking"
      />
    </el-dialog>

    <!-- 审批对话框 -->
    <el-dialog 
      v-model="showApprovalDialog" 
      title="预约审批"
      width="600px"
    >
      <!-- 审批工作流显示 -->
      <div v-if="currentApprovalWorkflow.length > 0" class="approval-workflow">
        <h4>审批流程</h4>
        <el-steps :active="currentWorkflowStep" direction="vertical" size="small">
          <el-step 
            v-for="step in currentApprovalWorkflow" 
            :key="step.step"
            :title="step.name"
            :status="getStepStatus(step)"
            :description="getStepDescription(step)"
          />
        </el-steps>
      </div>
      
      <!-- 权限检查提示 -->
      <el-alert 
        v-if="!currentApprovalPermissions.can_approve && !currentApprovalPermissions.can_reject"
        :title="currentApprovalPermissions.reason"
        type="warning"
        :closable="false"
        style="margin-bottom: 20px"
      />
      
      <el-form 
        :model="approvalForm" 
        ref="approvalFormRef"
        label-width="80px"
        v-if="currentApprovalPermissions.can_approve || currentApprovalPermissions.can_reject"
      >
        <el-form-item label="审批结果">
          <el-radio-group v-model="approvalForm.action">
            <el-radio label="approve" :disabled="!currentApprovalPermissions.can_approve">通过</el-radio>
            <el-radio label="reject" :disabled="!currentApprovalPermissions.can_reject">拒绝</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="审批意见">
          <el-input 
            v-model="approvalForm.comment"
            type="textarea"
            :rows="3"
            placeholder="请输入审批意见"
          />
        </el-form-item>
        <el-form-item label="审批级别" v-if="currentApprovalPermissions.approval_level">
          <el-tag :type="getApprovalLevelType(currentApprovalPermissions.approval_level)">
            {{ getApprovalLevelText(currentApprovalPermissions.approval_level) }}
          </el-tag>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showApprovalDialog = false">取消</el-button>
        <el-button 
          type="primary" 
          @click="handleSubmitApproval"
          :loading="submitting"
          :disabled="!currentApprovalPermissions.can_approve && !currentApprovalPermissions.can_reject"
        >
          提交
        </el-button>
      </template>
    </el-dialog>

    <!-- 提前归还对话框 -->
    <EarlyReturnDialog
      v-model="showEarlyReturnDialog"
      :booking="currentEarlyReturnBooking"
      @submit="handleSubmitEarlyReturn"
    />

    <!-- 设备预约时间表对话框 -->
    <el-dialog
      v-model="showScheduleDialog"
      title="设备预约时间表"
      width="600px"
    >
      <div v-if="currentBookingSchedule" class="schedule-content">
        <el-card class="schedule-header">
          <h4>{{ currentBookingSchedule.equipment_name }}</h4>
          <p class="schedule-info">查看设备的预约时间段（仅显示未来预约）</p>
        </el-card>

        <el-table
          :data="currentBookingSchedule.bookings || []"
          v-loading="loading"
          stripe
          style="width: 100%; margin-top: 20px;"
        >
          <el-table-column prop="start_time" label="开始时间" width="180">
            <template #default="{ row }">
              {{ formatDateTime(row.start_time) }}
            </template>
          </el-table-column>
          <el-table-column prop="end_time" label="结束时间" width="180">
            <template #default="{ row }">
              {{ formatDateTime(row.end_time) }}
            </template>
          </el-table-column>
          <el-table-column prop="user_name" label="预约人" width="120" />
          <el-table-column prop="status" label="状态" width="100">
            <template #default="{ row }">
              <el-tag :type="getStatusType(row.status)" size="small">
                {{ getStatusText(row.status) }}
              </el-tag>
            </template>
          </el-table-column>
        </el-table>

        <el-empty v-if="!loading && (!currentBookingSchedule.bookings || currentBookingSchedule.bookings.length === 0)"
          description="暂无未来预约" :image-size="80" />
      </div>

      <template #footer>
        <el-button @click="showScheduleDialog = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted } from 'vue'
import { useStore } from 'vuex'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Clock, Check, Document, Calendar } from '@element-plus/icons-vue'
import BookingList from '@/components/BookingList.vue'
import BookingDetail from '@/components/BookingDetail.vue'
import EarlyReturnDialog from '@/components/EarlyReturnDialog.vue'

export default {
  name: 'Booking',
  components: {
    Plus,
    Clock,
    Check,
    Document,
    Calendar,
    BookingList,
    BookingDetail,
    EarlyReturnDialog
  },
  setup() {
    const store = useStore()
    
    // 响应式数据
    const activeTab = ref('my')
    const showDetailDialog = ref(false)
    const showApprovalDialog = ref(false)
    const showEarlyReturnDialog = ref(false)
    const showScheduleDialog = ref(false)
    const submitting = ref(false)
    const approvalFormRef = ref(null)
    const currentBookingId = ref(null)
    const currentEarlyReturnBooking = ref(null)
    const currentBookingSchedule = ref(null)
    const currentApprovalWorkflow = ref([])
    const currentApprovalPermissions = ref({})
    const currentWorkflowStep = ref(0)
    
    const approvalForm = reactive({
      action: 'approve',
      comment: ''
    })

    // 统计数据
    const stats = reactive({
      myTotal: 0,
      pending: 0,
      approved: 0,
      monthlyTotal: 0
    })

    // 筛选表单
    const filterForm = reactive({
      equipment_name: '',
      status: '',
      dateRange: []
    })
    
    // 计算属性
    const myBookings = computed(() => store.getters['booking/myBookings'])
    const allBookings = computed(() => store.getters['booking/bookingList'])
    const currentBooking = computed(() => store.getters['booking/currentBooking'])
    const loading = computed(() => store.getters['booking/loading'])
    const userRole = computed(() => store.getters['user/userInfo']?.role)
    
    const canApprove = computed(() => {
      return ['ADMIN', 'SYS_ADMIN', 'LAB_ADMIN', 'TEACHER'].includes(userRole.value)
    })
    
    const canViewAll = computed(() => {
      return ['ADMIN', 'SYS_ADMIN', 'LAB_ADMIN'].includes(userRole.value)
    })
    
    const pendingBookings = computed(() => {
      return allBookings.value.filter(booking => booking.status === 'PENDING')
    })

    // 筛选后的数据
    const filteredMyBookings = computed(() => {
      return applyFilters(myBookings.value)
    })

    const filteredPendingBookings = computed(() => {
      return applyFilters(pendingBookings.value)
    })

    const filteredAllBookings = computed(() => {
      return applyFilters(allBookings.value)
    })

    // 合并所有预约（用于时间表查看）
    const combinedBookings = computed(() => {
      const my = myBookings.value || []
      const all = allBookings.value || []
      // 合并并去重（基于id）
      const map = new Map()
      my.forEach(b => map.set(b.id, b))
      all.forEach(b => map.set(b.id, b))
      return Array.from(map.values())
    })

    // 筛选函数
    const applyFilters = (bookings) => {
      let result = bookings || []

      if (filterForm.equipment_name) {
        result = result.filter(booking =>
          booking.equipment_name?.includes(filterForm.equipment_name)
        )
      }

      if (filterForm.status) {
        result = result.filter(booking => booking.status === filterForm.status)
      }

      if (filterForm.dateRange && filterForm.dateRange.length === 2) {
        const [startDate, endDate] = filterForm.dateRange
        result = result.filter(booking => {
          const bookingDate = new Date(booking.start_time)
          return bookingDate >= startDate && bookingDate <= endDate
        })
      }

      return result
    }

    // 更新统计数据
    const updateStats = () => {
      stats.myTotal = myBookings.value?.length || 0
      stats.pending = pendingBookings.value?.length || 0
      stats.approved = myBookings.value?.filter(b => b.status === 'APPROVED').length || 0

      // 计算本月预约数
      const now = new Date()
      const currentMonth = now.getMonth()
      const currentYear = now.getFullYear()
      stats.monthlyTotal = myBookings.value?.filter(booking => {
        const bookingDate = new Date(booking.start_time)
        return bookingDate.getMonth() === currentMonth && bookingDate.getFullYear() === currentYear
      }).length || 0
    }

    // 方法
    const fetchMyBookings = async () => {
      try {
        await store.dispatch('booking/fetchMyBookings')
        updateStats()
      } catch (error) {
        ElMessage.error('获取我的预约失败')
      }
    }

    const fetchAllBookings = async () => {
      try {
        await store.dispatch('booking/fetchBookingList')
        updateStats()
      } catch (error) {
        ElMessage.error('获取预约列表失败')
      }
    }

    const fetchPendingBookings = async () => {
      try {
        await store.dispatch('booking/fetchBookingList', { status: 'PENDING' })
        updateStats()
      } catch (error) {
        ElMessage.error('获取待审批预约失败')
      }
    }

    // 查看时间表
    const handleViewSchedule = async (booking) => {
      try {
        console.log('=== 预约记录 ===', booking)

        // 获取设备ID（字段名是 equipment）
        const equipmentId = booking.equipment
        if (!equipmentId) {
          ElMessage.error('设备信息缺失')
          return
        }

        console.log('设备ID:', equipmentId)

        // 使用combinedBookings获取所有预约，过滤出该设备的预约
        // 过滤出该设备的预约，且只显示未来预约
        const now = new Date()
        const futureBookings = combinedBookings.value.filter(b => {
          const isSameEquipment = b.equipment === equipmentId
          const endTime = new Date(b.end_time)
          return isSameEquipment && endTime > now
        })

        console.log('未来预约:', futureBookings)

        // 设置时间表数据
        currentBookingSchedule.value = {
          equipment_name: booking.equipment_name,
          bookings: futureBookings
        }

        // 显示对话框
        showScheduleDialog.value = true
      } catch (error) {
        console.error('获取时间表失败:', error)
        ElMessage.error('获取时间表失败')
      }
    }

    // 筛选处理函数
    const handleFilter = () => {
      // 筛选逻辑已在计算属性中处理
    }

    const handleReset = () => {
      Object.keys(filterForm).forEach(key => {
        if (key === 'dateRange') {
          filterForm[key] = []
        } else {
          filterForm[key] = ''
        }
      })
    }

    // 时间格式化函数
    const formatDateTime = (datetime) => {
      if (!datetime) return ''
      const date = new Date(datetime)
      const year = date.getFullYear()
      const month = String(date.getMonth() + 1).padStart(2, '0')
      const day = String(date.getDate()).padStart(2, '0')
      const hour = String(date.getHours()).padStart(2, '0')
      const minute = String(date.getMinutes()).padStart(2, '0')
      return `${year}-${month}-${day} ${hour}:${minute}`
    }

    // 获取状态类型
    const getStatusType = (status) => {
      const typeMap = {
        'PENDING': 'warning',
        'APPROVED': 'success',
        'REJECTED': 'danger',
        'COMPLETED': 'info',
        'CANCELLED': 'info'
      }
      return typeMap[status] || 'primary'
    }

    // 获取状态文本
    const getStatusText = (status) => {
      const textMap = {
        'PENDING': '待审批',
        'APPROVED': '已通过',
        'REJECTED': '已拒绝',
        'COMPLETED': '已完成',
        'CANCELLED': '已取消'
      }
      return textMap[status] || '未知'
    }
    
    const handleTabChange = (tab) => {
      switch (tab) {
        case 'my':
          fetchMyBookings()
          break
        case 'pending':
          fetchPendingBookings()
          break
        case 'all':
          fetchAllBookings()
          break
      }
    }
    
    const viewBooking = async (booking) => {
      try {
        await store.dispatch('booking/fetchBookingDetail', booking.id)
        showDetailDialog.value = true
      } catch (error) {
        ElMessage.error('获取预约详情失败')
      }
    }
    
    const handleCancelBooking = async (booking) => {
      try {
        console.log('=== 取消预约 ===', booking)
        console.log('can_cancel:', booking.can_cancel)
        console.log('预约状态:', booking.status)

        // 检查是否可以取消
        if (!booking.can_cancel) {
          ElMessage.warning('该预约不能取消')
          return
        }

        // 显示取消原因输入对话框
        const { value: cancelReason, action } = await ElMessageBox.prompt(
          '请输入取消原因（选填）：',
          '取消预约',
          {
            confirmButtonText: '确定取消',
            cancelButtonText: '返回',
            type: 'warning',
            inputType: 'textarea',
            inputPlaceholder: '请说明取消原因...',
            inputRows: 3,
            inputValidate: (val) => {
              // 取消原因不是必填项，所以始终返回true
              return true
            },
            inputErrorMessage: ''
          }
        )

        if (action === 'cancel') {
          return
        }

        // 使用数字ID和取消原因调用API
        await store.dispatch('booking/cancelBooking', {
          id: booking.id,
          cancelReason: cancelReason || ''
        })
        ElMessage.success('预约已取消')
        fetchMyBookings()
      } catch (error) {
        if (error !== 'cancel' && error !== 'header') {
          console.error('取消预约错误:', error)
          // 显示具体的错误信息
          const errorMessage = error.response?.data?.error || error.message || '取消预约失败，请重试'
          ElMessage.error(errorMessage)
        }
      }
    }
    
    const handleApproveBooking = async (booking) => {
      currentBookingId.value = booking.id
      approvalForm.action = 'approve'
      approvalForm.comment = ''
      await loadApprovalData(booking.id)
      showApprovalDialog.value = true
    }
    
    const handleRejectBooking = async (booking) => {
      currentBookingId.value = booking.id
      approvalForm.action = 'reject'
      approvalForm.comment = ''
      await loadApprovalData(booking.id)
      showApprovalDialog.value = true
    }
    
    const loadApprovalData = async (bookingId) => {
      try {
        // 获取审批工作流
        const workflowResponse = await store.dispatch('booking/getApprovalWorkflow', bookingId)
        currentApprovalWorkflow.value = workflowResponse.workflow || []
        
        // 计算当前步骤
        const completedSteps = currentApprovalWorkflow.value.filter(step => step.completed).length
        currentWorkflowStep.value = completedSteps
        
        // 获取审批权限
        const permissionsResponse = await store.dispatch('booking/checkApprovalPermissions', bookingId)
        currentApprovalPermissions.value = permissionsResponse.permissions || {}
      } catch (error) {
        console.error('加载审批数据失败:', error)
        currentApprovalWorkflow.value = []
        currentApprovalPermissions.value = {}
      }
    }
    
    const getStepStatus = (step) => {
      if (step.completed) {
        return step.approval_status === 'APPROVED' ? 'success' : 'error'
      }
      return 'wait'
    }
    
    const getStepDescription = (step) => {
      if (step.completed) {
        const time = step.approval_time ? new Date(step.approval_time).toLocaleString() : ''
        const notes = step.approval_notes ? ` - ${step.approval_notes}` : ''
        return `${time}${notes}`
      }
      return step.required ? '必需' : '可选'
    }
    
    const getApprovalLevelType = (level) => {
      const types = {
        'ADMIN': 'danger',
        'LAB_ADMIN': 'warning', 
        'TEACHER': 'info'
      }
      return types[level] || 'info'
    }
    
    const getApprovalLevelText = (level) => {
      const texts = {
        'ADMIN': '系统管理员',
        'LAB_ADMIN': '实验室管理员',
        'TEACHER': '指导教师'
      }
      return texts[level] || level
    }
    
    const handleSubmitApproval = async () => {
      try {
        submitting.value = true
        
        if (approvalForm.action === 'approve') {
          await store.dispatch('booking/approveBooking', {
            id: currentBookingId.value,
            data: { comment: approvalForm.comment }
          })
          ElMessage.success('预约已通过')
        } else {
          await store.dispatch('booking/rejectBooking', {
            id: currentBookingId.value,
            data: { comment: approvalForm.comment }
          })
          ElMessage.success('预约已拒绝')
        }
        
        showApprovalDialog.value = false
        fetchPendingBookings()
      } catch (error) {
        ElMessage.error('审批失败')
      } finally {
        submitting.value = false
      }
    }
    
    const handleStartUsage = async (booking) => {
      try {
        await ElMessageBox.confirm(
          '确定要开始使用这个设备吗？',
          '确认开始使用',
          {
            confirmButtonText: '确定',
            cancelButtonText: '取消',
            type: 'info'
          }
        )
        
        await store.dispatch('booking/startUsage', booking.id)
        ElMessage.success('已开始使用设备')
        fetchMyBookings()
      } catch (error) {
        if (error !== 'cancel') {
          console.error('开始使用失败:', error)
          const errorMessage = error.response?.data?.error || '开始使用失败，请重试'
          ElMessage.error(errorMessage)
        }
      }
    }

    const handleEarlyReturn = (booking) => {
      currentEarlyReturnBooking.value = booking
      showEarlyReturnDialog.value = true
    }
    
    const handleSubmitEarlyReturn = async (feedbackData) => {
      try {
        const response = await store.dispatch('booking/earlyReturnEquipment', feedbackData)

        // 根据响应判断是取消还是归还
        if (response.message === '设备已提前归还') {
          ElMessage.success('设备已成功提前归还')
        } else {
          ElMessage.success('预约已成功取消')
        }

        showEarlyReturnDialog.value = false
        fetchMyBookings()
      } catch (error) {
        console.error('操作失败:', error)
        const errorMessage = error.response?.data?.error || '操作失败，请重试'
        ElMessage.error(errorMessage)
      }
    }

    // 生命周期
    onMounted(() => {
      fetchMyBookings()
    })
    
    return {
      // 响应式数据
      activeTab,
      showDetailDialog,
      showApprovalDialog,
      showEarlyReturnDialog,
      showScheduleDialog,
      submitting,
      approvalFormRef,
      approvalForm,
      currentEarlyReturnBooking,
      currentBookingSchedule,
      currentApprovalWorkflow,
      currentApprovalPermissions,
      currentWorkflowStep,
      stats,
      filterForm,

      // 计算属性
      myBookings,
      allBookings,
      pendingBookings,
      currentBooking,
      loading,
      canApprove,
      canViewAll,
      filteredMyBookings,
      filteredPendingBookings,
      filteredAllBookings,
      
      // 方法
      handleTabChange,
      viewBooking,
      handleCancelBooking,
      handleApproveBooking,
      handleRejectBooking,
      handleSubmitApproval,
      handleStartUsage,
      handleEarlyReturn,
      handleSubmitEarlyReturn,
      handleViewSchedule,
      fetchMyBookings,
      fetchAllBookings,
      fetchPendingBookings,
      handleFilter,
      handleReset,
      getStepStatus,
      getStepDescription,
      getApprovalLevelType,
      getApprovalLevelText,
      formatDateTime,
      getStatusType,
      getStatusText
    }
  }
}
</script>

<style scoped>
.booking-page { padding: 20px; }
.header-card { margin-bottom: 20px; text-align: center; }
.stats-row { margin-bottom: 20px; }
.stat-card { position: relative; overflow: hidden; }
.stat-content { z-index: 1; position: relative; }
.stat-number { font-size: 32px; font-weight: bold; color: #409eff; }
.stat-label { color: #909399; margin-top: 8px; }
.stat-icon { position: absolute; right: 20px; top: 50%; transform: translateY(-50%); font-size: 40px; opacity: 0.3; }
.stat-icon.pending { color: #e6a23c; }
.stat-icon.approved { color: #67c23a; }
.stat-icon.my-bookings { color: #409eff; }
.stat-icon.monthly { color: #909399; }
.filter-card, .list-card { margin-bottom: 20px; }
.card-header { display: flex; justify-content: space-between; align-items: center; }
.pagination-wrapper { display: flex; justify-content: center; margin-top: 20px; }
.detail-content { margin: 20px 0; }
.action-buttons { 
  display: flex; 
  gap: 8px; 
  align-items: center; 
  justify-content: flex-start; 
  flex-wrap: nowrap;
}
.action-buttons .el-button { 
  margin: 0; 
  min-width: 60px;
  font-size: 12px;
  padding: 5px 8px;
}
.action-buttons .el-button:hover {
  transform: translateY(-1px);
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}
.approval-workflow {
  margin-bottom: 20px;
  padding: 15px;
  background-color: #f8f9fa;
  border-radius: 6px;
}
.approval-workflow h4 {
  margin: 0 0 15px 0;
  color: #303133;
  font-size: 14px;
}
@media (max-width: 768px) {
  .action-buttons {
    flex-direction: column;
    gap: 4px;
  }
  .action-buttons .el-button {
    width: 100%;
    min-width: auto;
  }
}
</style>