<template>
  <div class="equipment-page">
    <el-card class="header-card">
      <h2>设备与实验室管理</h2>
      <p>管理实验室设备和资源配置</p>
    </el-card>

    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stats-row">
      <el-col :span="8">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-number">{{ stats.total }}</div>
            <div class="stat-label">设备总数</div>
          </div>
          <el-icon class="stat-icon total"><Box /></el-icon>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-number">{{ stats.available }}</div>
            <div class="stat-label">可用设备</div>
          </div>
          <el-icon class="stat-icon available"><Check /></el-icon>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-number">{{ stats.maintenance }}</div>
            <div class="stat-label">维修中</div>
          </div>
          <el-icon class="stat-icon maintenance"><Tools /></el-icon>
        </el-card>
      </el-col>
    </el-row>

    <!-- 标签页切换 -->
    <el-card class="filter-card">
      <div class="tab-buttons">
        <el-button 
          :type="activeTab === 'equipment' ? 'primary' : ''"
          @click="activeTab = 'equipment'"
        >
          设备管理
        </el-button>
        <el-button 
          v-if="canManageEquipment"
          :type="activeTab === 'laboratory' ? 'primary' : ''"
          @click="activeTab = 'laboratory'; handleTabChange('laboratory')"
        >
          实验室管理
        </el-button>
        <div class="tab-actions">
          <el-button 
            type="primary" 
            @click="showAddDialog = true"
            v-if="canManageEquipment && activeTab === 'equipment'"
          >
            <el-icon><Plus /></el-icon>
            添加设备
          </el-button>
          <el-button 
            type="primary" 
            @click="showAddLabDialog = true"
            v-if="canManageEquipment && activeTab === 'laboratory'"
          >
            <el-icon><Plus /></el-icon>
            添加实验室
          </el-button>
          <el-button 
            @click="exportEquipment"
            v-if="activeTab === 'equipment'"
          >
            <el-icon><Download /></el-icon>
            导出
          </el-button>
          <el-button 
            @click="refreshData"
          >
            <el-icon><Refresh /></el-icon>
            刷新
          </el-button>
        </div>
      </div>
    </el-card>

    <!-- 标签页内容 -->
    <div class="tab-content">
      <!-- 设备管理 -->
      <div v-show="activeTab === 'equipment'" class="tab-pane">
        <div class="equipment-layout">
          <!-- 主内容区 -->
          <div class="main-content">
            <!-- 筛选区域 -->
            <el-card class="filter-card">
              <el-form :model="searchForm" inline>
                <el-form-item label="设备名称">
                  <el-input 
                    v-model="searchForm.name" 
                    placeholder="请输入设备名称" 
                    clearable 
                    @input="handleSearch"
                  />
                </el-form-item>
                <el-form-item label="设备分类">
                  <el-select 
                    v-model="searchForm.category" 
                    placeholder="请选择分类" 
                    clearable
                    @change="handleSearch"
                  >
                    <el-option 
                      v-for="category in categories" 
                      :key="category.id"
                      :label="category.name" 
                      :value="category.id"
                    />
                  </el-select>
                </el-form-item>
                <el-form-item label="实验室">
                  <el-select 
                    v-model="searchForm.laboratory" 
                    placeholder="请选择实验室" 
                    clearable
                    @change="handleSearch"
                  >
                    <el-option 
                      v-for="lab in laboratories" 
                      :key="lab.id"
                      :label="lab.name" 
                      :value="lab.id"
                    />
                  </el-select>
                </el-form-item>
                <el-form-item label="设备状态">
                  <el-select 
                    v-model="searchForm.status" 
                    placeholder="请选择状态" 
                    clearable
                    @change="handleSearch"
                  >
                    <el-option 
                      v-for="status in statusOptions" 
                      :key="status.value"
                      :label="status.label" 
                      :value="status.value"
                    />
                  </el-select>
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" @click="handleSearch">筛选</el-button>
                  <el-button @click="handleReset">重置</el-button>
                </el-form-item>
              </el-form>
            </el-card>

            <!-- 设备列表 -->
            <el-card class="list-card">
              <template #header>
                <div class="card-header">
                  <span>设备列表</span>
                  <el-button 
                    type="primary" 
                    @click="showAddDialog = true"
                    v-if="canManageEquipment"
                  >
                    添加设备
                  </el-button>
                </div>
              </template>
              
              <el-table 
                :data="equipmentList" 
                :loading="loading"
                stripe
              >
                <el-table-column prop="name" label="设备名称" min-width="150" />
                <el-table-column prop="model" label="型号" min-width="120" />
                <el-table-column label="分类" width="100">
                  <template #default="{ row }">
                    {{ row.category?.name || '未分类' }}
                  </template>
                </el-table-column>
                <el-table-column label="实验室" min-width="120">
                  <template #default="{ row }">
                    {{ row.laboratory?.name || '未指定' }}
                  </template>
                </el-table-column>
                <el-table-column prop="location" label="位置" width="100" />
                <el-table-column label="状态" width="150">
                  <template #default="{ row }">
                    <div v-if="canManageEquipment" style="display: flex; align-items: center; gap: 8px;">
                      <el-select 
                        :model-value="row.status" 
                        @change="(value) => updateEquipmentStatus(row, value)"
                        size="small"
                        style="width: 100px;"
                      >
                        <el-option label="可用" value="AVAILABLE" />
                        <el-option label="使用中" value="OCCUPIED" />
                        <el-option label="维修中" value="MAINTENANCE" />
                        <el-option label="已禁用" value="DISABLED" />
                      </el-select>
                    </div>
                    <el-tag 
                      v-else
                      :type="getStatusType(row.status)"
                      size="small"
                    >
                      {{ getStatusText(row.status) }}
                    </el-tag>
                  </template>
                </el-table-column>
                <el-table-column prop="price" label="价格" width="100">
                  <template #default="{ row }">
                    ¥{{ row.price?.toLocaleString() || '未知' }}
                  </template>
                </el-table-column>
                <el-table-column prop="purchase_date" label="购买日期" width="120" />
                <el-table-column label="操作" width="360" fixed="right">
                  <template #default="{ row }">
                    <div class="action-buttons">
                      <el-button
                        type="primary"
                        size="small"
                        @click="viewEquipment(row)"
                      >
                        查看
                      </el-button>
                      <el-button
                        type="info"
                        size="small"
                        @click="viewSchedule(row)"
                      >
                        时间表
                      </el-button>
                      <el-button
                        type="warning"
                        size="small"
                        @click="showEquipmentQR(row)"
                      >
                        二维码
                      </el-button>
                      <el-button
                        type="success"
                        size="small"
                        @click="editEquipment(row)"
                        v-if="canManageEquipment"
                      >
                        编辑
                      </el-button>
                      <el-button
                        type="danger"
                        size="small"
                        @click="deleteEquipment(row)"
                        v-if="canManageEquipment"
                      >
                        删除
                      </el-button>
                    </div>
                  </template>
                </el-table-column>
              </el-table>

              <!-- 分页 -->
              <div class="pagination-wrapper">
                <el-pagination
                  v-model:current-page="pagination.current"
                  v-model:page-size="pagination.pageSize"
                  :page-sizes="[10, 20, 50, 100]"
                  :total="pagination.total"
                  layout="total, sizes, prev, pager, next, jumper"
                  @size-change="handleSizeChange"
                  @current-change="handleCurrentChange"
                />
              </div>
            </el-card>
          </div>
        </div>
      </div>

      <!-- 实验室管理 -->
      <div v-show="activeTab === 'laboratory'" class="tab-pane" v-if="canManageEquipment">
        <!-- 实验室列表 -->
        <el-card class="list-card">
          <template #header>
            <div class="card-header">
              <span>实验室列表</span>
              <el-button 
                type="primary" 
                @click="showAddLabDialog = true"
              >
                添加实验室
              </el-button>
            </div>
          </template>
          
          <el-table 
            :data="laboratoryList" 
            :loading="labLoading"
            stripe
          >
            <el-table-column prop="name" label="实验室名称" min-width="150" />
            <el-table-column prop="lab_type" label="类型" width="120">
              <template #default="{ row }">
                {{ getLabTypeText(row.lab_type) }}
              </template>
            </el-table-column>
            <el-table-column prop="location" label="位置" min-width="120" />
            <el-table-column prop="capacity" label="容量" width="80" />
            <el-table-column prop="manager" label="管理员" width="100">
              <template #default="{ row }">
                {{ row.manager?.real_name || '未指定' }}
              </template>
            </el-table-column>
            <el-table-column label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="row.is_active ? 'success' : 'danger'">
                  {{ row.is_active ? '启用' : '禁用' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="280" fixed="right">
              <template #default="{ row }">
                <div class="action-buttons">
                  <el-button type="primary" size="small" @click="editLaboratory(row)">编辑</el-button>
                  <el-button 
                    :type="row.is_active ? 'warning' : 'success'" 
                    size="small" 
                    @click="toggleLabStatus(row)"
                  >
                    {{ row.is_active ? '禁用' : '启用' }}
                  </el-button>
                  <el-button 
                    type="danger" 
                    size="small" 
                    @click="deleteLaboratory(row)"
                  >
                    删除
                  </el-button>
                </div>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </div>
    </div>

    <!-- 添加/编辑设备对话框 -->
    <el-dialog 
      v-model="showAddDialog" 
      :title="editingEquipment ? '编辑设备' : '添加设备'"
      width="600px"
    >
      <el-form 
        :model="equipmentForm" 
        :rules="equipmentRules" 
        ref="equipmentFormRef"
        label-width="100px"
      >
        <el-form-item label="设备名称" prop="name">
          <el-input v-model="equipmentForm.name" />
        </el-form-item>
        <el-form-item label="设备型号" prop="model">
          <el-input v-model="equipmentForm.model" />
        </el-form-item>
        <el-form-item label="序列号" prop="serial_number">
          <el-input v-model="equipmentForm.serial_number" placeholder="请输入设备序列号" />
        </el-form-item>
        <el-form-item label="设备分类" prop="category">
          <el-select v-model="equipmentForm.category" style="width: 100%">
            <el-option 
              v-for="category in categories" 
              :key="category.id"
              :label="category.name" 
              :value="category.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="实验室" prop="laboratory_name_input">
          <el-input 
            v-model="equipmentForm.laboratory_name_input" 
            placeholder="请输入实验室名称"
          />
          <div style="font-size: 12px; color: #909399; margin-top: 4px;">
            如果实验室不存在，系统将自动创建
          </div>
        </el-form-item>
        <el-form-item label="位置" prop="location">
          <el-input v-model="equipmentForm.location" />
        </el-form-item>
        <el-form-item label="价格" prop="price">
          <el-input-number 
            v-model="equipmentForm.price" 
            :min="0" 
            :precision="2"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="购买日期" prop="purchase_date">
          <el-date-picker 
            v-model="equipmentForm.purchase_date"
            type="date"
            style="width: 100%"
            placeholder="请选择购买日期"
          />
        </el-form-item>
        <el-form-item label="设备描述">
          <el-input 
            v-model="equipmentForm.specifications"
            type="textarea"
            :rows="3"
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showAddDialog = false">取消</el-button>
        <el-button type="primary" @click="handleSaveEquipment">
          {{ editingEquipment ? '更新' : '添加' }}
        </el-button>
      </template>
    </el-dialog>

    <!-- 添加/编辑实验室对话框 -->
    <el-dialog 
      v-model="showAddLabDialog" 
      :title="editingLaboratory ? '编辑实验室' : '添加实验室'"
      width="600px"
    >
      <el-form 
        :model="laboratoryForm" 
        :rules="laboratoryRules" 
        ref="laboratoryFormRef"
        label-width="100px"
      >
        <el-form-item label="实验室名称" prop="name">
          <el-input v-model="laboratoryForm.name" />
        </el-form-item>
        <el-form-item label="实验室类型" prop="lab_type">
          <el-select v-model="laboratoryForm.lab_type" style="width: 100%">
            <el-option label="物理实验室" value="PHYSICS" />
            <el-option label="化学实验室" value="CHEMISTRY" />
            <el-option label="生物实验室" value="BIOLOGY" />
            <el-option label="计算机实验室" value="COMPUTER" />
            <el-option label="工程实验室" value="ENGINEERING" />
            <el-option label="其他" value="OTHER" />
          </el-select>
        </el-form-item>
        <el-form-item label="位置" prop="location">
          <el-input v-model="laboratoryForm.location" />
        </el-form-item>
        <el-form-item label="容量" prop="capacity">
          <el-input-number 
            v-model="laboratoryForm.capacity" 
            :min="1" 
            :max="200"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="管理员" prop="manager">
          <el-select v-model="laboratoryForm.manager" style="width: 100%" clearable>
            <el-option 
              v-for="admin in labAdmins" 
              :key="admin.id"
              :label="admin.real_name" 
              :value="admin.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="描述">
          <el-input 
            v-model="laboratoryForm.description"
            type="textarea"
            :rows="3"
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showAddLabDialog = false">取消</el-button>
        <el-button type="primary" @click="handleSaveLaboratory">
          {{ editingLaboratory ? '更新' : '添加' }}
        </el-button>
      </template>
    </el-dialog>

    <!-- 设备预约时间表对话框 -->
    <el-dialog
      v-model="showScheduleDialog"
      title="设备预约时间表"
      width="600px"
    >
      <div v-if="currentSchedule" class="schedule-content">
        <el-card class="schedule-header">
          <h4>{{ currentSchedule.equipment_name }}</h4>
          <p class="schedule-info">查看设备的预约时间段（仅显示未来预约）</p>
        </el-card>

        <el-table
          :data="currentSchedule.bookings || []"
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
              <el-tag :type="getBookingStatusType(row.status)" size="small">
                {{ getBookingStatusText(row.status) }}
              </el-tag>
            </template>
          </el-table-column>
        </el-table>

        <el-empty v-if="!loading && (!currentSchedule.bookings || currentSchedule.bookings.length === 0)"
          description="暂无未来预约" :image-size="80" />
      </div>

      <template #footer>
        <el-button @click="showScheduleDialog = false">关闭</el-button>
      </template>
    </el-dialog>

    <!-- 设备二维码显示对话框 -->
    <el-dialog
      v-model="showQRCodeDialog"
      title="设备二维码"
      width="500px"
    >
      <div class="qr-dialog-content" v-if="currentQREquipment">
        <div class="qr-image-container">
          <!-- 显示真实的二维码图片 -->
          <div v-if="currentQREquipment.qrImage" class="qr-image">
            <img :src="currentQREquipment.qrImage" alt="设备二维码" />
            <p class="qr-tip">请使用微信或手机扫码查看预约信息</p>
          </div>
          <div v-else class="qr-placeholder">
            <el-icon :size="120"><QrCode /></el-icon>
            <p>设备编号：{{ currentQREquipment.code || generateEquipmentCode(currentQREquipment.id) }}</p>
            <p class="qr-tip">请使用微信或手机扫码查看预约信息</p>
          </div>
        </div>
        <div class="qr-info">
          <el-descriptions :column="1" border>
            <el-descriptions-item label="设备名称">{{ currentQREquipment.name }}</el-descriptions-item>
            <el-descriptions-item label="设备编号">{{ currentQREquipment.code || generateEquipmentCode(currentQREquipment.id) }}</el-descriptions-item>
            <el-descriptions-item label="位置">{{ currentQREquipment.location || '未设置' }}</el-descriptions-item>
            <el-descriptions-item label="实验室">{{ currentQREquipment.laboratory?.name || '未指定' }}</el-descriptions-item>
          </el-descriptions>
        </div>
      </div>
      <template #footer>
        <el-button @click="downloadCurrentQR">下载</el-button>
        <el-button @click="printCurrentQR" type="primary">打印</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted } from 'vue'
import { useStore } from 'vuex'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Download, Refresh, Box, Check, Tools, Close, QrCode } from '@element-plus/icons-vue'
import { formatDate } from '@/utils/date'
import api from '@/utils/api'

export default {
  name: 'Equipment',
  components: {
    Plus, Download, Refresh, Box, Check, Tools, Close, QrCode
  },
  setup() {
    const store = useStore()
    const router = useRouter()
    
    // 响应式数据
    const activeTab = ref('equipment')
    const showAddDialog = ref(false)
    const showAddLabDialog = ref(false)
    const showScheduleDialog = ref(false)
    const showQRCodeDialog = ref(false)
    const editingEquipment = ref(null)
    const editingLaboratory = ref(null)
    const currentQREquipment = ref(null)
    const equipmentFormRef = ref(null)
    const laboratoryFormRef = ref(null)
    const labLoading = ref(false)
    const labAdmins = ref([])
    const currentSchedule = ref(null)
    
    const searchForm = reactive({
      name: '',
      category: '',
      laboratory: '',
      status: ''
    })

    const stats = reactive({
      total: 0,
      available: 0,
      maintenance: 0,
      disabled: 0
    })

    const quickFilter = reactive({
      status: '',
      category: ''
    })
    
    const equipmentForm = reactive({
      name: '',
      model: '',
      serial_number: '',
      category: '',
      laboratory_name_input: '',
      location: '',
      price: 0,
      purchase_date: '',
      specifications: ''
    })
    
    const laboratoryForm = reactive({
      name: '',
      lab_type: '',
      location: '',
      capacity: 20,
      manager: null,
      description: ''
    })

    const equipmentRules = {
      name: [{ required: true, message: '请输入设备名称', trigger: 'blur' }],
      model: [{ required: true, message: '请输入设备型号', trigger: 'blur' }],
      serial_number: [{ required: true, message: '请输入设备序列号', trigger: 'blur' }],
      category: [{ required: true, message: '请选择设备分类', trigger: 'change' }],
      laboratory_name_input: [
        { required: true, message: '请输入实验室名称', trigger: 'blur' },
        { min: 2, max: 50, message: '实验室名称长度在 2 到 50 个字符', trigger: 'blur' }
      ],
      location: [{ required: true, message: '请输入设备位置', trigger: 'blur' }],
      purchase_date: [{ required: true, message: '请选择购买日期', trigger: 'change' }]
    }

    const laboratoryRules = {
      name: [{ required: true, message: '请输入实验室名称', trigger: 'blur' }],
      lab_type: [{ required: true, message: '请选择实验室类型', trigger: 'change' }],
      location: [{ required: true, message: '请输入实验室位置', trigger: 'blur' }],
      capacity: [{ required: true, message: '请输入实验室容量', trigger: 'blur' }]
    }
    
    // 计算属性
    const equipmentList = computed(() => store.getters['equipment/equipmentList'] || [])
    const categories = computed(() => {
      const cats = store.getters['equipment/categories'] || []
      console.log('Equipment.vue: categories computed 被调用, 原始数据:', cats)
      const filtered = cats.filter(item => item && item.id && item.name)
      console.log('Equipment.vue: categories computed 过滤后:', filtered)
      return filtered
    })
    const laboratories = computed(() => (store.getters['equipment/laboratories'] || []).filter(item => item))
    const laboratoryList = computed(() => laboratories.value)
    const loading = computed(() => store.getters['equipment/loading'])
    const pagination = computed(() => store.getters['equipment/pagination'])
    const userRole = computed(() => store.getters['user/userInfo']?.role)
    
    const canManageEquipment = computed(() => {
      const role = userRole.value
      const canManage = ['SYS_ADMIN', 'LAB_ADMIN', 'ADMIN'].includes(role)
      console.log('Equipment.vue - 用户角色:', role, '是否可管理设备:', canManage)
      return canManage
    })

    const equipmentStats = computed(() => {
      const list = equipmentList.value
      return {
        total: list.length,
        available: list.filter(item => item.status === 'AVAILABLE').length,
        occupied: list.filter(item => item.status === 'OCCUPIED').length,
        maintenance: list.filter(item => item.status === 'MAINTENANCE').length
      }
    })

    // 状态选项
    const statusOptions = [
      { label: '全部', value: '', type: 'default' },
      { label: '可用', value: 'AVAILABLE', type: 'success' },
      { label: '使用中', value: 'OCCUPIED', type: 'warning' },
      { label: '维修中', value: 'MAINTENANCE', type: 'danger' },
      { label: '已禁用', value: 'DISABLED', type: 'info' }
    ]

    // 切换状态筛选
    const toggleStatusFilter = (value) => {
      searchForm.status = searchForm.status === value ? '' : value
      handleSearch()
    }
    
    // 方法
    const getStatusType = (status) => {
      const statusMap = {
        'AVAILABLE': 'success',
        'OCCUPIED': 'warning',
        'MAINTENANCE': 'warning',
        'DISABLED': 'info'
      }
      return statusMap[status] || 'info'
    }
    
    const getStatusText = (status) => {
      const statusMap = {
        'AVAILABLE': '可用',
        'OCCUPIED': '使用中',
        'MAINTENANCE': '维修中',
        'DISABLED': '已禁用'
      }
      return statusMap[status] || '未知'
    }

    const getLabTypeText = (type) => {
      const typeMap = {
        'PHYSICS': '物理实验室',
        'CHEMISTRY': '化学实验室',
        'BIOLOGY': '生物实验室',
        'COMPUTER': '计算机实验室',
        'ENGINEERING': '工程实验室',
        'OTHER': '其他'
      }
      return typeMap[type] || type
    }
    
    const fetchData = async () => {
      try {
        console.log('Equipment.vue: 开始获取数据...')
        await Promise.all([
          store.dispatch('equipment/fetchEquipmentList', {
            page: pagination.value.current,
            page_size: pagination.value.pageSize,
            ...searchForm
          }),
          store.dispatch('equipment/fetchCategories'),
          store.dispatch('equipment/fetchLaboratories')
        ])
        
        // 计算统计数据
        const equipmentList = store.getters['equipment/equipmentList']
        stats.total = equipmentList.length
        stats.available = equipmentList.filter(item => item.status === 'AVAILABLE').length
        stats.maintenance = equipmentList.filter(item => item.status === 'MAINTENANCE').length
        stats.disabled = equipmentList.filter(item => item.status === 'DISABLED').length
        
        console.log('Equipment.vue: 数据获取完成')
        console.log('Equipment.vue: categories computed值:', categories.value)
        console.log('Equipment.vue: categories长度:', categories.value?.length)
      } catch (error) {
        console.error('Equipment.vue: 获取数据失败:', error)
        ElMessage.error('获取数据失败')
      }
    }
    
    const handleSearch = () => {
      pagination.current = 1
      fetchData()
    }
    
    const handleReset = () => {
      Object.keys(searchForm).forEach(key => {
        searchForm[key] = ''
      })
      handleSearch()
    }
    
    const handleSizeChange = (size) => {
      pagination.pageSize = size
      fetchData()
    }
    
    const handleCurrentChange = (page) => {
      pagination.current = page
      fetchData()
    }
    
    const viewEquipment = (equipment) => {
      // 跳转到设备详情页面
      router.push(`/equipment/${equipment.id}`)
    }
    
    
    const editEquipment = (equipment) => {
      editingEquipment.value = equipment
      Object.keys(equipmentForm).forEach(key => {
        if (key === 'laboratory_name_input') {
          equipmentForm[key] = equipment.laboratory?.name || ''
        } else if (key === 'purchase_date') {
          // 将日期字符串转换为 Date 对象供日期选择器使用
          equipmentForm[key] = equipment[key] ? new Date(equipment[key]) : ''
        } else {
          equipmentForm[key] = equipment[key] || ''
        }
      })
      showAddDialog.value = true
    }
    
    const resetForm = () => {
      Object.keys(equipmentForm).forEach(key => {
        equipmentForm[key] = ''
      })
      equipmentForm.price = 0
      editingEquipment.value = null
    }
    
    const handleSaveEquipment = async () => {
      try {
        await equipmentFormRef.value.validate()
        
        // 格式化日期数据和字段映射
        const formData = { ...equipmentForm }
        if (formData.purchase_date) {
          // 将日期对象转换为 YYYY-MM-DD 格式字符串
          formData.purchase_date = formatDate(formData.purchase_date)
        }
        
        // 将 category 字段重命名为 category_id 以匹配后端API
        if (formData.category) {
          formData.category_id = formData.category
          delete formData.category
        }
        
        if (editingEquipment.value) {
          await store.dispatch('equipment/updateEquipment', {
            id: editingEquipment.value.id,
            data: formData
          })
          ElMessage.success('设备更新成功')
        } else {
          await store.dispatch('equipment/createEquipment', formData)
          ElMessage.success('设备添加成功')
        }
        
        showAddDialog.value = false
        resetForm()
        fetchData()
      } catch (error) {
        console.error('设备操作失败:', error)
        let errorMessage = editingEquipment.value ? '设备更新失败' : '设备添加失败'
        
        // 尝试获取详细错误信息
        if (error.response && error.response.data) {
          const errorData = error.response.data
          if (typeof errorData === 'object') {
            const errorDetails = []
            for (const [field, messages] of Object.entries(errorData)) {
              if (Array.isArray(messages)) {
                errorDetails.push(`${field}: ${messages.join(', ')}`)
              } else {
                errorDetails.push(`${field}: ${messages}`)
              }
            }
            if (errorDetails.length > 0) {
              errorMessage += ': ' + errorDetails.join('; ')
            }
          } else if (typeof errorData === 'string') {
            errorMessage += ': ' + errorData
          }
        } else if (error.message) {
          errorMessage += ': ' + error.message
        }
        
        ElMessage.error(errorMessage)
      }
    }

    const deleteEquipment = async (equipment) => {
      try {
        await ElMessageBox.confirm(
          `确定要删除设备"${equipment.name}"吗？此操作不可撤销。`,
          '确认删除',
          {
            confirmButtonText: '确定删除',
            cancelButtonText: '取消',
            type: 'warning',
            confirmButtonClass: 'el-button--danger'
          }
        )

        await store.dispatch('equipment/deleteEquipment', equipment.id)
        ElMessage.success('设备删除成功')
        fetchData()
      } catch (error) {
        if (error !== 'cancel') {
          ElMessage.error('设备删除失败')
        }
      }
    }

    // 查看时间表
    const viewSchedule = async (equipment) => {
      try {
        console.log('=== 查看设备时间表 ===', equipment)

        // 获取所有预约，过滤出该设备的预约
        const myBookings = store.getters['booking/myBookings'] || []
        const allBookings = store.getters['booking/bookingList'] || []

        // 合并并去重
        const all = myBookings.concat(allBookings)
        const map = new Map()
        all.forEach(b => map.set(b.id, b))
        const combinedBookings = Array.from(map.values())

        // 过滤出该设备的预约，且只显示未来预约
        const now = new Date()
        const futureBookings = combinedBookings.filter(b => {
          const isSameEquipment = b.equipment === equipment.id
          const endTime = new Date(b.end_time)
          return isSameEquipment && endTime > now
        })

        console.log('未来预约:', futureBookings)

        // 设置时间表数据
        currentSchedule.value = {
          equipment_name: equipment.name,
          bookings: futureBookings
        }

        // 显示对话框
        showScheduleDialog.value = true
      } catch (error) {
        console.error('获取时间表失败:', error)
        ElMessage.error('获取时间表失败')
      }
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

    // 获取预约状态类型（避免与设备状态函数冲突）
    const getBookingStatusType = (status) => {
      const typeMap = {
        'PENDING': 'warning',
        'APPROVED': 'success',
        'REJECTED': 'danger',
        'COMPLETED': 'info',
        'CANCELLED': 'info'
      }
      return typeMap[status] || 'primary'
    }

    // 获取预约状态文本（避免与设备状态函数冲突）
    const getBookingStatusText = (status) => {
      const textMap = {
        'PENDING': '待审批',
        'APPROVED': '已通过',
        'REJECTED': '已拒绝',
        'COMPLETED': '已完成',
        'CANCELLED': '已取消'
      }
      return textMap[status] || '未知'
    }
    
    const updateEquipmentStatus = async (equipment, newStatus) => {
      try {
        await store.dispatch('equipment/updateEquipmentStatus', {
          id: equipment.id,
          status: newStatus
        })
        ElMessage.success('设备状态修改成功')
        // Vuex store已经处理了状态更新，无需手动修改本地数据
      } catch (error) {
        ElMessage.error('设备状态修改失败')
        // 刷新数据以恢复原状态
        fetchData()
      }
    }

    // 实验室管理方法
    const handleTabChange = (tab) => {
      if (tab === 'laboratory') {
        loadLabAdmins()
      }
    }

    const loadLabAdmins = async () => {
      try {
        const response = await api.get('/auth/users/', { params: { role: 'LAB_ADMIN' } })
        labAdmins.value = response.data.results || response.data
      } catch (error) {
        console.error('加载实验室管理员失败:', error)
      }
    }

    const editLaboratory = (lab) => {
      editingLaboratory.value = lab
      Object.assign(laboratoryForm, {
        name: lab.name,
        lab_type: lab.lab_type,
        location: lab.location,
        capacity: lab.capacity,
        manager: lab.manager?.id || null,
        description: lab.description || ''
      })
      showAddLabDialog.value = true
    }

    const handleSaveLaboratory = async () => {
      try {
        await laboratoryFormRef.value.validate()
        
        const formData = { ...laboratoryForm }
        
        if (editingLaboratory.value) {
          await api.put(`/equipment/laboratories/${editingLaboratory.value.id}/`, formData)
          ElMessage.success('实验室更新成功')
        } else {
          await api.post('/equipment/laboratories/', formData)
          ElMessage.success('实验室添加成功')
        }
        
        showAddLabDialog.value = false
        resetLabForm()
        await store.dispatch('equipment/fetchLaboratories')
      } catch (error) {
        console.error('实验室操作失败:', error)
        let errorMessage = editingLaboratory.value ? '实验室更新失败' : '实验室添加失败'
        
        // 尝试获取详细错误信息
        if (error.response && error.response.data) {
          const errorData = error.response.data
          if (typeof errorData === 'object') {
            const errorDetails = []
            for (const [field, messages] of Object.entries(errorData)) {
              if (Array.isArray(messages)) {
                errorDetails.push(`${field}: ${messages.join(', ')}`)
              } else {
                errorDetails.push(`${field}: ${messages}`)
              }
            }
            if (errorDetails.length > 0) {
              errorMessage += ': ' + errorDetails.join('; ')
            }
          } else if (typeof errorData === 'string') {
            errorMessage += ': ' + errorData
          }
        } else if (error.message) {
          errorMessage += ': ' + error.message
        }
        
        ElMessage.error(errorMessage)
      }
    }

    const toggleLabStatus = async (lab) => {
      try {
        await api.patch(`/equipment/laboratories/${lab.id}/status/`, {
          is_active: !lab.is_active
        })
        ElMessage.success(`实验室已${lab.is_active ? '禁用' : '启用'}`)
        await store.dispatch('equipment/fetchLaboratories')
      } catch (error) {
        ElMessage.error('实验室状态修改失败')
      }
    }

    const deleteLaboratory = async (lab) => {
      try {
        await ElMessageBox.confirm(
          `确定要删除实验室 "${lab.name}" 吗？此操作不可恢复。`,
          '确认删除',
          {
            confirmButtonText: '确定',
            cancelButtonText: '取消',
            type: 'warning',
          }
        )
        
        await api.delete(`/equipment/laboratories/${lab.id}/`)
        ElMessage.success('实验室删除成功')
        await store.dispatch('equipment/fetchLaboratories')
      } catch (error) {
        if (error !== 'cancel') {
          console.error('删除实验室失败:', error)
          ElMessage.error('删除实验室失败')
        }
      }
    }

    const resetLabForm = () => {
      Object.assign(laboratoryForm, {
        name: '',
        lab_type: '',
        location: '',
        capacity: 20,
        manager: null,
        description: ''
      })
      editingLaboratory.value = null
    }

    // 新增方法
    const setQuickFilter = (type, value) => {
      if (type === 'status') {
        quickFilter.status = quickFilter.status === value ? '' : value
        searchForm.status = quickFilter.status
      } else if (type === 'category') {
        quickFilter.category = quickFilter.category === value ? '' : value
        searchForm.category = quickFilter.category
      }
      handleSearch()
    }

    const exportEquipment = () => {
      ElMessage.info('导出功能开发中...')
    }

    const refreshData = () => {
      fetchData()
      ElMessage.success('数据已刷新')
    }

    // 生成设备编号
    const generateEquipmentCode = (equipmentId) => {
      return `EQ${String(equipmentId).padStart(3, '0')}`
    }

    // 显示设备二维码
    const showEquipmentQR = async (equipment) => {
      try {
        currentQREquipment.value = equipment
        currentQREquipment.value.qrImage = null
        showQRCodeDialog.value = true

        // 调用后端API获取二维码
        const userInfo = store.getters['user/userInfo']
        const response = await api.get(`/equipment/${equipment.id}/qr-code/`, {
          headers: { 'Authorization': `Bearer ${userInfo.token}` }
        })

        if (response.data.qr_code) {
          currentQREquipment.value.qrImage = response.data.qr_code
        }
      } catch (error) {
        console.error('获取二维码失败:', error)
        ElMessage.error('获取二维码失败')
      }
    }

    // 下载二维码
    const downloadCurrentQR = () => {
      if (!currentQREquipment.value) return

      const equipmentCode = currentQREquipment.value.code || generateEquipmentCode(currentQREquipment.value.id)

      // 生成二维码（临时方案，使用前端库）
      // TODO: 替换为后端提供的二维码API
      ElMessage.info('二维码下载功能开发中，请联系管理员生成二维码')
    }

    // 打印二维码
    const printCurrentQR = () => {
      if (!currentQREquipment.value) return

      const equipmentCode = currentQREquipment.value.code || generateEquipmentCode(currentQREquipment.value.id)
      const equipmentName = currentQREquipment.value.name

      // TODO: 使用真实的二维码图片
      // 临时打印页面
      ElMessage.info('二维码打印功能开发中')
    }

    // 生命周期
    onMounted(() => {
      fetchData()
    })
    
    return {
      // 响应式数据
      activeTab,
      showAddDialog,
      showAddLabDialog,
      showScheduleDialog,
      showQRCodeDialog,
      editingEquipment,
      editingLaboratory,
      equipmentFormRef,
      laboratoryFormRef,
      labLoading,
      labAdmins,
      currentSchedule,
      currentQREquipment,
      searchForm,
      quickFilter,
      equipmentForm,
      laboratoryForm,
      equipmentRules,
      laboratoryRules,
      stats,

      // 计算属性
      equipmentList,
      laboratoryList,
      categories,
      laboratories,
      loading,
      pagination,
      canManageEquipment,
      equipmentStats,
      statusOptions,

      // 方法
      getStatusType,
      getStatusText,
      getLabTypeText,
      handleTabChange,
      handleSearch,
      handleReset,
      handleSizeChange,
      handleCurrentChange,
      viewEquipment,
      editEquipment,
      handleSaveEquipment,
      deleteEquipment,
      viewSchedule,
      formatDateTime,
      getBookingStatusType,
      getBookingStatusText,
      updateEquipmentStatus,
      editLaboratory,
      handleSaveLaboratory,
      toggleLabStatus,
      deleteLaboratory,
      toggleStatusFilter,
      exportEquipment,
      refreshData,
      generateEquipmentCode,
      showEquipmentQR,
      downloadCurrentQR,
      printCurrentQR
    }
  }
}
</script>

<style scoped>
.equipment-page {
  padding: 20px;
  background-color: #f5f5f5;
}

.header-card {
  background: white;
  border-radius: 8px;
  padding: 20px;
  margin-bottom: 20px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.page-title {
  font-size: 24px;
  font-weight: 600;
  color: #333;
  margin: 0;
}

.page-subtitle {
  color: #666;
  margin-top: 4px;
}

.header-actions {
  display: flex;
  gap: 12px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
  margin-bottom: 20px;
}

.stat-card {
  background: white;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  display: flex;
  align-items: center;
  gap: 16px;
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  color: white;
}

.stat-icon.total { background: #409eff; }
.stat-icon.available { background: #67c23a; }
.stat-icon.maintenance { background: #e6a23c; }
.stat-icon.disabled { background: #f56c6c; }

.stat-info h3 {
  margin: 0;
  font-size: 24px;
  font-weight: 600;
  color: #333;
}

.stat-info p {
  margin: 4px 0 0 0;
  color: #666;
  font-size: 14px; 
}

.tabs-and-actions {
  background: white;
  border-radius: 8px;
  padding: 20px;
  margin-bottom: 20px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.tabs-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.tab-buttons {
  display: flex;
  gap: 8px;
}

.tab-actions {
  display: flex;
  gap: 8px;
  margin-left: 40px;
}

.tab-button {
  padding: 8px 16px;
  border: 1px solid #dcdfe6;
  background: white;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.3s;
}

.tab-button.active {
  background: #409eff;
  color: white;
  border-color: #409eff;
}

.tab-button:hover:not(.active) {
  border-color: #409eff;
  color: #409eff;
}

.action-buttons {
  display: flex;
  gap: 8px;
}

.search-section {
  background: white;
  border-radius: 8px;
  padding: 20px;
  margin-bottom: 20px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.search-form {
  display: flex;
  gap: 16px;
  align-items: end;
  flex-wrap: wrap;
}

.search-form .el-form-item {
  margin-bottom: 0;
}

.table-section {
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  overflow: hidden;
}

.table-header {
  padding: 16px 20px;
  border-bottom: 1px solid #ebeef5;
  background: #fafafa;
}

.table-title {
  font-size: 16px;
  font-weight: 600;
  color: #333;
  margin: 0;
}

.pagination-wrapper {
  display: flex;
  justify-content: center;
  padding: 20px;
  background: white;
}

/* 二维码对话框样式 */
.qr-dialog-content {
  text-align: center;
}

.qr-image-container {
  margin-bottom: 20px;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
}

.qr-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  color: #909399;
}

.qr-placeholder .el-icon {
  color: #409eff;
}

.qr-tip {
  font-size: 12px;
  margin-top: 10px;
}

.qr-image {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
}

.qr-image img {
  width: 250px;
  height: 250px;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
}

.qr-info {
  margin-top: 20px;
}

@media (max-width: 768px) {
  .equipment-page {
    padding: 16px;
  }

  .header-content {
    flex-direction: column;
    align-items: flex-start;
    gap: 16px;
  }

  .header-actions {
    width: 100%;
    justify-content: flex-end;
  }

  .stats-grid {
    grid-template-columns: 1fr;
  }

  .tabs-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 16px;
  }

  .search-form {
    flex-direction: column;
    align-items: stretch;
  }

  .search-form .el-form-item {
    width: 100%;
  }
}

</style>