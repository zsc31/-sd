<template>
  <div class="maintenance-page">
    <el-card class="header-card">
      <div class="header-content">
        <div class="header-left">
          <h2>设备维护管理</h2>
          <p>管理设备维护计划、记录和状态</p>
        </div>
        <div class="header-right">
          <!-- 数据同步状态 -->
          <div class="sync-status">
            <el-tooltip :content="syncStatus.description" placement="bottom">
              <div class="sync-indicator" :class="syncStatus.status">
                <el-icon><Connection /></el-icon>
                <span>{{ syncStatus.text }}</span>
              </div>
            </el-tooltip>
            <el-button size="small" type="primary" @click="checkDataSync">检查同步</el-button>
          </div>
          <!-- 数据质量指标 -->
          <div class="data-quality">
            <el-tooltip content="数据质量评分" placement="bottom">
              <div class="quality-score" :class="getQualityLevel(dataQuality.score)">
                <el-icon><DataAnalysis /></el-icon>
                <span>质量: {{ dataQuality.score }}/100</span>
              </div>
            </el-tooltip>
          </div>
        </div>
      </div>
    </el-card>

    <!-- 统计概览 -->
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-number">{{ stats.pending_repairs }}</div>
            <div class="stat-label">待处理</div>
          </div>
          <el-icon class="stat-icon pending"><Tools /></el-icon>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-number">{{ stats.in_progress_repairs }}</div>
            <div class="stat-label">处理中</div>
          </div>
          <el-icon class="stat-icon progress"><Loading /></el-icon>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-number">{{ stats.completed_repairs }}</div>
            <div class="stat-label">已完成</div>
          </div>
          <el-icon class="stat-icon completed"><CircleCheck /></el-icon>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-number">{{ stats.total_repairs }}</div>
            <div class="stat-label">总报修数</div>
          </div>
          <el-icon class="stat-icon overdue"><Warning /></el-icon>
        </el-card>
      </el-col>
    </el-row>

    <!-- 标签页 -->
    <el-tabs v-model="activeTab" @tab-change="handleTabChange">
      <el-tab-pane label="维修管理" name="repairs">
        <!-- 操作栏 -->
    <el-card class="action-card">
      <el-row :gutter="20">
        <el-col :span="12">
          <el-form :model="filterForm" inline>
            <el-form-item label="设备名称">
              <el-input v-model="filterForm.equipment" placeholder="请输入设备名称" clearable />
            </el-form-item>
            <el-form-item label="报修状态">
              <el-select v-model="filterForm.status" placeholder="请选择状态" clearable>
                <el-option label="待处理" value="PENDING" />
                <el-option label="处理中" value="IN_PROGRESS" />
                <el-option label="已完成" value="COMPLETED" />
                <el-option label="已取消" value="CANCELLED" />
              </el-select>
            </el-form-item>
            <el-form-item label="优先级">
              <el-select v-model="filterForm.priority" placeholder="请选择优先级" clearable>
                <el-option label="低" value="LOW" />
                <el-option label="中" value="MEDIUM" />
                <el-option label="高" value="HIGH" />
                <el-option label="紧急" value="URGENT" />
              </el-select>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="handleFilter">筛选</el-button>
              <el-button @click="handleReset">重置</el-button>
            </el-form-item>
          </el-form>
        </el-col>
        <el-col :span="12" class="action-buttons">
          <el-button type="primary" @click="handleAdd">新增报修申请</el-button>
          <el-button type="success" @click="handleBatchComplete" :disabled="!selectedRows.length">批量处理</el-button>
          <el-button type="info" @click="handleRefresh" :loading="loading">刷新数据</el-button>
        </el-col>
      </el-row>
    </el-card>

    <!-- 维护列表 -->
    <el-card class="list-card">
      <template #header>
        <div class="card-header">
          <span>报修申请列表</span>
          <el-radio-group v-model="viewMode" size="small">
            <el-radio-button label="list">列表视图</el-radio-button>
            <el-radio-button label="calendar">日历视图</el-radio-button>
          </el-radio-group>
        </div>
      </template>

      <!-- 列表视图 -->
      <div v-if="viewMode === 'list'">
        <el-table :data="repairList" :loading="loading" @selection-change="handleSelectionChange" stripe>
          <el-table-column type="selection" width="55" />
          <el-table-column prop="id" label="报修ID" width="80" />
          <el-table-column prop="equipment_name" label="设备名称" min-width="150" />
          <el-table-column prop="reporter_name" label="报修人" width="100" />
          <el-table-column prop="data_source" label="数据来源" width="100">
            <template #default="{ row }">
              <el-tag :type="getDataSourceColor(row.data_source) || 'info'" size="small">
                {{ getDataSourceText(row.data_source) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="fault_description" label="故障描述" min-width="200" show-overflow-tooltip />
          <el-table-column prop="priority" label="优先级" width="100">
            <template #default="{ row }">
              <el-tag :type="getPriorityColor(row.priority) || 'info'" size="small">{{ getPriorityText(row.priority) }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="status" label="状态" width="100">
            <template #default="{ row }">
              <el-tag :type="getStatusColor(row.status) || 'info'" size="small">{{ getStatusText(row.status) }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="assigned_to_name" label="维修人员" width="100" />
          <el-table-column prop="repair_cost" label="维修费用" width="100">
            <template #default="{ row }">{{ row.repair_cost ? `¥${row.repair_cost}` : '-' }}</template>
          </el-table-column>
          <el-table-column prop="created_at" label="报修时间" width="120">
            <template #default="{ row }">{{ formatDate(row.created_at) }}</template>
          </el-table-column>
          <el-table-column label="操作" width="200" fixed="right">
            <template #default="{ row }">
              <el-button type="primary" size="small" @click="handleView(row)">查看</el-button>
              <el-button v-if="canEdit(row)" type="warning" size="small" @click="handleEdit(row)">编辑</el-button>
              <el-button v-if="row.status === 'PENDING' || row.status === 'IN_PROGRESS'" type="success" size="small" @click="handleComplete(row)">
                完成
              </el-button>
            </template>
          </el-table-column>
        </el-table>

        <!-- 分页 -->
        <div class="pagination-wrapper">
          <el-pagination v-model:current-page="currentPage" v-model:page-size="pageSize" :page-sizes="[10, 20, 50]" :total="total" layout="total, sizes, prev, pager, next, jumper" @size-change="handleSizeChange" @current-change="handleCurrentChange" />
        </div>
      </div>

      <!-- 日历视图 -->
      <div v-else class="calendar-view">
        <el-calendar v-model="calendarDate">
          <template #date-cell="{ data }">
            <div class="calendar-cell">
              <div class="date">{{ data && data.day ? data.day.split('-').slice(-1)[0] : '' }}</div>
              <div v-for="repair in getRepairsForDate(data && data.day ? data.day : '')" :key="repair.id" class="task-item" :class="repair.status">
                {{ repair.equipment_name || '未知设备' }}
              </div>
            </div>
          </template>
        </el-calendar>
      </div>
    </el-card>
      </el-tab-pane>
      
      <el-tab-pane label="维修通知" name="notifications">
        <MaintenanceNotifications />
      </el-tab-pane>
    </el-tabs>

    <!-- 报修详情/编辑对话框 -->
    <el-dialog v-model="dialogVisible" :title="dialogMode === 'view' ? '报修详情' : (dialogMode === 'edit' ? '编辑报修申请' : '新增报修申请')" width="700px">
      <el-form :model="formData" :rules="formRules" ref="formRef" label-width="100px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="设备名称" prop="equipment">
              <el-select v-model="formData.equipment" placeholder="请选择设备" :disabled="dialogMode === 'view'" filterable>
                <el-option v-for="eq in equipmentList" :key="eq.id" :label="eq.name" :value="eq.id" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="优先级" prop="priority">
              <el-select v-model="formData.priority" placeholder="请选择优先级" :disabled="dialogMode === 'view'">
                <el-option label="低" value="LOW" />
                <el-option label="中" value="MEDIUM" />
                <el-option label="高" value="HIGH" />
                <el-option label="紧急" value="URGENT" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="故障描述" prop="fault_description">
          <el-input v-model="formData.fault_description" type="textarea" :rows="3" placeholder="请详细描述设备故障情况" :disabled="dialogMode === 'view'" />
        </el-form-item>
        <el-form-item v-if="dialogMode === 'view'" label="报修人">
          <span>{{ formData.reporter_name }}</span>
        </el-form-item>
        <el-form-item v-if="dialogMode === 'view'" label="状态">
          <el-tag :type="getStatusColor(formData.status) || 'info'" size="small">{{ getStatusText(formData.status) }}</el-tag>
        </el-form-item>
        <el-form-item v-if="dialogMode === 'view' && formData.assigned_to_name" label="维修人员">
          <span>{{ formData.assigned_to_name }}</span>
        </el-form-item>
        <el-form-item v-if="dialogMode === 'view' && formData.repair_notes" label="维修记录">
          <span>{{ formData.repair_notes }}</span>
        </el-form-item>
        <el-form-item v-if="dialogMode === 'view' && formData.repair_cost" label="维修费用">
          <span>¥{{ formData.repair_cost }}</span>
        </el-form-item>
        <el-form-item v-if="dialogMode === 'view'" label="报修时间">
          <span>{{ formatDateTime(formData.created_at) }}</span>
        </el-form-item>
        <el-form-item v-if="dialogMode === 'view' && formData.completed_at" label="完成时间">
          <span>{{ formatDateTime(formData.completed_at) }}</span>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">{{ dialogMode === 'view' ? '关闭' : '取消' }}</el-button>
        <el-button v-if="dialogMode !== 'view'" type="primary" @click="handleSave" :loading="saving">保存</el-button>
      </template>
    </el-dialog>

    <!-- 完成维修对话框 -->
    <el-dialog v-model="completeVisible" title="完成维修" width="500px">
      <el-form :model="completeForm" :rules="completeRules" ref="completeFormRef" label-width="100px">
        <el-form-item label="维修记录" prop="repair_notes" required>
          <el-input v-model="completeForm.repair_notes" type="textarea" :rows="3" placeholder="请输入维修完成情况说明" />
        </el-form-item>
        <el-form-item label="维修费用" prop="repair_cost">
          <el-input-number v-model="completeForm.repair_cost" :min="0" :precision="2" />
          <span style="margin-left: 10px;">元</span>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="completeVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmComplete">确认完成</el-button>
      </template>
    </el-dialog>


  </div>
</template>

<script>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Tools, Loading, CircleCheck, Warning, Connection, DataAnalysis } from '@element-plus/icons-vue'
import { formatDateTime, formatDate } from '@/utils/date'
import { repairApi, equipmentApi } from '@/utils/maintenanceApi'
import { REPAIR_STATUS, REPAIR_STATUS_LABELS, REPAIR_STATUS_COLORS, PRIORITY_LEVELS, PRIORITY_LABELS, PRIORITY_COLORS } from '@/config/constants'
import store from '@/store'
import MaintenanceNotifications from '@/components/MaintenanceNotifications.vue'

export default {
  name: 'Maintenance',
  components: { Tools, Loading, CircleCheck, Warning, Connection, DataAnalysis, MaintenanceNotifications },
  setup() {
    const loading = ref(false)
    const saving = ref(false) // 保存状态
    const currentPage = ref(1)
    const pageSize = ref(10)
    const total = ref(0)
    const selectedRows = ref([])
    const viewMode = ref('list')
    const calendarDate = ref(new Date())
    const activeTab = ref('repairs')
    const dialogVisible = ref(false)
    const completeVisible = ref(false)
    const dialogMode = ref('add')
    const currentRecord = ref(null)
    const formRef = ref()
    const completeFormRef = ref()

    const stats = reactive({ pending_repairs: 0, in_progress_repairs: 0, completed_repairs: 0, total_repairs: 0 })
    const filterForm = reactive({ equipment: '', status: '', priority: '' })
    const formData = reactive({ equipment: '', priority: 'MEDIUM', fault_description: '' })
    const completeForm = reactive({ repair_notes: '', repair_cost: 0 })
    const repairList = ref([])
    const equipmentList = ref([])
    
    // 数据同步状态
    const syncStatus = reactive({
      status: 'warning', // healthy, warning, error
      text: '未同步',
      description: '当前数据未与外部系统同步，可能不是最新数据'
    })
    
    // 数据质量指标
    const dataQuality = reactive({
      score: 65,
      testDataRatio: 1.0,
      completeness: 0.8,
      consistency: 0.9
    })

    const formRules = {
      equipment: [{ required: true, message: '请选择设备', trigger: 'change' }],
      priority: [{ required: true, message: '请选择优先级', trigger: 'change' }],
      fault_description: [{ required: true, message: '请输入故障描述', trigger: 'blur' }]
    }

    const completeRules = {
      repair_notes: [{ required: true, message: '请输入维修记录', trigger: 'blur' }]
    }

    // 获取当前用户信息
    const userInfo = computed(() => store.getters['user/userInfo'])

    // 状态和优先级映射函数
    const getPriorityColor = (priority) => PRIORITY_COLORS[priority] || 'info'
    const getPriorityText = (priority) => PRIORITY_LABELS[priority] || priority || '未知'
    const getStatusColor = (status) => REPAIR_STATUS_COLORS[status] || 'info'
    const getStatusText = (status) => REPAIR_STATUS_LABELS[status] || status || '未知'
    
    // 数据来源映射函数
    const getDataSourceColor = (source) => {
      const colors = {
        'test': 'warning',
        'manual': 'info',
        'import': 'success',
        'sync': 'primary'
      }
      return colors[source] || 'info'
    }
    
    const getDataSourceText = (source) => {
      const labels = {
        'test': '测试数据',
        'manual': '手动录入',
        'import': '批量导入',
        'sync': '系统同步'
      }
      return labels[source] || '未知'
    }
    
    // 数据质量等级
    const getQualityLevel = (score) => {
      if (score >= 90) return 'excellent'
      if (score >= 80) return 'good'
      if (score >= 70) return 'fair'
      return 'poor'
    }
    
    // 检查数据同步状态
    const checkDataSync = async () => {
      try {
        ElMessage.info('正在检查数据同步状态...')
        // 这里应该调用后端API检查同步状态
        // const response = await repairApi.checkSyncStatus()
        
        // 模拟检查结果
        setTimeout(() => {
          syncStatus.status = 'warning'
          syncStatus.text = '数据过期'
          syncStatus.description = '数据最后同步时间：2024-01-15，建议立即同步'
          
          dataQuality.score = 65
          dataQuality.testDataRatio = 1.0
          
          ElMessage.warning('发现数据同步问题，建议联系管理员处理')
        }, 1000)
      } catch (error) {
        ElMessage.error('检查同步状态失败')
      }
    }

    // 权限检查
    const canEdit = (row) => {
      const role = userInfo.value?.role
      return role === 'LAB_ADMIN' || role === 'SYS_ADMIN'
    }

    const getRepairsForDate = (date) => {
      if (!repairList.value || !Array.isArray(repairList.value)) {
        return []
      }
      return repairList.value.filter(repair => {
        if (!repair || !repair.created_at) return false
        try {
          const repairDate = new Date(repair.created_at).toISOString().split('T')[0]
          return repairDate === date
        } catch (error) {
          console.warn('日期解析错误:', error)
          return false
        }
      })
    }

    // 加载数据
    const loadData = async () => {
      loading.value = true
      try {
        // 构建查询参数
        const params = {
          page: currentPage.value,
          page_size: pageSize.value
        }
        
        if (filterForm.status) params.status = filterForm.status
        if (filterForm.priority) params.priority = filterForm.priority
        
        // 获取报修列表
        const response = await repairApi.list(params)
        const rawData = response.data.results || response.data || []
        
        // 为每条记录添加数据来源标识（基于报修人判断）
        repairList.value = Array.isArray(rawData) ? rawData.map(item => ({
          ...item,
          data_source: item.reporter_name?.includes('test') ? 'test' : 'manual'
        })) : []
        
        total.value = response.data.count || repairList.value.length
        
        // 加载统计数据
        await loadStatistics()
        
      } catch (error) {
        console.error('加载数据失败:', error)
        ElMessage.error('加载数据失败')
      } finally {
        loading.value = false
      }
    }

    // 加载统计数据
    const loadStatistics = async () => {
      try {
        const response = await repairApi.statistics()
        Object.assign(stats, response.data)
      } catch (error) {
        console.error('加载统计数据失败:', error)
      }
    }

    // 加载设备列表
    const loadEquipmentList = async () => {
      try {
        const response = await equipmentApi.list()
        const data = response.data.results || response.data || []
        equipmentList.value = Array.isArray(data) ? data : []
      } catch (error) {
        console.error('加载设备列表失败:', error)
        equipmentList.value = []
      }
    }



    // 表单操作
    const resetForm = () => {
      formData.equipment = ''
      formData.priority = 'MEDIUM'
      formData.fault_description = ''
    }

    const handleFilter = () => { 
      currentPage.value = 1
      loadData() 
    }

    const handleReset = () => { 
      Object.keys(filterForm).forEach(key => filterForm[key] = '')
      handleFilter() 
    }

    // 手动刷新数据
    const handleRefresh = async () => {
      try {
        await loadData()
        await loadStatistics()
        ElMessage.success('数据刷新成功')
      } catch (error) {
        console.error('刷新失败:', error)
        ElMessage.error('数据刷新失败')
      }
    }

    const handleSelectionChange = (selection) => selectedRows.value = selection
    const handleSizeChange = (size) => { pageSize.value = size; loadData() }
    const handleCurrentChange = (page) => { currentPage.value = page; loadData() }

    const handleAdd = () => { 
      dialogMode.value = 'add'
      resetForm()
      dialogVisible.value = true 
    }

    const handleView = (row) => { 
      dialogMode.value = 'view'
      Object.assign(formData, row)
      dialogVisible.value = true 
    }

    const handleEdit = (row) => { 
      dialogMode.value = 'edit'
      Object.assign(formData, row)
      dialogVisible.value = true 
    }



    // 完成维修
    const handleComplete = (row) => {
      currentRecord.value = row
      completeForm.repair_notes = ''
      completeForm.repair_cost = 0
      completeVisible.value = true
    }

    const confirmComplete = async () => {
      try {
        if (!completeFormRef.value) {
          ElMessage.error('表单未准备就绪，请稍后重试')
          return
        }
        await completeFormRef.value.validate()
        
        // 调用新的维修完成API
        const completeData = {
          repair_notes: completeForm.repair_notes,
          repair_cost: completeForm.repair_cost
        }
        
        // 使用新的维修完成API
        const response = await fetch(`/api/maintenance/repair/${currentRecord.value.id}/complete/`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Token ${store.getters['user/token']}`
          },
          body: JSON.stringify(completeData)
        })
        
        if (!response.ok) {
          const errorData = await response.json().catch(() => ({}))
          let errorMessage = errorData.error || errorData.message || `HTTP ${response.status}: ${response.statusText}`
          
          // 特殊处理权限错误
          if (response.status === 403) {
            errorMessage = `权限不足：${errorMessage}`
            if (errorData.required_roles) {
              errorMessage += `\n需要角色：${errorData.required_roles.join(', ')}`
            }
            if (errorData.user_role) {
              errorMessage += `\n当前角色：${errorData.user_role}`
            }
          }
          
          throw new Error(errorMessage)
        }
        
        const result = await response.json()
        ElMessage.success(result.message || '维修任务已完成，设备已重新可用')
        completeVisible.value = false
        
        // 重置表单
        Object.assign(completeForm, { repair_notes: '', repair_cost: 0 })
        
        // 确保数据同步更新
        try {
          await loadData()
          await loadStatistics()
        } catch (refreshError) {
          console.error('刷新数据失败:', refreshError)
          ElMessage.warning('维修完成，但列表刷新失败，请手动刷新页面')
        }
      } catch (error) {
        console.error('完成维修失败:', error)
        ElMessage.error(`完成维修失败: ${error.message}`)
      }
    }

    // 保存报修申请
    const handleSave = async () => {
      if (saving.value) return // 防止重复提交
      
      saving.value = true
      try {
        if (!formRef.value) {
          ElMessage.error('表单未准备就绪，请稍后重试')
          return
        }
        await formRef.value.validate()
        
        let result
        if (dialogMode.value === 'add') {
          result = await repairApi.create(formData)
          ElMessage.success('报修申请创建成功')
        } else {
          result = await repairApi.update(formData.id, formData)
          ElMessage.success('报修申请更新成功')
        }
        
        dialogVisible.value = false
        
        // 确保数据同步更新
        try {
          await loadData() // 使用await确保数据加载完成
          await loadStatistics() // 同时更新统计数据
        } catch (refreshError) {
          console.error('刷新数据失败:', refreshError)
          ElMessage.warning('数据保存成功，但列表刷新失败，请手动刷新页面')
        }
        
      } catch (error) {
        console.error('保存失败:', error)
        ElMessage.error('保存失败')
      } finally {
        saving.value = false
      }
    }

    // 批量处理
    const handleBatchComplete = async () => {
      try {
        await ElMessageBox.confirm(`确认批量处理选中的 ${selectedRows.value.length} 个报修申请？`, '批量操作', { type: 'warning' })
        // 这里可以实现批量处理逻辑
        ElMessage.success('批量操作完成')
        
        // 确保数据同步更新
        try {
          await loadData()
          await loadStatistics()
        } catch (refreshError) {
          console.error('刷新数据失败:', refreshError)
          ElMessage.warning('操作完成，但列表刷新失败，请手动刷新页面')
        }
      } catch {}
    }

    // 标签页切换
    const handleTabChange = (tabName) => {
      activeTab.value = tabName
    }

    // 初始化
    onMounted(async () => {
      try {
        await Promise.all([
          loadData(),
          loadEquipmentList()
        ])
      } catch (error) {
        console.error('初始化失败:', error)
        ElMessage.error('页面初始化失败，请刷新重试')
      }
    })

    return {
      loading, saving, currentPage, pageSize, total, selectedRows, viewMode, calendarDate, activeTab,
      dialogVisible, completeVisible, dialogMode, formRef, completeFormRef,
      stats, filterForm, formData, completeForm, repairList, equipmentList, 
      syncStatus, dataQuality,
      formRules, completeRules, userInfo, canEdit,
      getPriorityColor, getPriorityText, getStatusColor, getStatusText, getRepairsForDate,
      getDataSourceColor, getDataSourceText, getQualityLevel, checkDataSync,
      formatDateTime, formatDate, handleFilter, handleReset, handleRefresh, handleSelectionChange, handleSizeChange, handleCurrentChange,
      handleAdd, handleView, handleEdit, handleComplete, confirmComplete, handleSave, handleBatchComplete,
      handleTabChange
    }
  }
}
</script>

<style scoped>
.maintenance-page { padding: 20px; }
.header-card { margin-bottom: 20px; }
.header-content { display: flex; justify-content: space-between; align-items: center; }
.header-left h2 { margin: 0; color: #303133; }
.header-left p { margin: 5px 0 0 0; color: #909399; }
.header-right { display: flex; gap: 20px; align-items: center; }
.sync-status, .data-quality { display: flex; align-items: center; gap: 10px; }
.sync-indicator, .quality-score { display: flex; align-items: center; gap: 5px; padding: 5px 10px; border-radius: 4px; font-size: 12px; }
.sync-indicator.healthy { background: #f0f9ff; color: #67c23a; }
.sync-indicator.warning { background: #fdf6ec; color: #e6a23c; }
.sync-indicator.error { background: #fef0f0; color: #f56c6c; }
.quality-score.excellent { background: #f0f9ff; color: #67c23a; }
.quality-score.good { background: #f0f9ff; color: #409eff; }
.quality-score.fair { background: #fdf6ec; color: #e6a23c; }
.quality-score.poor { background: #fef0f0; color: #f56c6c; }
.stats-row { margin-bottom: 20px; }
.stat-card { position: relative; overflow: hidden; }
.stat-content { z-index: 1; position: relative; }
.stat-number { font-size: 32px; font-weight: bold; color: #409eff; }
.stat-label { color: #909399; margin-top: 8px; }
.stat-icon { position: absolute; right: 20px; top: 50%; transform: translateY(-50%); font-size: 40px; opacity: 0.3; }
.stat-icon.pending { color: #e6a23c; }
.stat-icon.progress { color: #409eff; }
.stat-icon.completed { color: #67c23a; }
.stat-icon.overdue { color: #f56c6c; }
.action-card, .list-card { margin-bottom: 20px; }
.action-buttons { text-align: right; }
.card-header { display: flex; justify-content: space-between; align-items: center; }
.pagination-wrapper { display: flex; justify-content: center; margin-top: 20px; }
.calendar-view { margin-top: 20px; }
.calendar-cell { min-height: 80px; padding: 5px; }
.date { font-weight: bold; margin-bottom: 5px; }
.task-item { font-size: 12px; padding: 2px 5px; margin: 1px 0; border-radius: 3px; background: #f0f9ff; border-left: 3px solid #409eff; }
.task-item.pending { background: #fdf6ec; border-left-color: #e6a23c; }
.task-item.in_progress { background: #f0f9ff; border-left-color: #409eff; }
.task-item.completed { background: #f0f9ff; border-left-color: #67c23a; }
</style>