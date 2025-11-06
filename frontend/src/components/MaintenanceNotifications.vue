<template>
  <div class="maintenance-notifications">
    <!-- 通知统计 -->
    <el-row :gutter="20" class="notification-stats">
      <el-col :span="8">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-number">{{ stats.unread_count }}</div>
            <div class="stat-label">未读通知</div>
          </div>
          <el-icon class="stat-icon unread"><Bell /></el-icon>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-number">{{ stats.repair_requests }}</div>
            <div class="stat-label">维修请求</div>
          </div>
          <el-icon class="stat-icon repair"><Tools /></el-icon>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-number">{{ stats.completed_repairs }}</div>
            <div class="stat-label">完成通知</div>
          </div>
          <el-icon class="stat-icon completed"><CircleCheck /></el-icon>
        </el-card>
      </el-col>
    </el-row>

    <!-- 操作栏 -->
    <el-card class="action-card">
      <el-row :gutter="20">
        <el-col :span="16">
          <el-form :model="filterForm" inline>
            <el-form-item label="通知类型">
              <el-select v-model="filterForm.notification_type" placeholder="请选择类型" clearable>
                <el-option label="维修请求" value="NEW_REPAIR" />
                <el-option label="维修完成" value="REPAIR_COMPLETED" />
                <el-option label="设备故障" value="EQUIPMENT_FAULT" />
              </el-select>
            </el-form-item>
            <el-form-item label="状态">
              <el-select v-model="filterForm.is_read" placeholder="请选择状态" clearable>
                <el-option label="未读" :value="false" />
                <el-option label="已读" :value="true" />
              </el-select>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="handleFilter">筛选</el-button>
              <el-button @click="handleReset">重置</el-button>
            </el-form-item>
          </el-form>
        </el-col>
        <el-col :span="8" class="action-buttons">
          <el-button type="success" @click="handleMarkAllRead" :disabled="!hasUnreadNotifications">
            全部标记已读
          </el-button>
          <el-button type="info" @click="handleRefresh" :loading="loading">
            刷新
          </el-button>
        </el-col>
      </el-row>
    </el-card>

    <!-- 通知列表 -->
    <el-card class="notification-list">
      <template #header>
        <div class="card-header">
          <span>维修通知</span>
          <el-badge :value="stats.unread_count" :hidden="stats.unread_count === 0">
            <el-icon><Bell /></el-icon>
          </el-badge>
        </div>
      </template>

      <el-table 
        :data="notificationList" 
        :loading="loading"
        @row-click="handleRowClick"
        stripe
      >
        <el-table-column width="60">
          <template #default="{ row }">
            <el-icon v-if="!row.is_read" class="unread-indicator"><CircleFilled /></el-icon>
          </template>
        </el-table-column>
        
        <el-table-column prop="notification_type" label="类型" width="120">
          <template #default="{ row }">
            <el-tag :type="getNotificationTypeColor(row.notification_type) || 'info'" size="small">
              {{ getNotificationTypeText(row.notification_type) }}
            </el-tag>
          </template>
        </el-table-column>
        
        <el-table-column prop="title" label="标题" min-width="200" />
        
        <el-table-column prop="message" label="内容" min-width="300" show-overflow-tooltip />
        
        <el-table-column prop="equipment_name" label="相关设备" width="150" />
        
        <el-table-column prop="created_at" label="时间" width="150">
          <template #default="{ row }">
            {{ formatDateTime(row.created_at) }}
          </template>
        </el-table-column>
        
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button 
              v-if="!row.is_read"
              type="primary" 
              size="small" 
              @click.stop="handleMarkRead(row)"
            >
              标记已读
            </el-button>
            <el-button 
              type="info" 
              size="small" 
              @click.stop="handleViewDetail(row)"
            >
              查看详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-wrapper">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50]"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </el-card>

    <!-- 通知详情对话框 -->
    <el-dialog 
      v-model="detailVisible" 
      title="通知详情"
      width="600px"
    >
      <div v-if="currentNotification" class="notification-detail">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="通知类型">
            <el-tag :type="getNotificationTypeColor(currentNotification.notification_type)">
              {{ getNotificationTypeText(currentNotification.notification_type) }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="currentNotification.is_read ? 'success' : 'warning'">
              {{ currentNotification.is_read ? '已读' : '未读' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="相关设备">
            {{ currentNotification.repair_request?.equipment_name || '无' }}
          </el-descriptions-item>
          <el-descriptions-item label="创建时间">
            {{ formatDateTime(currentNotification.created_at) }}
          </el-descriptions-item>
          <el-descriptions-item label="标题" :span="2">
            {{ currentNotification.title }}
          </el-descriptions-item>
          <el-descriptions-item label="详细内容" :span="2">
            <div class="notification-content">
              {{ currentNotification.content }}
            </div>
          </el-descriptions-item>
        </el-descriptions>
      </div>
      
      <template #footer>
        <el-button @click="detailVisible = false">关闭</el-button>
        <el-button 
          v-if="currentNotification && !currentNotification.is_read"
          type="primary" 
          @click="handleMarkReadAndClose"
        >
          标记已读并关闭
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Bell, Tools, CircleCheck, CircleFilled } from '@element-plus/icons-vue'
import { formatDateTime } from '@/utils/date'
import { useStore } from 'vuex'

export default {
  name: 'MaintenanceNotifications',
  components: {
    Bell,
    Tools,
    CircleCheck,
    CircleFilled
  },
  setup() {
    const store = useStore()
    const loading = ref(false)
    const currentPage = ref(1)
    const pageSize = ref(10)
    const total = ref(0)
    const detailVisible = ref(false)
    const currentNotification = ref(null)
    
    const stats = reactive({
      unread_count: 0,
      repair_requests: 0,
      completed_repairs: 0
    })
    
    const filterForm = reactive({
      notification_type: '',
      is_read: null
    })
    
    const notificationList = ref([])
    
    const hasUnreadNotifications = computed(() => {
      return notificationList.value.some(n => !n.is_read)
    })
    
    // 获取通知类型颜色
    const getNotificationTypeColor = (type) => {
      const colorMap = {
        'NEW_REPAIR': 'warning',
        'REPAIR_COMPLETED': 'success',
        'EQUIPMENT_FAULT': 'danger'
      }
      return colorMap[type] || 'info'
    }
    
    // 获取通知类型文本
    const getNotificationTypeText = (type) => {
      const textMap = {
        'NEW_REPAIR': '维修请求',
        'REPAIR_COMPLETED': '维修完成',
        'EQUIPMENT_FAULT': '设备故障'
      }
      return textMap[type] || type || '未知'
    }
    
    // 加载通知列表
    const loadNotifications = async () => {
      try {
        loading.value = true
        const params = {
          page: currentPage.value,
          page_size: pageSize.value,
          ...filterForm
        }
        
        const response = await fetch('/api/maintenance/notifications/', {
          method: 'GET',
          headers: {
            'Authorization': `Token ${store.getters['user/token']}`,
            'Content-Type': 'application/json'
          }
        })
        
        if (!response.ok) {
          throw new Error('获取通知失败')
        }
        
        const data = await response.json()
        notificationList.value = data.notifications || []
        total.value = data.notifications?.length || 0
        
        // 更新统计信息
        stats.unread_count = data.unread_count || 0
        stats.repair_requests = notificationList.value.filter(n => n.notification_type === 'NEW_REPAIR').length
        stats.completed_repairs = notificationList.value.filter(n => n.notification_type === 'REPAIR_COMPLETED').length
        
      } catch (error) {
        console.error('加载通知失败:', error)
        ElMessage.error('加载通知失败')
      } finally {
        loading.value = false
      }
    }
    
    // 标记单个通知为已读
    const handleMarkRead = async (notification) => {
      try {
        const response = await fetch(`/api/maintenance/notifications/${notification.id}/mark-read/`, {
          method: 'POST',
          headers: {
            'Authorization': `Token ${store.getters['user/token']}`,
            'Content-Type': 'application/json'
          }
        })
        
        if (!response.ok) {
          throw new Error('标记已读失败')
        }
        
        notification.is_read = true
        stats.unread_count = Math.max(0, stats.unread_count - 1)
        ElMessage.success('已标记为已读')
        
      } catch (error) {
        console.error('标记已读失败:', error)
        ElMessage.error('标记已读失败')
      }
    }
    
    // 标记所有通知为已读
    const handleMarkAllRead = async () => {
      try {
        await ElMessageBox.confirm(
          '确定要将所有未读通知标记为已读吗？',
          '确认操作',
          {
            confirmButtonText: '确定',
            cancelButtonText: '取消',
            type: 'info'
          }
        )
        
        const response = await fetch('/api/maintenance/notifications/mark-all-read/', {
          method: 'POST',
          headers: {
            'Authorization': `Token ${store.getters['user/token']}`,
            'Content-Type': 'application/json'
          }
        })
        
        if (!response.ok) {
          throw new Error('批量标记已读失败')
        }
        
        notificationList.value.forEach(n => n.is_read = true)
        stats.unread_count = 0
        ElMessage.success('所有通知已标记为已读')
        
      } catch (error) {
        if (error !== 'cancel') {
          console.error('批量标记已读失败:', error)
          ElMessage.error('批量标记已读失败')
        }
      }
    }
    
    // 查看通知详情
    const handleViewDetail = (notification) => {
      currentNotification.value = notification
      detailVisible.value = true
    }
    
    // 标记已读并关闭详情
    const handleMarkReadAndClose = async () => {
      await handleMarkRead(currentNotification.value)
      detailVisible.value = false
    }
    
    // 行点击事件
    const handleRowClick = (row) => {
      if (!row.is_read) {
        handleMarkRead(row)
      }
    }
    
    // 筛选
    const handleFilter = () => {
      currentPage.value = 1
      loadNotifications()
    }
    
    // 重置筛选
    const handleReset = () => {
      Object.keys(filterForm).forEach(key => {
        if (key === 'is_read') {
          filterForm[key] = null
        } else {
          filterForm[key] = ''
        }
      })
      handleFilter()
    }
    
    // 刷新
    const handleRefresh = () => {
      loadNotifications()
    }
    
    // 分页
    const handleSizeChange = (size) => {
      pageSize.value = size
      currentPage.value = 1
      loadNotifications()
    }
    
    const handleCurrentChange = (page) => {
      currentPage.value = page
      loadNotifications()
    }
    
    // 生命周期
    onMounted(() => {
      loadNotifications()
    })
    
    return {
      loading,
      currentPage,
      pageSize,
      total,
      detailVisible,
      currentNotification,
      stats,
      filterForm,
      notificationList,
      hasUnreadNotifications,
      getNotificationTypeColor,
      getNotificationTypeText,
      handleMarkRead,
      handleMarkAllRead,
      handleViewDetail,
      handleMarkReadAndClose,
      handleRowClick,
      handleFilter,
      handleReset,
      handleRefresh,
      handleSizeChange,
      handleCurrentChange,
      formatDateTime
    }
  }
}
</script>

<style scoped>
.maintenance-notifications {
  padding: 20px;
}

.notification-stats {
  margin-bottom: 20px;
}

.stat-card {
  text-align: center;
  position: relative;
  overflow: hidden;
}

.stat-content {
  position: relative;
  z-index: 2;
}

.stat-number {
  font-size: 2.5em;
  font-weight: bold;
  color: #409EFF;
  margin-bottom: 5px;
}

.stat-label {
  color: #666;
  font-size: 14px;
}

.stat-icon {
  position: absolute;
  right: 20px;
  top: 50%;
  transform: translateY(-50%);
  font-size: 3em;
  opacity: 0.1;
  z-index: 1;
}

.stat-icon.unread {
  color: #E6A23C;
}

.stat-icon.repair {
  color: #F56C6C;
}

.stat-icon.completed {
  color: #67C23A;
}

.action-card {
  margin-bottom: 20px;
}

.action-buttons {
  text-align: right;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.unread-indicator {
  color: #E6A23C;
  font-size: 12px;
}

.notification-detail {
  max-height: 60vh;
  overflow-y: auto;
}

.notification-content {
  white-space: pre-wrap;
  line-height: 1.6;
  padding: 10px;
  background-color: #f5f7fa;
  border-radius: 4px;
}

.pagination-wrapper {
  margin-top: 20px;
  text-align: center;
}

:deep(.el-table__row) {
  cursor: pointer;
}

:deep(.el-table__row:hover) {
  background-color: #f5f7fa;
}
</style>