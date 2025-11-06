<template>
  <div class="approval-page">
    <el-card class="header-card">
      <h2>预约审批管理</h2>
      <p>审批待处理的设备预约申请</p>
    </el-card>

    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-number">{{ stats.pending }}</div>
            <div class="stat-label">待审批</div>
          </div>
          <el-icon class="stat-icon pending"><Clock /></el-icon>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-number">{{ stats.approved }}</div>
            <div class="stat-label">今日已通过</div>
          </div>
          <el-icon class="stat-icon approved"><Check /></el-icon>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-number">{{ stats.rejected }}</div>
            <div class="stat-label">今日已拒绝</div>
          </div>
          <el-icon class="stat-icon rejected"><Close /></el-icon>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-number">{{ stats.total }}</div>
            <div class="stat-label">总处理数</div>
          </div>
          <el-icon class="stat-icon total"><Document /></el-icon>
        </el-card>
      </el-col>
    </el-row>

    <!-- 筛选区域 -->
    <el-card class="filter-card">
      <el-form :model="filterForm" inline>
        <el-form-item label="申请人">
          <el-input v-model="filterForm.applicant" placeholder="请输入申请人姓名" clearable />
        </el-form-item>
        <el-form-item label="设备名称">
          <el-input v-model="filterForm.equipment" placeholder="请输入设备名称" clearable />
        </el-form-item>
        <el-form-item label="申请时间">
          <el-date-picker v-model="filterForm.dateRange" type="daterange" range-separator="至" start-placeholder="开始日期" end-placeholder="结束日期" />
        </el-form-item>
        <el-form-item label="紧急程度">
          <el-select v-model="filterForm.priority" placeholder="请选择" clearable>
            <el-option label="普通" value="normal" />
            <el-option label="紧急" value="urgent" />
            <el-option label="非常紧急" value="critical" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleFilter">筛选</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 审批列表 -->
    <el-card class="list-card">
      <template #header>
        <div class="card-header">
          <span>待审批列表</span>
          <el-button type="primary" @click="handleBatchApprove" :disabled="!selectedRows.length">批量通过</el-button>
        </div>
      </template>
      
      <el-table :data="approvalList" :loading="loading" @selection-change="handleSelectionChange" stripe>
        <el-table-column type="selection" width="55" />
        <el-table-column prop="booking_id" label="预约编号" width="120" />
        <el-table-column prop="user_name" label="申请人" width="100" />
        <el-table-column label="设备/实验室" min-width="150">
          <template #default="{ row }">
            {{ row.equipment_name || row.laboratory_name }}
          </template>
        </el-table-column>
        <el-table-column prop="start_time" label="预约时间" width="300">
          <template #default="{ row }">
            {{ formatDateTime(row.start_time) }} - {{ formatDateTime(row.end_time) }}
          </template>
        </el-table-column>
        <el-table-column label="时长" width="80">
          <template #default="{ row }">
            {{ row.duration_hours || calculateDuration(row.start_time, row.end_time) }}小时
          </template>
        </el-table-column>
        <el-table-column prop="project_description" label="项目描述" min-width="120" show-overflow-tooltip />
        <el-table-column prop="supervisor_name" label="指导教师" width="100" />
        <el-table-column prop="created_at" label="申请时间" width="150">
          <template #default="{ row }">
            {{ formatDateTime(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="220" fixed="right">
          <template #default="{ row }">
            <div class="action-buttons">
              <el-button type="primary" size="small" @click="handleView(row)">查看详情</el-button>
              <el-button type="success" size="small" @click="handleApprove(row)">通过</el-button>
              <el-button type="danger" size="small" @click="handleReject(row)">拒绝</el-button>
            </div>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-wrapper">
        <el-pagination v-model:current-page="currentPage" v-model:page-size="pageSize" :page-sizes="[10, 20, 50]" :total="total" layout="total, sizes, prev, pager, next, jumper" @size-change="handleSizeChange" @current-change="handleCurrentChange" />
      </div>
    </el-card>

    <!-- 审批详情对话框 -->
    <el-dialog v-model="detailVisible" title="预约详情" width="600px">
      <div v-if="currentRecord" class="detail-content">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="预约编号">{{ currentRecord.booking_id }}</el-descriptions-item>
          <el-descriptions-item label="申请人">{{ currentRecord.user_name }}</el-descriptions-item>
          <el-descriptions-item label="项目名称">{{ currentRecord.project_name }}</el-descriptions-item>
          <el-descriptions-item label="指导教师">{{ currentRecord.supervisor_name }}</el-descriptions-item>
          <el-descriptions-item label="设备/实验室">{{ currentRecord.equipment_name || currentRecord.laboratory_name }}</el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="currentRecord.status === 'PENDING' ? 'warning' : 'success'">
              {{ currentRecord.status === 'PENDING' ? '待审批' : currentRecord.status }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="预约时间" :span="2">
            {{ formatDateTime(currentRecord.start_time) }} - {{ formatDateTime(currentRecord.end_time) }}
          </el-descriptions-item>
          <el-descriptions-item label="项目描述" :span="2">{{ currentRecord.project_description }}</el-descriptions-item>
          <el-descriptions-item label="申请时间">{{ formatDateTime(currentRecord.created_at) }}</el-descriptions-item>
          <el-descriptions-item label="安全协议">{{ currentRecord.safety_agreement_signed ? '已签署' : '未签署' }}</el-descriptions-item>
        </el-descriptions>
      </div>
      <template #footer>
        <el-button @click="detailVisible = false">关闭</el-button>
        <el-button type="success" @click="handleApprove(currentRecord)">通过</el-button>
        <el-button type="danger" @click="handleReject(currentRecord)">拒绝</el-button>
      </template>
    </el-dialog>

    <!-- 拒绝原因对话框 -->
    <el-dialog v-model="rejectVisible" title="拒绝原因" width="500px">
      <el-form :model="rejectForm" label-width="80px">
        <el-form-item label="拒绝原因" required>
          <el-select v-model="rejectForm.reason" placeholder="请选择拒绝原因">
            <el-option 
              v-for="(label, value) in REJECT_REASON_LABELS" 
              :key="value" 
              :label="label" 
              :value="value" 
            />
          </el-select>
        </el-form-item>
        <el-form-item label="详细说明">
          <el-input v-model="rejectForm.comment" type="textarea" :rows="3" placeholder="请输入详细说明" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="rejectVisible = false">取消</el-button>
        <el-button type="danger" @click="confirmReject">确认拒绝</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Clock, Check, Close, Document } from '@element-plus/icons-vue'
import { formatDateTime } from '@/utils/date'
import api from '@/utils/api'
import { REJECT_REASONS, REJECT_REASON_LABELS } from '@/config/constants'

export default {
  name: 'Approval',
  components: { Clock, Check, Close, Document },
  setup() {
    const loading = ref(false)
    const currentPage = ref(1)
    const pageSize = ref(10)
    const total = ref(0)
    const selectedRows = ref([])
    const detailVisible = ref(false)
    const rejectVisible = ref(false)
    const currentRecord = ref(null)

    const stats = reactive({ pending: 0, approved: 0, rejected: 0, total: 0 })
    const filterForm = reactive({ applicant: '', equipment: '', dateRange: [], priority: '' })
    const rejectForm = reactive({ reason: '', comment: '' })
    const approvalList = ref([])

    const calculateDuration = (start, end) => Math.round((new Date(end) - new Date(start)) / (1000 * 60 * 60) * 10) / 10
    const getPriorityType = (priority) => ({ normal: '', urgent: 'warning', critical: 'danger' }[priority] || '')
    const getPriorityText = (priority) => ({ normal: '普通', urgent: '紧急', critical: '非常紧急' }[priority] || '普通')

    const loadData = async () => {
      loading.value = true
      try {
        const params = { page: currentPage.value, page_size: pageSize.value }
        if (filterForm.applicant) params.user__real_name__icontains = filterForm.applicant
        if (filterForm.equipment) {
          // 同时搜索设备和实验室
          params.search = filterForm.equipment
        }
        if (filterForm.dateRange?.length === 2) {
          params.created_at__gte = filterForm.dateRange[0]
          params.created_at__lte = filterForm.dateRange[1]
        }

        const response = await api.get('/approval/pending/', { params })
        approvalList.value = response.data.results || response.data
        total.value = response.data.count || response.data.length || 0
        
        // 获取统计数据
        try {
          const statsResponse = await api.get('/approval/stats/')
          Object.assign(stats, statsResponse.data)
        } catch (statsError) {
          console.warn('获取统计数据失败:', statsError)
          // 统计数据失败不影响主要功能
        }
      } catch (error) {
        console.error('加载审批数据失败:', error)
        ElMessage.error('加载数据失败，请稍后重试')
        approvalList.value = []
        total.value = 0
      } finally {
        loading.value = false
      }
    }

    const handleFilter = () => { currentPage.value = 1; loadData() }
    const handleReset = () => { Object.keys(filterForm).forEach(key => filterForm[key] = key === 'dateRange' ? [] : ''); handleFilter() }
    const handleSelectionChange = (selection) => selectedRows.value = selection
    const handleSizeChange = (size) => { pageSize.value = size; loadData() }
    const handleCurrentChange = (page) => { currentPage.value = page; loadData() }
    const handleView = (row) => { currentRecord.value = row; detailVisible.value = true }

    const handleApprove = async (row) => {
      try {
        await ElMessageBox.confirm('确认通过此预约申请？', '确认操作', { type: 'warning' })
        await api.post(`/approval/${row.id}/approve/`, { action: 'APPROVE', comment: '审批通过' })
        ElMessage.success('审批通过')
        loadData()
      } catch (error) {
        if (error.response) {
          ElMessage.error(error.response.data.error || '审批失败')
        }
      }
    }

    const handleReject = (row) => {
      currentRecord.value = row
      rejectForm.reason = ''
      rejectForm.comment = ''
      rejectVisible.value = true
    }

    const confirmReject = async () => {
      if (!rejectForm.reason) return ElMessage.warning('请选择拒绝原因')
      try {
        const comment = `拒绝原因: ${rejectForm.reason}${rejectForm.comment ? '\n详细说明: ' + rejectForm.comment : ''}`
        await api.post(`/approval/${currentRecord.value.id}/approve/`, { 
          action: 'REJECT', 
          comment: comment 
        })
        ElMessage.success('已拒绝申请')
        rejectVisible.value = false
        detailVisible.value = false
        loadData()
      } catch (error) {
        if (error.response) {
          ElMessage.error(error.response.data.error || '拒绝操作失败')
        }
      }
    }

    const handleBatchApprove = async () => {
      try {
        await ElMessageBox.confirm(`确认批量通过选中的 ${selectedRows.value.length} 个申请？`, '批量操作', { type: 'warning' })
        const promises = selectedRows.value.map(row => 
          api.post(`/approval/${row.id}/approve/`, { action: 'APPROVE', comment: '批量审批通过' })
        )
        await Promise.all(promises)
        ElMessage.success('批量审批完成')
        selectedRows.value = []
        loadData()
      } catch (error) {
        ElMessage.error('批量审批失败，请检查权限或网络连接')
      }
    }

    onMounted(loadData)

    return {
      loading, currentPage, pageSize, total, selectedRows, detailVisible, rejectVisible, currentRecord,
      stats, filterForm, rejectForm, approvalList,
      calculateDuration, getPriorityType, getPriorityText, formatDateTime,
      handleFilter, handleReset, handleSelectionChange, handleSizeChange, handleCurrentChange,
      handleView, handleApprove, handleReject, confirmReject, handleBatchApprove,
      REJECT_REASON_LABELS
    }
  }
}
</script>

<style scoped>
.approval-page { padding: 20px; }
.header-card { margin-bottom: 20px; text-align: center; }
.stats-row { margin-bottom: 20px; }
.stat-card { position: relative; overflow: hidden; }
.stat-content { z-index: 1; position: relative; }
.stat-number { font-size: 32px; font-weight: bold; color: #409eff; }
.stat-label { color: #909399; margin-top: 8px; }
.stat-icon { position: absolute; right: 20px; top: 50%; transform: translateY(-50%); font-size: 40px; opacity: 0.3; }
.stat-icon.pending { color: #e6a23c; }
.stat-icon.approved { color: #67c23a; }
.stat-icon.rejected { color: #f56c6c; }
.stat-icon.total { color: #909399; }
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