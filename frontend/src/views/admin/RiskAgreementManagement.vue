<template>
  <div class="risk-agreement-management">
    <el-card>
      <template #header>
        <div class="card-header">
          <h2>风险同意书管理</h2>
          <div class="header-actions">
            <el-button type="primary" @click="showTemplateDialog = true">
              管理模板
            </el-button>
          </div>
        </div>
      </template>

      <!-- 搜索筛选 -->
      <div class="search-section">
        <el-form :model="searchForm" inline>
          <el-form-item label="用户">
            <el-input
              v-model="searchForm.user"
              placeholder="输入用户名或姓名"
              clearable
              style="width: 200px"
            />
          </el-form-item>
          <el-form-item label="设备">
            <el-input
              v-model="searchForm.equipment"
              placeholder="输入设备名称"
              clearable
              style="width: 200px"
            />
          </el-form-item>
          <el-form-item label="签署时间">
            <el-date-picker
              v-model="searchForm.dateRange"
              type="daterange"
              range-separator="至"
              start-placeholder="开始日期"
              end-placeholder="结束日期"
              format="YYYY-MM-DD"
              value-format="YYYY-MM-DD"
              style="width: 240px"
            />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="loadSignatures">搜索</el-button>
            <el-button @click="resetSearch">重置</el-button>
          </el-form-item>
        </el-form>
      </div>

      <!-- 签名记录表格 -->
      <el-table
        v-loading="loading"
        :data="signatures"
        stripe
        style="width: 100%"
      >
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column label="用户" width="120">
          <template #default="{ row }">
            <div>
              <div>{{ row.user.username }}</div>
              <div class="text-secondary">{{ row.user.first_name }} {{ row.user.last_name }}</div>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="设备" width="200">
          <template #default="{ row }">
            <div>
              <div>{{ row.booking.equipment.name }}</div>
              <div class="text-secondary">{{ row.booking.equipment.model }}</div>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="签名" width="120">
          <template #default="{ row }">
            <el-button
              type="primary"
              size="small"
              @click="viewSignature(row)"
            >
              查看签名
            </el-button>
          </template>
        </el-table-column>
        <el-table-column prop="signed_at" label="签署时间" width="160">
          <template #default="{ row }">
            {{ formatDateTime(row.signed_at) }}
          </template>
        </el-table-column>
        <el-table-column label="签署环境" width="200">
          <template #default="{ row }">
            <div>
              <div>IP: {{ row.ip_address }}</div>
              <div class="text-secondary" style="font-size: 12px;">
                {{ row.user_agent.substring(0, 50) }}...
              </div>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120" fixed="right">
          <template #default="{ row }">
            <el-button
              type="danger"
              size="small"
              @click="deleteSignature(row)"
              :disabled="!canDelete"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-container">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50, 100]"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="loadSignatures"
          @current-change="loadSignatures"
        />
      </div>
    </el-card>

    <!-- 签名查看对话框 -->
    <el-dialog
      v-model="signatureDialog.visible"
      title="签名详情"
      width="600px"
    >
      <div v-if="signatureDialog.data" class="signature-detail">
        <div class="detail-info">
          <el-descriptions :column="2" border>
            <el-descriptions-item label="用户">
              {{ signatureDialog.data.user.username }} ({{ signatureDialog.data.user.first_name }} {{ signatureDialog.data.user.last_name }})
            </el-descriptions-item>
            <el-descriptions-item label="设备">
              {{ signatureDialog.data.booking.equipment.name }}
            </el-descriptions-item>
            <el-descriptions-item label="签署时间">
              {{ formatDateTime(signatureDialog.data.signed_at) }}
            </el-descriptions-item>
            <el-descriptions-item label="IP地址">
              {{ signatureDialog.data.ip_address }}
            </el-descriptions-item>
            <el-descriptions-item label="浏览器" span="2">
              {{ signatureDialog.data.user_agent }}
            </el-descriptions-item>
          </el-descriptions>
        </div>
        <div class="signature-image">
          <h4>签名图片</h4>
          <img
            :src="signatureDialog.data.signature_image"
            alt="用户签名"
            style="max-width: 100%; max-height: 300px; border: 1px solid #ddd; border-radius: 4px;"
          />
        </div>
      </div>
    </el-dialog>

    <!-- 模板管理对话框 -->
    <el-dialog
      v-model="showTemplateDialog"
      title="风险同意书模板管理"
      width="800px"
    >
      <div v-if="template" class="template-management">
        <el-form :model="template" label-width="100px">
          <el-form-item label="模板标题">
            <el-input v-model="template.title" />
          </el-form-item>
          <el-form-item label="模板内容">
            <el-input
              v-model="template.content"
              type="textarea"
              :rows="15"
              placeholder="请输入风险同意书内容，支持HTML格式"
            />
          </el-form-item>
          <el-form-item label="是否启用">
            <el-switch v-model="template.is_active" />
          </el-form-item>
        </el-form>
        <div class="template-actions">
          <el-button @click="showTemplateDialog = false">取消</el-button>
          <el-button type="primary" @click="saveTemplate">保存模板</el-button>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useStore } from 'vuex'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '@/utils/api'

// 日期格式化函数
const formatDateTime = (dateString) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit'
  })
}

const store = useStore()

// 响应式数据
const loading = ref(false)
const signatures = ref([])
const currentPage = ref(1)
const pageSize = ref(20)
const total = ref(0)

const searchForm = ref({
  user: '',
  equipment: '',
  dateRange: null
})

const signatureDialog = ref({
  visible: false,
  data: null
})

const showTemplateDialog = ref(false)
const template = ref(null)

// 计算属性
const canDelete = computed(() => {
  const userRole = store.getters['auth/userRole']
  return ['SYS_ADMIN', 'LAB_ADMIN'].includes(userRole)
})

// 方法
const loadSignatures = async () => {
  try {
    loading.value = true
    
    const params = {
      page: currentPage.value,
      page_size: pageSize.value
    }
    
    if (searchForm.value.user) {
      params.user = searchForm.value.user
    }
    if (searchForm.value.equipment) {
      params.equipment = searchForm.value.equipment
    }
    if (searchForm.value.dateRange) {
      params.start_date = searchForm.value.dateRange[0]
      params.end_date = searchForm.value.dateRange[1]
    }
    
    const response = await api.get('/booking/signatures/', { params })
    
    signatures.value = response.data.results
    total.value = response.data.count
    
  } catch (error) {
    console.error('加载签名记录失败:', error)
    ElMessage.error('加载签名记录失败')
  } finally {
    loading.value = false
  }
}

const resetSearch = () => {
  searchForm.value = {
    user: '',
    equipment: '',
    dateRange: null
  }
  currentPage.value = 1
  loadSignatures()
}

const viewSignature = (signature) => {
  signatureDialog.value.data = signature
  signatureDialog.value.visible = true
}

const deleteSignature = async (signature) => {
  try {
    await ElMessageBox.confirm(
      `确认删除用户 ${signature.user.username} 的签名记录？此操作不可恢复。`,
      '确认删除',
      {
        confirmButtonText: '确认删除',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    await api.delete(`/booking/signatures/${signature.id}/delete/`)
    
    ElMessage.success('签名记录删除成功')
    loadSignatures()
    
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除签名记录失败:', error)
      ElMessage.error('删除签名记录失败')
    }
  }
}

const loadTemplate = async () => {
  try {
    const response = await api.get('/booking/risk-agreements/active/')
    template.value = response.data
  } catch (error) {
    console.error('加载模板失败:', error)
    ElMessage.error('加载模板失败')
  }
}

const saveTemplate = async () => {
  try {
    if (template.value.id) {
      await api.put(`/booking/risk-agreements/${template.value.id}/`, template.value)
    } else {
      await api.post('/booking/risk-agreements/', template.value)
    }
    
    ElMessage.success('模板保存成功')
    showTemplateDialog.value = false
    
  } catch (error) {
    console.error('保存模板失败:', error)
    ElMessage.error('保存模板失败')
  }
}

// 生命周期
onMounted(() => {
  loadSignatures()
})

// 监听模板对话框显示
watch(() => showTemplateDialog.value, (visible) => {
  if (visible) {
    loadTemplate()
  }
})
</script>

<style scoped>
.risk-agreement-management {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-header h2 {
  margin: 0;
}

.search-section {
  margin-bottom: 20px;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
}

.text-secondary {
  color: #909399;
  font-size: 12px;
}

.pagination-container {
  margin-top: 20px;
  text-align: center;
}

.signature-detail {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.signature-image h4 {
  margin-bottom: 10px;
}

.template-management {
  padding: 20px 0;
}

.template-actions {
  text-align: center;
  margin-top: 20px;
}
</style>