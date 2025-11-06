<template>
  <div class="apple-dashboard">
    <!-- 页面标题 - 增强版 -->
    <div class="dashboard-header">
      <div class="header-content">
        <h1 class="text-display-small">我的预约</h1>
        <p class="text-body-large text-secondary">查看和管理您的设备预约</p>
      </div>
      <div class="header-actions">
        <div class="time-display">
          <div class="current-time text-title-medium">{{ currentTime }}</div>
          <div class="current-date text-body-small text-secondary">{{ currentDate }}</div>
        </div>
        <button class="apple-button-secondary apple-button-small">
          <el-icon><Refresh /></el-icon>
          刷新数据
        </button>
      </div>
    </div>

    <!-- 统计卡片网格 - 角色定制版 -->
    <div class="stats-grid">
      <!-- 学生统计卡片 -->
      <template v-if="isStudent">
        <div class="apple-stat-card my-bookings-card hover-lift" @click="$router.push('/booking')">
          <div class="stat-background">
            <div class="stat-pattern"></div>
          </div>
          <div class="stat-icon-wrapper">
            <div class="stat-icon my-bookings bg-gradient-blue">
              <el-icon><Document /></el-icon>
            </div>
          </div>
          <div class="stat-content">
            <div class="stat-number text-headline-large">{{ recentBookings.length }}</div>
            <div class="stat-label text-body-medium">我的预约</div>
            <div class="stat-trend">
              <div class="trend-indicator positive">
                <el-icon><TrendCharts /></el-icon>
                <span class="text-label-small">查看详情</span>
              </div>
              <div class="stat-action text-label-small text-blue">查看详情 →</div>
            </div>
          </div>
        </div>

        <div class="apple-stat-card booking-card hover-lift" @click="$router.push('/booking')">
          <div class="stat-background">
            <div class="stat-pattern"></div>
          </div>
          <div class="stat-icon-wrapper">
            <div class="stat-icon booking bg-gradient-green">
              <el-icon><Calendar /></el-icon>
            </div>
          </div>
          <div class="stat-content">
            <div class="stat-number text-headline-large">{{ stats.todayBookings }}</div>
            <div class="stat-label text-body-medium">今日预约</div>
            <div class="stat-trend">
              <div class="trend-indicator positive">
                <el-icon><TrendCharts /></el-icon>
                <span class="text-label-small">+8% 昨日</span>
              </div>
              <div class="stat-action text-label-small text-green">查看详情 →</div>
            </div>
          </div>
        </div>

        <div class="apple-stat-card pending-card hover-lift" @click="$router.push('/booking')">
          <div class="stat-background">
            <div class="stat-pattern"></div>
          </div>
          <div class="stat-icon-wrapper">
            <div class="stat-icon pending bg-gradient-warm">
              <el-icon><Clock /></el-icon>
            </div>
          </div>
          <div class="stat-content">
            <div class="stat-number text-headline-large">{{ stats.pendingApprovals }}</div>
            <div class="stat-label text-body-medium">审批中</div>
            <div class="stat-trend">
              <div class="trend-indicator neutral">
                <el-icon><Minus /></el-icon>
                <span class="text-label-small">等待审核</span>
              </div>
              <div class="stat-action text-label-small text-orange">查看详情 →</div>
            </div>
          </div>
        </div>
      </template>

      <!-- 教师统计卡片 -->
      <template v-else-if="isTeacher">
        <div class="apple-stat-card pending-card hover-lift" @click="$router.push('/approval')">
          <div class="stat-background">
            <div class="stat-pattern"></div>
          </div>
          <div class="stat-icon-wrapper">
            <div class="stat-icon pending bg-gradient-warm">
              <el-icon><Clock /></el-icon>
            </div>
          </div>
          <div class="stat-content">
            <div class="stat-number text-headline-large">{{ stats.pendingApprovals }}</div>
            <div class="stat-label text-body-medium">待我审批</div>
            <div class="stat-trend">
              <div class="trend-indicator neutral">
                <el-icon><Minus /></el-icon>
                <span class="text-label-small">待处理</span>
              </div>
              <div class="stat-action text-label-small text-orange">立即处理 →</div>
            </div>
          </div>
        </div>

        <div class="apple-stat-card booking-card hover-lift" @click="$router.push('/booking')">
          <div class="stat-background">
            <div class="stat-pattern"></div>
          </div>
          <div class="stat-icon-wrapper">
            <div class="stat-icon booking bg-gradient-green">
              <el-icon><Calendar /></el-icon>
            </div>
          </div>
          <div class="stat-content">
            <div class="stat-number text-headline-large">{{ stats.todayBookings }}</div>
            <div class="stat-label text-body-medium">今日预约</div>
            <div class="stat-trend">
              <div class="trend-indicator positive">
                <el-icon><TrendCharts /></el-icon>
                <span class="text-label-small">+8% 昨日</span>
              </div>
              <div class="stat-action text-label-small text-green">查看详情 →</div>
            </div>
          </div>
        </div>

        <div class="apple-stat-card equipment-card hover-lift" @click="$router.push('/equipment')">
          <div class="stat-background">
            <div class="stat-pattern"></div>
          </div>
          <div class="stat-icon-wrapper">
            <div class="stat-icon equipment bg-gradient-blue">
              <el-icon><Monitor /></el-icon>
            </div>
          </div>
          <div class="stat-content">
            <div class="stat-number text-headline-large">{{ stats.totalEquipment }}</div>
            <div class="stat-label text-body-medium">设备总数</div>
            <div class="stat-trend">
              <div class="trend-indicator positive">
                <el-icon><TrendCharts /></el-icon>
                <span class="text-label-small">+12% 本月</span>
              </div>
              <div class="stat-action text-label-small text-blue">查看详情 →</div>
            </div>
          </div>
        </div>
      </template>

      <!-- 实验室管理员统计卡片 -->
      <template v-else-if="isLabAdmin">
        <div class="apple-stat-card maintenance-card hover-lift" @click="$router.push('/maintenance')">
          <div class="stat-background">
            <div class="stat-pattern"></div>
          </div>
          <div class="stat-icon-wrapper">
            <div class="stat-icon maintenance bg-gradient-purple">
              <el-icon><Tools /></el-icon>
            </div>
          </div>
          <div class="stat-content">
            <div class="stat-number text-headline-large">{{ stats.maintenanceCount }}</div>
            <div class="stat-label text-body-medium">维护中设备</div>
            <div class="stat-trend">
              <div class="trend-indicator negative">
                <el-icon><Bottom /></el-icon>
                <span class="text-label-small">-3% 本周</span>
              </div>
              <div class="stat-action text-label-small text-purple">查看详情 →</div>
            </div>
          </div>
        </div>

        <div class="apple-stat-card pending-card hover-lift" @click="$router.push('/approval')">
          <div class="stat-background">
            <div class="stat-pattern"></div>
          </div>
          <div class="stat-icon-wrapper">
            <div class="stat-icon pending bg-gradient-warm">
              <el-icon><Clock /></el-icon>
            </div>
          </div>
          <div class="stat-content">
            <div class="stat-number text-headline-large">{{ stats.pendingApprovals }}</div>
            <div class="stat-label text-body-medium">待审批预约</div>
            <div class="stat-trend">
              <div class="trend-indicator neutral">
                <el-icon><Minus /></el-icon>
                <span class="text-label-small">待处理</span>
              </div>
              <div class="stat-action text-label-small text-orange">立即处理 →</div>
            </div>
          </div>
        </div>

        <div class="apple-stat-card equipment-card hover-lift" @click="$router.push('/equipment')">
          <div class="stat-background">
            <div class="stat-pattern"></div>
          </div>
          <div class="stat-icon-wrapper">
            <div class="stat-icon equipment bg-gradient-blue">
              <el-icon><Monitor /></el-icon>
            </div>
          </div>
          <div class="stat-content">
            <div class="stat-number text-headline-large">{{ stats.totalEquipment }}</div>
            <div class="stat-label text-body-medium">设备总数</div>
            <div class="stat-trend">
              <div class="trend-indicator positive">
                <el-icon><TrendCharts /></el-icon>
                <span class="text-label-small">+12% 本月</span>
              </div>
              <div class="stat-action text-label-small text-blue">查看详情 →</div>
            </div>
          </div>
        </div>
      </template>

      <!-- 系统管理员统计卡片（完整版） -->
      <template v-else-if="isSysAdmin || isAdmin">
        <div class="apple-stat-card equipment-card hover-lift" @click="$router.push('/equipment')">
          <div class="stat-background">
            <div class="stat-pattern"></div>
          </div>
          <div class="stat-icon-wrapper">
            <div class="stat-icon equipment bg-gradient-blue">
              <el-icon><Monitor /></el-icon>
            </div>
          </div>
          <div class="stat-content">
            <div class="stat-number text-headline-large">{{ stats.totalEquipment }}</div>
            <div class="stat-label text-body-medium">设备总数</div>
            <div class="stat-trend">
              <div class="trend-indicator positive">
                <el-icon><TrendCharts /></el-icon>
                <span class="text-label-small">+12% 本月</span>
              </div>
              <div class="stat-action text-label-small text-blue">查看详情 →</div>
            </div>
          </div>
        </div>

        <div class="apple-stat-card booking-card hover-lift" @click="$router.push('/booking')">
          <div class="stat-background">
            <div class="stat-pattern"></div>
          </div>
          <div class="stat-icon-wrapper">
            <div class="stat-icon booking bg-gradient-green">
              <el-icon><Calendar /></el-icon>
            </div>
          </div>
          <div class="stat-content">
            <div class="stat-number text-headline-large">{{ stats.todayBookings }}</div>
            <div class="stat-label text-body-medium">今日预约</div>
            <div class="stat-trend">
              <div class="trend-indicator positive">
                <el-icon><TrendCharts /></el-icon>
                <span class="text-label-small">+8% 昨日</span>
              </div>
              <div class="stat-action text-label-small text-green">查看详情 →</div>
            </div>
          </div>
        </div>

        <div class="apple-stat-card pending-card hover-lift" @click="$router.push('/approval')">
          <div class="stat-background">
            <div class="stat-pattern"></div>
          </div>
          <div class="stat-icon-wrapper">
            <div class="stat-icon pending bg-gradient-warm">
              <el-icon><Clock /></el-icon>
            </div>
          </div>
          <div class="stat-content">
            <div class="stat-number text-headline-large">{{ stats.pendingApprovals }}</div>
            <div class="stat-label text-body-medium">审批中</div>
            <div class="stat-trend">
              <div class="trend-indicator neutral">
                <el-icon><Minus /></el-icon>
                <span class="text-label-small">无变化</span>
              </div>
              <div class="stat-action text-label-small text-orange">查看详情 →</div>
            </div>
          </div>
        </div>
      </template>
    </div>

    <!-- 内容区域 - 角色定制版 -->
    <div class="dashboard-content">
      <!-- 学生内容区域 -->
      <template v-if="isStudent">
        <!-- 内容卡片已删除 -->
      </template>

      <!-- 教师内容区域 -->
      <template v-else-if="isTeacher">
        <div class="content-row">
          <div class="apple-content-card pending-approvals">
            <div class="card-header">
              <div class="header-content">
                <h3 class="card-title">待我审批的预约</h3>
                <p class="card-subtitle">需要您审批的预约申请</p>
              </div>
              <button class="apple-link-button" @click="$router.push('/approval')">
                <span>查看更多</span>
                <el-icon><ArrowRight /></el-icon>
              </button>
            </div>
            <div class="card-content">
              <div class="apple-table-wrapper">
                <div class="empty-state">
                  <el-icon><Clock /></el-icon>
                  <p>暂无待审批预约</p>
                </div>
              </div>
            </div>
          </div>

          <div class="apple-content-card equipment-status">
            <div class="card-header">
              <div class="header-content">
                <h3 class="card-title">设备状态</h3>
                <p class="card-subtitle">实时设备运行状态</p>
              </div>
              <button class="apple-link-button" @click="$router.push('/equipment')">
                <span>查看更多</span>
                <el-icon><ArrowRight /></el-icon>
              </button>
            </div>
            <div class="card-content">
              <div class="apple-table-wrapper">
                <div v-if="equipmentStatus.length === 0" class="empty-state">
                  <el-icon><Monitor /></el-icon>
                  <p>暂无设备信息</p>
                </div>
                <div v-else class="equipment-list">
                  <div v-for="equipment in equipmentStatus" :key="equipment.id" class="equipment-item">
                    <div class="equipment-info">
                      <div class="equipment-title">{{ equipment.name }}</div>
                      <div class="equipment-location">{{ equipment.location }}</div>
                    </div>
                    <div class="equipment-status">
                      <span class="apple-tag" :class="getEquipmentStatusClass(equipment.status)">
                        {{ getEquipmentStatusText(equipment.status) }}
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </template>

      <!-- 实验室管理员内容区域 -->
      <template v-else-if="isLabAdmin">
        <div class="content-row">
          <div class="apple-content-card maintenance-list">
            <div class="card-header">
              <div class="header-content">
                <h3 class="card-title">维护设备</h3>
                <p class="card-subtitle">当前维护中的设备</p>
              </div>
              <button class="apple-link-button" @click="$router.push('/maintenance')">
                <span>查看更多</span>
                <el-icon><ArrowRight /></el-icon>
              </button>
            </div>
            <div class="card-content">
              <div class="apple-table-wrapper">
                <div class="empty-state">
                  <el-icon><Tools /></el-icon>
                  <p>当前没有维护设备</p>
                </div>
              </div>
            </div>
          </div>

          <div class="apple-content-card pending-approvals">
            <div class="card-header">
              <div class="header-content">
                <h3 class="card-title">待审批预约</h3>
                <p class="card-subtitle">需要审批的预约申请</p>
              </div>
              <button class="apple-link-button" @click="$router.push('/approval')">
                <span>查看更多</span>
                <el-icon><ArrowRight /></el-icon>
              </button>
            </div>
            <div class="card-content">
              <div class="apple-table-wrapper">
                <div class="empty-state">
                  <el-icon><Clock /></el-icon>
                  <p>暂无待审批预约</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </template>

      <!-- 系统管理员内容区域（完整版） -->
      <template v-else-if="isSysAdmin || isAdmin">
        <div class="content-row">
          <div class="apple-content-card recent-bookings">
            <div class="card-header">
              <div class="header-content">
                <h3 class="card-title">最近预约</h3>
                <p class="card-subtitle">最新的预约申请记录</p>
              </div>
              <button class="apple-link-button" @click="$router.push('/booking')">
                <span>查看更多</span>
                <el-icon><ArrowRight /></el-icon>
              </button>
            </div>
            <div class="card-content">
              <div class="apple-table-wrapper">
                <div v-if="recentBookings.length === 0" class="empty-state">
                  <el-icon><DocumentCopy /></el-icon>
                  <p>暂无预约记录</p>
                </div>
                <div v-else class="booking-list">
                  <div v-for="booking in recentBookings" :key="booking.id" class="booking-item">
                    <div class="booking-info">
                      <div class="booking-title">{{ booking.equipment_name }}</div>
                      <div class="booking-meta">
                        <span class="user">{{ booking.user_name }}</span>
                        <span class="time">{{ formatDateTime(booking.start_time) }}</span>
                      </div>
                    </div>
                    <div class="booking-status">
                      <span class="apple-tag" :class="getStatusClass(booking.status)">
                        {{ getStatusText(booking.status) }}
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div class="apple-content-card equipment-status">
            <div class="card-header">
              <div class="header-content">
                <h3 class="card-title">设备状态</h3>
                <p class="card-subtitle">实时设备运行状态</p>
              </div>
              <button class="apple-link-button" @click="$router.push('/equipment')">
                <span>查看更多</span>
                <el-icon><ArrowRight /></el-icon>
              </button>
            </div>
            <div class="card-content">
              <div class="apple-table-wrapper">
                <div v-if="equipmentStatus.length === 0" class="empty-state">
                  <el-icon><Monitor /></el-icon>
                  <p>暂无设备信息</p>
                </div>
                <div v-else class="equipment-list">
                  <div v-for="equipment in equipmentStatus" :key="equipment.id" class="equipment-item">
                    <div class="equipment-info">
                      <div class="equipment-title">{{ equipment.name }}</div>
                      <div class="equipment-location">{{ equipment.location }}</div>
                    </div>
                    <div class="equipment-status">
                      <span class="apple-tag" :class="getEquipmentStatusClass(equipment.status)">
                        {{ getEquipmentStatusText(equipment.status) }}
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </template>

      <!-- 快捷操作 - 角色定制版 -->
      <div class="apple-content-card quick-actions-card">
        <div class="card-header">
          <div class="header-content">
            <h3 class="card-title">快捷操作</h3>
            <p class="card-subtitle">常用功能快速入口</p>
          </div>
        </div>
        <div class="card-content">
          <div class="quick-actions-grid">
            <!-- 学生快捷操作 -->
            <template v-if="isStudent">
              <button class="apple-action-button primary" @click="$router.push('/booking/create')">
                <div class="action-icon">
                  <el-icon><Plus /></el-icon>
                </div>
                <div class="action-content">
                  <div class="action-title">新建预约</div>
                  <div class="action-desc">创建设备预约申请</div>
                </div>
              </button>

              <button class="apple-action-button success" @click="$router.push('/equipment')">
                <div class="action-icon">
                  <el-icon><Search /></el-icon>
                </div>
                <div class="action-content">
                  <div class="action-title">查看设备</div>
                  <div class="action-desc">浏览所有可用设备</div>
                </div>
              </button>

              <button class="apple-action-button warning" @click="$router.push('/booking')">
                <div class="action-icon">
                  <el-icon><Document /></el-icon>
                </div>
                <div class="action-content">
                  <div class="action-title">我的预约</div>
                  <div class="action-desc">管理个人预约记录</div>
                </div>
              </button>
            </template>

            <!-- 教师快捷操作 -->
            <template v-else-if="isTeacher">
              <button class="apple-action-button danger" @click="$router.push('/approval')">
                <div class="action-icon">
                  <el-icon><Select /></el-icon>
                </div>
                <div class="action-content">
                  <div class="action-title">审批预约</div>
                  <div class="action-desc">处理待审批预约</div>
                </div>
              </button>

              <button class="apple-action-button success" @click="$router.push('/equipment')">
                <div class="action-icon">
                  <el-icon><Search /></el-icon>
                </div>
                <div class="action-content">
                  <div class="action-title">查看设备</div>
                  <div class="action-desc">浏览所有可用设备</div>
                </div>
              </button>

              <button class="apple-action-button info" v-if="canViewStats" @click="$router.push('/statistics')">
                <div class="action-icon">
                  <el-icon><DataAnalysis /></el-icon>
                </div>
                <div class="action-content">
                  <div class="action-title">统计报表</div>
                  <div class="action-desc">查看数据分析报告</div>
                </div>
              </button>
            </template>

            <!-- 实验室管理员快捷操作 -->
            <template v-else-if="isLabAdmin">
              <button class="apple-action-button purple" @click="$router.push('/maintenance')">
                <div class="action-icon">
                  <el-icon><Tools /></el-icon>
                </div>
                <div class="action-content">
                  <div class="action-title">设备维护</div>
                  <div class="action-desc">管理维护设备</div>
                </div>
              </button>

              <button class="apple-action-button danger" @click="$router.push('/approval')">
                <div class="action-icon">
                  <el-icon><Select /></el-icon>
                </div>
                <div class="action-content">
                  <div class="action-title">审批管理</div>
                  <div class="action-desc">处理预约审批</div>
                </div>
              </button>

              <button class="apple-action-button success" @click="$router.push('/equipment')">
                <div class="action-icon">
                  <el-icon><Search /></el-icon>
                </div>
                <div class="action-content">
                  <div class="action-title">查看设备</div>
                  <div class="action-desc">浏览所有设备</div>
                </div>
              </button>

              <button class="apple-action-button info" v-if="canViewStats" @click="$router.push('/statistics')">
                <div class="action-icon">
                  <el-icon><DataAnalysis /></el-icon>
                </div>
                <div class="action-content">
                  <div class="action-title">统计报表</div>
                  <div class="action-desc">查看数据分析报告</div>
                </div>
              </button>
            </template>

            <!-- 系统管理员快捷操作（完整版） -->
            <template v-else-if="isSysAdmin || isAdmin">
              <button class="apple-action-button primary" @click="$router.push('/booking/create')">
                <div class="action-icon">
                  <el-icon><Plus /></el-icon>
                </div>
                <div class="action-content">
                  <div class="action-title">新建预约</div>
                  <div class="action-desc">创建设备预约申请</div>
                </div>
              </button>

              <button class="apple-action-button success" @click="$router.push('/equipment')">
                <div class="action-icon">
                  <el-icon><Search /></el-icon>
                </div>
                <div class="action-content">
                  <div class="action-title">查看设备</div>
                  <div class="action-desc">浏览所有可用设备</div>
                </div>
              </button>

              <button class="apple-action-button warning" @click="$router.push('/booking')">
                <div class="action-icon">
                  <el-icon><Document /></el-icon>
                </div>
                <div class="action-content">
                  <div class="action-title">我的预约</div>
                  <div class="action-desc">管理个人预约记录</div>
                </div>
              </button>

              <button class="apple-action-button info" v-if="canViewStats" @click="$router.push('/statistics')">
                <div class="action-icon">
                  <el-icon><DataAnalysis /></el-icon>
                </div>
                <div class="action-content">
                  <div class="action-title">统计报表</div>
                  <div class="action-desc">查看数据分析报告</div>
                </div>
              </button>
            </template>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { mapGetters } from 'vuex'
import { formatDateTime } from '@/utils/date'

export default {
  name: 'Dashboard',
  data() {
    return {
      stats: {
        totalEquipment: 0,
        todayBookings: 0,
        pendingApprovals: 0,
        maintenanceCount: 0
      },
      recentBookings: [],
      equipmentStatus: [],
      currentTime: '',
      currentDate: '',
      timeInterval: null
    }
  },
  computed: {
    ...mapGetters('user', ['userInfo', 'canApprove', 'canMaintain', 'canViewStats', 'isAdmin']),

    // 角色判断
    isStudent() {
      return this.userInfo?.role === 'STUDENT'
    },
    isTeacher() {
      return this.userInfo?.role === 'TEACHER'
    },
    isLabAdmin() {
      return this.userInfo?.role === 'LAB_ADMIN'
    },
    isSysAdmin() {
      return this.userInfo?.role === 'SYS_ADMIN'
    },
    isAdmin() {
      return this.userInfo?.role === 'ADMIN'
    }
  },
  methods: {
    formatDateTime,
    
    async loadDashboardData() {
      try {
        // 使用Promise.allSettled确保即使某个请求失败，其他请求仍能继续
        const [statsResult, bookingsResult, equipmentResult] = await Promise.allSettled([
          this.$http.get('/statistics/dashboard/'),
          this.$http.get('/booking/recent/'),
          this.$http.get('/equipment/status/')
        ])
        
        // 安全地处理统计数据
        if (statsResult.status === 'fulfilled') {
          this.stats = {
            totalEquipment: statsResult.value.data.equipment_total || 0,
            todayBookings: statsResult.value.data.bookings_today || 0,
            pendingApprovals: statsResult.value.data.bookings_pending || 0,
            maintenanceCount: statsResult.value.data.equipment_maintenance || 0
          }
        }
        
        // 安全地处理预约数据
        if (bookingsResult.status === 'fulfilled') {
          this.recentBookings = bookingsResult.value.data.results || []
        }
        
        // 安全地处理设备状态数据
        if (equipmentResult.status === 'fulfilled') {
          this.equipmentStatus = equipmentResult.value.data.results || []
        }
        
        // 如果所有请求都失败，使用模拟数据
        if (statsResult.status === 'rejected' && bookingsResult.status === 'rejected' && equipmentResult.status === 'rejected') {
          console.warn('所有API请求失败，使用模拟数据')
          this.loadMockData()
        }
      } catch (error) {
        console.error('加载仪表盘数据失败:', error)
        this.$message.error('加载仪表盘数据失败，使用模拟数据')
        this.loadMockData()
      }
    },
    
    loadMockData() {
      // 模拟数据
      this.stats = {
        totalEquipment: 25,
        todayBookings: 8,
        pendingApprovals: 3,
        maintenanceCount: 2
      }
      
      this.recentBookings = [
        {
          id: 1,
          equipment_name: '显微镜A',
          user_name: '张三',
          start_time: '2024-01-15 09:00:00',
          status: 'approved'
        },
        {
          id: 2,
          equipment_name: '离心机B',
          user_name: '李四',
          start_time: '2024-01-15 14:00:00',
          status: 'pending'
        }
      ]
      
      this.equipmentStatus = [
        {
          id: 1,
          name: '显微镜A',
          location: '实验室101',
          status: 'available'
        },
        {
          id: 2,
          name: '离心机B',
          location: '实验室102',
          status: 'in_use'
        },
        {
          id: 3,
          name: '光谱仪C',
          location: '实验室103',
          status: 'maintenance'
        }
      ]
    },
    
    getStatusType(status) {
      const types = {
        'pending': 'warning',
        'approved': 'success',
        'rejected': 'danger',
        'completed': 'info',
        'cancelled': 'info'
      }
      return types[status] || 'info'
    },
    
    getStatusText(status) {
      const texts = {
        'pending': '待审批',
        'approved': '已批准',
        'rejected': '已拒绝',
        'completed': '已完成',
        'cancelled': '已取消'
      }
      return texts[status] || status
    },
    
    getEquipmentStatusType(status) {
      const types = {
        'available': 'success',
        'in_use': 'warning',
        'maintenance': 'danger',
        'offline': 'info'
      }
      return types[status] || 'info'
    },
    
    getEquipmentStatusText(status) {
      const texts = {
        'available': '可用',
        'in_use': '使用中',
        'maintenance': '维护中',
        'offline': '离线'
      }
      return texts[status] || status
    },
    
    getStatusClass(status) {
      const classes = {
        'pending': 'tag-warning',
        'approved': 'tag-success',
        'rejected': 'tag-danger',
        'completed': 'tag-info',
        'cancelled': 'tag-secondary'
      }
      return classes[status] || 'tag-default'
    },

    getEquipmentStatusClass(status) {
      const classes = {
        'available': 'tag-success',
        'in_use': 'tag-warning',
        'maintenance': 'tag-danger',
        'offline': 'tag-secondary'
      }
      return classes[status] || 'tag-default'
    },

    // 更新时间
    updateTime() {
      const now = new Date()
      this.currentTime = now.toLocaleTimeString('zh-CN', { hour12: false })
      this.currentDate = now.toLocaleDateString('zh-CN', { year: 'numeric', month: 'long', day: 'numeric', weekday: 'long' })
    }
  },
  
  created() {
    this.loadDashboardData()
    this.updateTime()
    this.timeInterval = setInterval(this.updateTime, 1000)
  },
  destroyed() {
    if (this.timeInterval) {
      clearInterval(this.timeInterval)
    }
  }
}
</script>

<style scoped>
@import '../styles/apple-theme.css';

/* Apple 仪表盘主容器 */
.apple-dashboard {
  padding: 0;
  min-height: 100%;
  background: transparent;
}

/* 页面标题区域 - 增强版 */
.dashboard-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: var(--spacing-2xl);
  padding: var(--spacing-lg) 0;
}

.header-content h1 {
  margin: 0 0 var(--spacing-xs) 0;
  background: linear-gradient(135deg, var(--text-primary) 0%, var(--text-secondary) 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.header-content p {
  margin: 0;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: var(--spacing-lg);
}

.time-display {
  text-align: right;
  padding: var(--spacing-md);
  background: var(--bg-glass-light);
  border-radius: var(--radius-md);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border: 1px solid var(--border-ultralight);
}

.current-time {
  margin: 0 0 var(--spacing-xs) 0;
  font-weight: 600;
  color: var(--text-primary);
}

.current-date {
  margin: 0;
}

/* 统计卡片网格 */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: var(--spacing-lg);
  margin-bottom: var(--spacing-xl);
}

/* Apple 风格统计卡片 - 增强版 */
.apple-stat-card {
  background: var(--bg-glass);
  backdrop-filter: blur(20px) saturate(160%);
  -webkit-backdrop-filter: blur(20px) saturate(160%);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-lg);
  padding: var(--spacing-xl);
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  box-shadow: 
    0 4px 16px rgba(0, 0, 0, 0.08),
    inset 0 1px 0 rgba(255, 255, 255, 0.9);
  position: relative;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  gap: var(--spacing-lg);
}

.stat-background {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  opacity: 0.03;
  pointer-events: none;
}

.stat-pattern {
  width: 100%;
  height: 100%;
  background-image: radial-gradient(circle at 20% 50%, currentColor 2px, transparent 2px),
                    radial-gradient(circle at 80% 50%, currentColor 2px, transparent 2px);
  background-size: 40px 40px;
  background-position: 0 0, 20px 20px;
}

.apple-stat-card:hover {
  transform: translateY(-6px);
  box-shadow: 
    0 8px 32px rgba(0, 0, 0, 0.12),
    inset 0 1px 0 rgba(255, 255, 255, 1);
  border-color: var(--border-medium);
}

.apple-stat-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.15), transparent);
  transition: left 0.6s;
}

.apple-stat-card:hover::before {
  left: 100%;
}

/* 趋势指示器 */
.stat-trend {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: var(--spacing-sm);
}

.trend-indicator {
  display: flex;
  align-items: center;
  gap: var(--spacing-xs);
  padding: var(--spacing-xs) var(--spacing-sm);
  border-radius: var(--radius-sm);
  font-size: 12px;
  font-weight: 500;
}

.trend-indicator.positive {
  background: var(--apple-green-light);
  color: var(--apple-green);
}

.trend-indicator.negative {
  background: var(--apple-red-light);
  color: var(--apple-red);
}

.trend-indicator.neutral {
  background: var(--bg-glass-dark);
  color: var(--text-secondary);
}

.stat-action {
  cursor: pointer;
  transition: all 0.2s ease;
  opacity: 0.7;
}

.stat-action:hover {
  opacity: 1;
  transform: translateX(2px);
}

/* 统计图标包装器 */
.stat-icon-wrapper {
  flex-shrink: 0;
}

.stat-icon {
  width: 64px;
  height: 64px;
  border-radius: var(--radius-lg);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28px;
  color: white;
  box-shadow: var(--shadow-md);
  position: relative;
  overflow: hidden;
}

.stat-icon::after {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(135deg, rgba(255, 255, 255, 0.2), transparent);
  border-radius: inherit;
}

.stat-icon.equipment {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.stat-icon.booking {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}

.stat-icon.pending {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
}

.stat-icon.maintenance {
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
}

/* 统计内容 */
.stat-content {
  flex: 1;
  min-width: 0;
}

.stat-number {
  font-size: 36px;
  font-weight: 700;
  color: var(--text-primary);
  line-height: 1;
  margin-bottom: var(--spacing-xs);
  font-variant-numeric: tabular-nums;
}

.stat-label {
  font-size: 16px;
  color: var(--text-secondary);
  font-weight: 500;
  margin-bottom: var(--spacing-sm);
}

.stat-trend {
  display: flex;
  align-items: center;
  gap: var(--spacing-xs);
  color: var(--apple-blue);
  font-size: 14px;
  font-weight: 500;
  opacity: 0;
  transform: translateY(10px);
  transition: all 0.3s ease;
}

.apple-stat-card:hover .stat-trend {
  opacity: 1;
  transform: translateY(0);
}

.stat-trend .el-icon {
  font-size: 16px;
}

/* 仪表盘内容区域 */
.dashboard-content {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-xl);
}

.content-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: var(--spacing-lg);
}

/* Apple 风格内容卡片 */
.apple-content-card {
  background: var(--bg-glass);
  backdrop-filter: blur(20px) saturate(180%);
  -webkit-backdrop-filter: blur(20px) saturate(180%);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-sm);
  overflow: hidden;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.apple-content-card:hover {
  box-shadow: var(--shadow-md);
  border-color: var(--border-medium);
}

/* 卡片头部 */
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding: var(--spacing-lg);
  border-bottom: 1px solid var(--border-light);
  background: rgba(255, 255, 255, 0.5);
}

.header-content {
  flex: 1;
}

.card-title {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 var(--spacing-xs) 0;
  line-height: 1.3;
}

.card-subtitle {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0;
  font-weight: 400;
}

/* Apple 链接按钮 */
.apple-link-button {
  display: flex;
  align-items: center;
  gap: var(--spacing-xs);
  background: none;
  border: none;
  color: var(--apple-blue);
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  padding: var(--spacing-xs) var(--spacing-sm);
  border-radius: var(--radius-sm);
  transition: all 0.2s ease;
}

.apple-link-button:hover {
  background: rgba(0, 122, 255, 0.1);
  color: var(--apple-blue-hover);
}

.apple-link-button .el-icon {
  font-size: 16px;
  transition: transform 0.2s ease;
}

.apple-link-button:hover .el-icon {
  transform: translateX(2px);
}

/* 卡片内容 */
.card-content {
  padding: var(--spacing-lg);
}

/* Apple 表格包装器 */
.apple-table-wrapper {
  min-height: 200px;
}

/* 空状态 */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: var(--spacing-xl);
  color: var(--text-tertiary);
  text-align: center;
}

.empty-state .el-icon {
  font-size: 48px;
  margin-bottom: var(--spacing-md);
  opacity: 0.5;
}

.empty-state p {
  font-size: 14px;
  margin: 0;
}

/* 预约列表 */
.booking-list,
.equipment-list {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-sm);
}

.booking-item,
.equipment-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: var(--spacing-md);
  border-radius: var(--radius-md);
  background: rgba(255, 255, 255, 0.3);
  border: 1px solid var(--border-light);
  transition: all 0.2s ease;
}

.booking-item:hover,
.equipment-item:hover {
  background: rgba(255, 255, 255, 0.5);
  border-color: var(--border-medium);
  transform: translateX(2px);
}

.booking-info,
.equipment-info {
  flex: 1;
  min-width: 0;
}

.booking-title,
.equipment-title {
  font-size: 16px;
  font-weight: 500;
  color: var(--text-primary);
  margin-bottom: var(--spacing-xs);
  line-height: 1.3;
}

.booking-meta {
  display: flex;
  gap: var(--spacing-md);
  font-size: 14px;
  color: var(--text-secondary);
}

.equipment-location {
  font-size: 14px;
  color: var(--text-secondary);
}

/* Apple 标签 */
.apple-tag {
  display: inline-flex;
  align-items: center;
  padding: 4px 12px;
  border-radius: var(--radius-lg);
  font-size: 12px;
  font-weight: 500;
  line-height: 1;
  border: 1px solid;
}

.apple-tag.tag-success {
  background: rgba(52, 199, 89, 0.1);
  color: #34C759;
  border-color: rgba(52, 199, 89, 0.3);
}

.apple-tag.tag-warning {
  background: rgba(255, 149, 0, 0.1);
  color: #FF9500;
  border-color: rgba(255, 149, 0, 0.3);
}

.apple-tag.tag-danger {
  background: rgba(255, 59, 48, 0.1);
  color: #FF3B30;
  border-color: rgba(255, 59, 48, 0.3);
}

.apple-tag.tag-info {
  background: rgba(0, 122, 255, 0.1);
  color: var(--apple-blue);
  border-color: rgba(0, 122, 255, 0.3);
}

.apple-tag.tag-secondary {
  background: rgba(142, 142, 147, 0.1);
  color: #8E8E93;
  border-color: rgba(142, 142, 147, 0.3);
}

/* 快捷操作网格 */
.quick-actions-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: var(--spacing-md);
}

/* Apple 操作按钮 */
.apple-action-button {
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
  padding: var(--spacing-lg);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-md);
  background: rgba(255, 255, 255, 0.5);
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  text-align: left;
  position: relative;
  overflow: hidden;
}

.apple-action-button:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
  border-color: var(--border-medium);
}

.apple-action-button::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
  transition: left 0.5s;
}

.apple-action-button:hover::before {
  left: 100%;
}

.action-icon {
  width: 48px;
  height: 48px;
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  color: white;
  flex-shrink: 0;
  box-shadow: var(--shadow-sm);
}

.apple-action-button.primary .action-icon {
  background: linear-gradient(135deg, var(--apple-blue), var(--apple-blue-hover));
}

.apple-action-button.success .action-icon {
  background: linear-gradient(135deg, #34C759, #30B050);
}

.apple-action-button.warning .action-icon {
  background: linear-gradient(135deg, #FF9500, #E6850E);
}

.apple-action-button.info .action-icon {
  background: linear-gradient(135deg, #5AC8FA, #4A9FD1);
}

.action-content {
  flex: 1;
  min-width: 0;
}

.action-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: var(--spacing-xs);
  line-height: 1.3;
}

.action-desc {
  font-size: 14px;
  color: var(--text-secondary);
  line-height: 1.4;
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .content-row {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .stats-grid {
    grid-template-columns: 1fr;
  }
  
  .page-title {
    font-size: 28px;
  }
  
  .apple-stat-card {
    padding: var(--spacing-md);
  }
  
  .stat-icon {
    width: 56px;
    height: 56px;
    font-size: 24px;
  }
  
  .stat-number {
    font-size: 32px;
  }
  
  .quick-actions-grid {
    grid-template-columns: 1fr;
  }
  
  .card-header {
    flex-direction: column;
    align-items: flex-start;
    gap: var(--spacing-sm);
  }
  
  .apple-link-button {
    align-self: flex-end;
  }
}

@media (max-width: 480px) {
  .page-title {
    font-size: 24px;
  }
  
  .apple-stat-card {
    flex-direction: column;
    text-align: center;
    gap: var(--spacing-md);
  }
  
  .stat-content {
    width: 100%;
  }
  
  .booking-meta {
    flex-direction: column;
    gap: var(--spacing-xs);
  }
  
  .apple-action-button {
    flex-direction: column;
    text-align: center;
    gap: var(--spacing-sm);
  }
}
</style>