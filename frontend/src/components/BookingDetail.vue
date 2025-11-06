<template>
  <div class="booking-detail">
    <el-descriptions :column="2" border>
      <el-descriptions-item label="预约编号">
        {{ booking.id }}
      </el-descriptions-item>
      <el-descriptions-item label="预约状态">
        <el-tag 
          :type="getStatusType(booking.status)"
          size="small"
        >
          {{ getStatusText(booking.status) }}
        </el-tag>
      </el-descriptions-item>
      <el-descriptions-item label="设备名称">
        {{ booking.equipment_name }}
      </el-descriptions-item>
      <el-descriptions-item label="设备型号">
        {{ booking.equipment_model }}
      </el-descriptions-item>
      <el-descriptions-item label="实验室">
        {{ booking.laboratory_name }}
      </el-descriptions-item>
      <el-descriptions-item label="设备位置">
        {{ booking.equipment_location }}
      </el-descriptions-item>
      <el-descriptions-item label="申请人">
        {{ booking.user_name }}
      </el-descriptions-item>
      <el-descriptions-item label="联系方式">
        {{ booking.user_phone || '未提供' }}
      </el-descriptions-item>
      <el-descriptions-item label="开始时间">
        {{ formatDateTime(booking.start_time) }}
      </el-descriptions-item>
      <el-descriptions-item label="结束时间">
        {{ formatDateTime(booking.end_time) }}
      </el-descriptions-item>
      <el-descriptions-item label="使用时长">
        {{ calculateDuration(booking.start_time, booking.end_time) }}小时
      </el-descriptions-item>
      <el-descriptions-item label="申请时间">
        {{ formatDateTime(booking.created_at) }}
      </el-descriptions-item>
      <el-descriptions-item label="使用目的" :span="2">
        {{ booking.purpose || '未填写' }}
      </el-descriptions-item>
      <el-descriptions-item label="备注说明" :span="2">
        {{ booking.notes || '无' }}
      </el-descriptions-item>
    </el-descriptions>

    <!-- 审批历史 -->
    <div v-if="booking.approvals && booking.approvals.length > 0" class="approval-history">
      <h4>审批历史</h4>
      <el-timeline>
        <el-timeline-item
          v-for="approval in booking.approvals"
          :key="approval.id"
          :timestamp="formatDateTime(approval.created_at)"
          :type="getApprovalType(approval.status)"
        >
          <div class="approval-item">
            <div class="approval-header">
              <span class="approver">{{ approval.approver?.real_name }}</span>
              <el-tag 
                :type="getApprovalType(approval.status)"
                size="small"
              >
                {{ getApprovalText(approval.status) }}
              </el-tag>
            </div>
            <div v-if="approval.comment" class="approval-comment">
              {{ approval.comment }}
            </div>
          </div>
        </el-timeline-item>
      </el-timeline>
    </div>

    <!-- 使用记录 -->
    <div v-if="booking.usage_records && booking.usage_records.length > 0" class="usage-records">
      <h4>使用记录</h4>
      <el-table :data="booking.usage_records" stripe>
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
        <el-table-column prop="duration" label="实际时长" width="100">
          <template #default="{ row }">
            {{ calculateDuration(row.start_time, row.end_time) }}小时
          </template>
        </el-table-column>
        <el-table-column prop="notes" label="使用说明" min-width="200" />
      </el-table>
    </div>

    <!-- 附件文件 -->
    <div v-if="booking.attachments && booking.attachments.length > 0" class="attachments">
      <h4>相关附件</h4>
      <div class="attachment-list">
        <div 
          v-for="attachment in booking.attachments"
          :key="attachment.id"
          class="attachment-item"
        >
          <el-link 
            :href="attachment.file_url"
            target="_blank"
            type="primary"
          >
            <el-icon><Document /></el-icon>
            {{ attachment.file_name }}
          </el-link>
          <span class="file-size">{{ formatFileSize(attachment.file_size) }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { Document } from '@element-plus/icons-vue'
import { formatDateTime } from '@/utils/date'

export default {
  name: 'BookingDetail',
  components: {
    Document
  },
  props: {
    booking: {
      type: Object,
      required: true
    }
  },
  setup() {
    // 方法
    const getStatusType = (status) => {
      const statusMap = {
        'PENDING': 'warning',
        'APPROVED': 'success',
        'REJECTED': 'danger',
        'COMPLETED': 'info',
        'CANCELLED': 'info'
      }
      return statusMap[status] || 'info'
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
    
    const getApprovalType = (status) => {
      const statusMap = {
        'APPROVED': 'success',
        'REJECTED': 'danger',
        'PENDING': 'warning'
      }
      return statusMap[status] || 'info'
    }
    
    const getApprovalText = (status) => {
      const statusMap = {
        'APPROVED': '通过',
        'REJECTED': '拒绝',
        'PENDING': '待处理'
      }
      return statusMap[status] || '未知'
    }
    
    const calculateDuration = (startTime, endTime) => {
      if (!startTime || !endTime) return 0
      const start = new Date(startTime)
      const end = new Date(endTime)
      const diffMs = end - start
      const diffHours = Math.round(diffMs / (1000 * 60 * 60) * 10) / 10
      return diffHours
    }
    
    const formatFileSize = (bytes) => {
      if (!bytes) return '0 B'
      const k = 1024
      const sizes = ['B', 'KB', 'MB', 'GB']
      const i = Math.floor(Math.log(bytes) / Math.log(k))
      return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
    }
    
    return {
      // 方法
      getStatusType,
      getStatusText,
      getApprovalType,
      getApprovalText,
      calculateDuration,
      formatDateTime,
      formatFileSize
    }
  }
}
</script>

<style scoped>
.booking-detail {
  padding: 20px 0;
}

.approval-history,
.usage-records,
.attachments {
  margin-top: 30px;
}

.approval-history h4,
.usage-records h4,
.attachments h4 {
  margin-bottom: 15px;
  color: #303133;
  font-size: 16px;
}

.approval-item {
  padding: 10px 0;
}

.approval-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 5px;
}

.approver {
  font-weight: 500;
  color: #303133;
}

.approval-comment {
  color: #606266;
  font-size: 14px;
  margin-top: 5px;
}

.attachment-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.attachment-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px;
  background: #f5f7fa;
  border-radius: 4px;
}

.file-size {
  color: #909399;
  font-size: 12px;
}
</style>