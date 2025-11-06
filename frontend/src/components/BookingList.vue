<template>
  <div class="booking-list">
    <!-- 搜索筛选 -->
    <el-card class="search-card" v-if="!hideSearch">
      <el-form :model="searchForm" inline>
        <el-form-item label="设备名称">
          <el-input 
            v-model="searchForm.equipment_name" 
            placeholder="请输入设备名称"
            clearable
          />
        </el-form-item>
        <el-form-item label="预约状态">
          <el-select 
            v-model="searchForm.status" 
            placeholder="请选择状态"
            clearable
          >
            <el-option label="待审批" value="PENDING" />
            <el-option label="已通过" value="APPROVED" />
            <el-option label="已拒绝" value="REJECTED" />
            <el-option label="已完成" value="COMPLETED" />
            <el-option label="已取消" value="CANCELLED" />
          </el-select>
        </el-form-item>
        <el-form-item label="预约日期">
          <el-date-picker 
            v-model="searchForm.date_range"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 预约列表 -->
    <el-card class="list-card">
      <el-table 
        :data="filteredBookings" 
        :loading="loading"
        stripe
        style="width: 100%"
      >
      <el-table-column prop="equipment_name" label="设备名称" min-width="150" />
      <el-table-column prop="equipment_model" label="设备型号" width="120" />
      <el-table-column prop="start_time" label="开始时间" width="150">
        <template #default="{ row }">
          {{ formatDateTime(row.start_time) }}
        </template>
      </el-table-column>
      <el-table-column prop="end_time" label="结束时间" width="150">
        <template #default="{ row }">
          {{ formatDateTime(row.end_time) }}
        </template>
      </el-table-column>
      <el-table-column prop="duration" label="时长" width="80">
        <template #default="{ row }">
          {{ calculateDuration(row.start_time, row.end_time) }}小时
        </template>
      </el-table-column>
      <el-table-column label="状态" width="120">
        <template #default="{ row }">
          <div class="status-column">
            <el-tag 
              :type="getStatusType(row.status)"
              size="small"
            >
              {{ getStatusText(row.status) }}
            </el-tag>
            <el-tag 
              v-if="row.status === 'APPROVED' && row.usage_status"
              :type="getUsageStatusType(row.usage_status)"
              size="small"
              style="margin-top: 2px;"
            >
              {{ getUsageStatusText(row.usage_status) }}
            </el-tag>
          </div>
        </template>
      </el-table-column>
      <el-table-column prop="user_name" label="申请人" width="100" />
      <el-table-column prop="created_at" label="申请时间" width="150">
        <template #default="{ row }">
          {{ formatDateTime(row.created_at) }}
        </template>
      </el-table-column>
      <el-table-column label="操作" width="280" fixed="right">
        <template #default="{ row }">
          <div class="action-buttons">
            <el-button 
              type="primary" 
              size="small" 
              @click="$emit('view', row)"
            >
              查看
            </el-button>
            
            <!-- 我的预约操作 -->
            <template v-if="!showApprovalActions">
              <el-button
                type="warning"
                size="small"
                @click="$emit('cancel', row)"
                v-if="row.status === 'PENDING' || (row.status === 'APPROVED' && row.usage_status === 'NOT_STARTED')"
              >
                取消
              </el-button>
              <el-button
                type="success"
                size="small"
                @click="$emit('start-usage', row)"
                v-if="row.can_start_usage"
              >
                开始使用
              </el-button>
              <el-button
                type="info"
                size="small"
                @click="$emit('early-return', row)"
                v-if="row.status === 'APPROVED' && (row.usage_status === 'STARTED' || row.usage_status === 'IN_USE')"
              >
                提前归还
              </el-button>
            </template>
            
            <!-- 审批操作 -->
            <template v-if="showApprovalActions && row.status === 'PENDING'">
              <el-button 
                type="success" 
                size="small" 
                @click="$emit('approve', row)"
              >
                通过
              </el-button>
              <el-button 
                type="danger" 
                size="small" 
                @click="$emit('reject', row)"
              >
                拒绝
              </el-button>
            </template>
          </div>
        </template>
      </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-wrapper">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50, 100]"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </el-card>
  </div>
</template>

<script>
import { ref, reactive, computed } from 'vue'
import { formatDateTime } from '@/utils/date'

export default {
  name: 'BookingList',
  props: {
    bookings: {
      type: Array,
      default: () => []
    },
    loading: {
      type: Boolean,
      default: false
    },
    showApprovalActions: {
      type: Boolean,
      default: false
    },
    hideSearch: {
      type: Boolean,
      default: false
    }
  },
  emits: ['refresh', 'view', 'cancel', 'approve', 'reject', 'early-return', 'start-usage'],
  setup(props, { emit }) {
    // 响应式数据
    const currentPage = ref(1)
    const pageSize = ref(10)
    const total = ref(0)
    
    const searchForm = reactive({
      equipment_name: '',
      status: '',
      date_range: []
    })
    
    // 计算属性
    const filteredBookings = computed(() => {
      let result = props.bookings
      
      if (searchForm.equipment_name) {
        result = result.filter(booking => 
          booking.equipment_name?.includes(searchForm.equipment_name)
        )
      }
      
      if (searchForm.status) {
        result = result.filter(booking => booking.status === searchForm.status)
      }
      
      if (searchForm.date_range && searchForm.date_range.length === 2) {
        const [startDate, endDate] = searchForm.date_range
        result = result.filter(booking => {
          const bookingDate = new Date(booking.start_time)
          return bookingDate >= startDate && bookingDate <= endDate
        })
      }
      
      total.value = result.length
      return result
    })
    
    // 方法
    const getStatusType = (status) => {
      const statusMap = {
        'PENDING': 'warning',
        'APPROVED': 'success',
        'REJECTED': 'danger',
        'COMPLETED': 'info',
        'CANCELLED': 'info'
      }
      return statusMap[status] || 'primary'  // 确保返回有效的type值
    }
    
    const getStatusText = (status) => {
      const statusMap = {
        'PENDING': '待审批',
        'APPROVED': '已通过',
        'REJECTED': '已拒绝',
        'COMPLETED': '已完成',
        'CANCELLED': '已取消'
      }
      return statusMap[status] || '未知'
    }

    const getUsageStatusType = (usageStatus) => {
      const statusMap = {
        'NOT_STARTED': 'info',
        'STARTED': 'warning',
        'IN_USE': 'success',
        'COMPLETED': 'info',
        'EARLY_RETURNED': 'warning'
      }
      return statusMap[usageStatus] || 'info'
    }

    const getUsageStatusText = (usageStatus) => {
      const statusMap = {
        'NOT_STARTED': '未开始',
        'STARTED': '已开始',
        'IN_USE': '使用中',
        'COMPLETED': '已完成',
        'EARLY_RETURNED': '已归还'
      }
      return statusMap[usageStatus] || '未知'
    }
    
    const calculateDuration = (startTime, endTime) => {
      const start = new Date(startTime)
      const end = new Date(endTime)
      const diffMs = end - start
      const diffHours = Math.round(diffMs / (1000 * 60 * 60) * 10) / 10
      return diffHours
    }
    
    const isBookingActive = (booking) => {
      const now = new Date()
      const startTime = new Date(booking.start_time)
      const endTime = new Date(booking.end_time)
      return now >= startTime && now <= endTime
    }
    
    const handleSearch = () => {
      currentPage.value = 1
      emit('refresh')
    }
    
    const handleReset = () => {
      Object.keys(searchForm).forEach(key => {
        if (key === 'date_range') {
          searchForm[key] = []
        } else {
          searchForm[key] = ''
        }
      })
      handleSearch()
    }
    
    const handleSizeChange = (size) => {
      pageSize.value = size
      emit('refresh')
    }
    
    const handleCurrentChange = (page) => {
      currentPage.value = page
      emit('refresh')
    }
    
    return {
      // 响应式数据
      currentPage,
      pageSize,
      total,
      searchForm,
      
      // 计算属性
      filteredBookings,
      
      // 方法
      getStatusType,
      getStatusText,
      getUsageStatusType,
      getUsageStatusText,
      calculateDuration,
      isBookingActive,
      formatDateTime,
      handleSearch,
      handleReset,
      handleSizeChange,
      handleCurrentChange
    }
  }
}
</script>

<style scoped>
.booking-list {
  width: 100%;
}

.search-card {
  margin-bottom: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.list-card {
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.pagination-wrapper {
  display: flex;
  justify-content: center;
  margin-top: 20px;
  padding: 16px 0;
}

.action-buttons {
  display: flex;
  gap: 8px;
  align-items: center;
  flex-wrap: wrap;
}

.action-buttons .el-button {
  margin: 0;
  border-radius: 6px;
  font-weight: 500;
  transition: all 0.3s ease;
}

.action-buttons .el-button:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.status-column {
  display: flex;
  flex-direction: column;
  gap: 2px;
  align-items: flex-start;
}

/* 表格样式优化 */
:deep(.el-table) {
  border-radius: 8px;
  overflow: hidden;
}

:deep(.el-table th) {
  background-color: #f8f9fa;
  color: #495057;
  font-weight: 600;
  border-bottom: 2px solid #e9ecef;
}

:deep(.el-table td) {
  border-bottom: 1px solid #f1f3f4;
}

:deep(.el-table tr:hover > td) {
  background-color: #f8f9fa;
}

/* 分页样式优化 */
:deep(.el-pagination) {
  justify-content: center;
}

:deep(.el-pagination .el-pager li) {
  border-radius: 6px;
  margin: 0 2px;
}

:deep(.el-pagination .btn-prev),
:deep(.el-pagination .btn-next) {
  border-radius: 6px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .action-buttons {
    flex-direction: column;
    align-items: stretch;
  }
  
  .action-buttons .el-button {
    width: 100%;
    margin-bottom: 4px;
  }
  
  .pagination-wrapper {
    padding: 12px 0;
  }
  
  :deep(.el-pagination) {
    flex-wrap: wrap;
    justify-content: center;
  }
}
</style>