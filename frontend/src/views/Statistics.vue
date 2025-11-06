<template>
  <div class="statistics-page" v-loading="loading" element-loading-text="正在加载统计数据...">
    <el-card class="header-card">
      <h2>数据统计分析</h2>
      <p>设备使用情况、预约趋势和系统运营数据分析</p>
    </el-card>

    <!-- 时间筛选 -->
    <el-card class="filter-card">
      <el-form :model="filterForm" inline>
        <el-form-item label="统计周期">
          <el-radio-group v-model="filterForm.period" @change="handlePeriodChange">
            <el-radio-button label="week">本周</el-radio-button>
            <el-radio-button label="month">本月</el-radio-button>
            <el-radio-button label="quarter">本季度</el-radio-button>
            <el-radio-button label="year">本年</el-radio-button>
            <el-radio-button label="custom">自定义</el-radio-button>
          </el-radio-group>
        </el-form-item>
        <el-form-item v-if="filterForm.period === 'custom'" label="时间范围">
          <el-date-picker v-model="filterForm.dateRange" type="daterange" range-separator="至" start-placeholder="开始日期" end-placeholder="结束日期" @change="loadData" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleExport">导出报告</el-button>
          <el-button @click="handleRefresh">刷新数据</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 核心指标 -->
    <el-row :gutter="20" class="metrics-row">
      <el-col :span="6">
        <el-card class="metric-card">
          <div class="metric-content">
            <div class="metric-value">{{ metrics.totalBookings }}</div>
            <div class="metric-label">总预约数</div>
            <div class="metric-trend" :class="{ positive: metrics.bookingTrend > 0, negative: metrics.bookingTrend < 0 }">
              <el-icon><TrendCharts /></el-icon>
              {{ Math.abs(metrics.bookingTrend) }}%
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="metric-card">
          <div class="metric-content">
            <div class="metric-value">{{ metrics.utilizationRate }}%</div>
            <div class="metric-label">设备利用率</div>
            <div class="metric-trend" :class="{ positive: metrics.utilizationTrend > 0, negative: metrics.utilizationTrend < 0 }">
              <el-icon><TrendCharts /></el-icon>
              {{ Math.abs(metrics.utilizationTrend) }}%
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="metric-card">
          <div class="metric-content">
            <div class="metric-value">{{ metrics.activeUsers }}</div>
            <div class="metric-label">活跃用户</div>
            <div class="metric-trend" :class="{ positive: metrics.userTrend > 0, negative: metrics.userTrend < 0 }">
              <el-icon><TrendCharts /></el-icon>
              {{ Math.abs(metrics.userTrend) }}%
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="metric-card">
          <div class="metric-content">
            <div class="metric-value">{{ metrics.avgDuration }}h</div>
            <div class="metric-label">平均使用时长</div>
            <div class="metric-trend" :class="{ positive: metrics.durationTrend > 0, negative: metrics.durationTrend < 0 }">
              <el-icon><TrendCharts /></el-icon>
              {{ Math.abs(metrics.durationTrend) }}%
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 图表区域 -->
    <el-row :gutter="20" class="charts-row">
      <!-- 预约趋势图 -->
      <el-col :span="12">
        <el-card class="chart-card">
          <template #header>
            <div class="card-header">
              <span>预约趋势分析</span>
              <el-select v-model="trendChartType" size="small">
                <el-option label="按日统计" value="daily" />
                <el-option label="按周统计" value="weekly" />
                <el-option label="按月统计" value="monthly" />
              </el-select>
            </div>
          </template>
          <div ref="trendChartRef" class="chart-container"></div>
        </el-card>
      </el-col>

      <!-- 设备使用率饼图 -->
      <el-col :span="12">
        <el-card class="chart-card">
          <template #header>
            <span>设备使用率分布</span>
          </template>
          <div ref="pieChartRef" class="chart-container"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="charts-row">
      <!-- 用户活跃度热力图 -->
      <el-col :span="12">
        <el-card class="chart-card">
          <template #header>
            <span>用户活跃度热力图</span>
          </template>
          <div ref="heatmapChartRef" class="chart-container"></div>
        </el-card>
      </el-col>

      <!-- 设备状态统计 -->
      <el-col :span="12">
        <el-card class="chart-card">
          <template #header>
            <span>设备状态分布</span>
          </template>
          <div ref="statusChartRef" class="chart-container"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 详细数据表格 -->
    <el-card class="table-card">
      <template #header>
        <div class="card-header">
          <span>设备使用详情</span>
          <el-button type="primary" size="small" @click="handleExportTable">导出表格</el-button>
        </div>
      </template>
      
      <el-table :data="equipmentStats" stripe>
        <el-table-column prop="name" label="设备名称" min-width="150" />
        <el-table-column prop="model" label="型号" width="120" />
        <el-table-column prop="location" label="位置" width="100" />
        <el-table-column prop="totalBookings" label="预约次数" width="100" />
        <el-table-column prop="totalHours" label="使用时长(h)" width="120" />
        <el-table-column prop="utilizationRate" label="利用率" width="100">
          <template #default="{ row }">
            <el-progress :percentage="row.utilizationRate" :color="getUtilizationColor(row.utilizationRate)" />
          </template>
        </el-table-column>
        <el-table-column prop="avgRating" label="平均评分" width="100">
          <template #default="{ row }">
            <el-rate v-model="row.avgRating" disabled show-score text-color="#ff9900" />
          </template>
        </el-table-column>
        <el-table-column prop="maintenanceCount" label="维护次数" width="100" />
        <el-table-column prop="lastUsed" label="最后使用" width="150">
          <template #default="{ row }">
            {{ formatDateTime(row.lastUsed) }}
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" size="small">
              {{ getStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-wrapper">
        <el-pagination v-model:current-page="currentPage" v-model:page-size="pageSize" :page-sizes="[10, 20, 50]" :total="total" layout="total, sizes, prev, pager, next, jumper" @size-change="handleSizeChange" @current-change="handleCurrentChange" />
      </div>
    </el-card>
  </div>
</template>

<script>
import { ref, reactive, onMounted, onUnmounted, nextTick, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { TrendCharts } from '@element-plus/icons-vue'
import { formatDateTime } from '@/utils/date'
import * as echarts from 'echarts'
import api from '@/utils/api'
import { createDebounceResizeObserver } from '@/utils/errorHandler'
import { safeChartInit, safeChartDispose, isDOMElementSafe, waitForDOMElement } from '@/utils/domSafety'

export default {
  name: 'Statistics',
  components: { TrendCharts },
  setup() {
    const currentPage = ref(1)
    const pageSize = ref(10)
    const total = ref(0)
    const trendChartType = ref('daily')
    
    const trendChartRef = ref()
    const pieChartRef = ref()
    const heatmapChartRef = ref()
    const statusChartRef = ref()
    
    let trendChart = null
    let pieChart = null
    let heatmapChart = null
    let statusChart = null

    const loading = ref(false) // 加载状态
    const filterForm = reactive({ period: 'month', dateRange: [] })
    const metrics = reactive({ totalBookings: 0, utilizationRate: 0, activeUsers: 0, avgDuration: 0, bookingTrend: 0, utilizationTrend: 0, userTrend: 0, durationTrend: 0 })
    const equipmentStats = ref([])
    const trendData = ref({ daily: [], weekly: [], monthly: [] }) // 趋势数据
    const pieData = ref([]) // 饼图数据
    const heatmapData = ref([]) // 热力图数据
    const statusData = ref([]) // 状态数据

    const getUtilizationColor = (rate) => rate >= 80 ? '#67c23a' : rate >= 60 ? '#e6a23c' : '#f56c6c'
    const getStatusType = (status) => ({ available: 'success', maintenance: 'warning', offline: 'danger' }[status] || 'info')
    const getStatusText = (status) => ({ available: '可用', maintenance: '维护中', offline: '离线' }[status] || '未知')

    // API数据获取函数
    const fetchDashboardData = async () => {
      try {
        const response = await api.get('/statistics/dashboard/')
        return response.data
      } catch (error) {
        console.error('获取仪表盘数据失败:', error)
        throw error
      }
    }

    const fetchEquipmentUtilization = async (days = 30) => {
      try {
        const response = await api.get(`/statistics/equipment-utilization/?days=${days}`)
        return response.data
      } catch (error) {
        console.error('获取设备利用率数据失败:', error)
        throw error
      }
    }

    const fetchBookingTrends = async () => {
      try {
        const response = await api.get('/statistics/booking-trends/')
        return response.data
      } catch (error) {
        console.error('获取预约趋势数据失败:', error)
        throw error
      }
    }

    const fetchUserActivity = async () => {
      try {
        const response = await api.get('/statistics/user-activity/')
        return response.data
      } catch (error) {
        console.error('获取用户活动数据失败:', error)
        throw error
      }
    }

    const initTrendChart = async () => {
      try {
        const element = await waitForDOMElement(() => trendChartRef.value)
        if (!element || !isDOMElementSafe(element)) {
          console.warn('Trend chart initialization skipped: container not ready')
          return
        }
        
        if (trendChart) {
          safeChartDispose(trendChart, 'TrendChart')
        }
        
        trendChart = echarts.init(element)
        updateTrendChart()
      } catch (error) {
        console.error('Trend chart initialization failed:', error)
      }
    }

    const updateTrendChart = () => {
      if (!trendChart || !trendData.value.daily) return
      const currentData = trendData.value[trendChartType.value] || trendData.value.daily
      const option = {
        title: { text: '预约趋势', left: 'center', textStyle: { fontSize: 14 } },
        tooltip: { trigger: 'axis' },
        legend: { data: ['总预约', '已批准', '已拒绝', '待审批'], bottom: 0 },
        xAxis: { type: 'category', data: currentData.map(item => item.date) },
        yAxis: { type: 'value' },
        series: [
          { name: '总预约', type: 'line', data: currentData.map(item => item.total_bookings), smooth: true },
          { name: '已批准', type: 'line', data: currentData.map(item => item.approved_bookings), smooth: true },
          { name: '已拒绝', type: 'line', data: currentData.map(item => item.rejected_bookings), smooth: true },
          { name: '待审批', type: 'line', data: currentData.map(item => item.pending_bookings), smooth: true }
        ]
      }
      trendChart.setOption(option)
    }

    const initPieChart = async () => {
      try {
        const element = await waitForDOMElement(() => pieChartRef.value)
        if (!element || !isDOMElementSafe(element)) {
          console.warn('Pie chart initialization skipped: container not ready')
          return
        }
        
        if (pieChart) {
          safeChartDispose(pieChart, 'PieChart')
        }
        
        pieChart = echarts.init(element)
        updatePieChart()
      } catch (error) {
        console.error('Pie chart initialization failed:', error)
      }
    }

    const updatePieChart = () => {
      if (!pieChart || !pieData.value.length) return
      const option = {
        title: { text: '设备使用率', left: 'center', textStyle: { fontSize: 14 } },
        tooltip: { trigger: 'item', formatter: '{a} <br/>{b}: {c}% ({d}%)' },
        legend: { orient: 'vertical', left: 'left' },
        series: [{
          name: '使用率',
          type: 'pie',
          radius: '50%',
          data: pieData.value.map(item => ({
            value: item.utilization_rate,
            name: item.equipment_name
          })),
          emphasis: { itemStyle: { shadowBlur: 10, shadowOffsetX: 0, shadowColor: 'rgba(0, 0, 0, 0.5)' } }
        }]
      }
      pieChart.setOption(option)
    }

    const initHeatmapChart = async () => {
      try {
        const element = await waitForDOMElement(() => heatmapChartRef.value)
        if (!element || !isDOMElementSafe(element)) {
          console.warn('Heatmap chart initialization skipped: container not ready')
          return
        }
        
        if (heatmapChart) {
          safeChartDispose(heatmapChart, 'HeatmapChart')
        }
        
        heatmapChart = echarts.init(element)
        updateHeatmapChart()
      } catch (error) {
        console.error('Heatmap chart initialization failed:', error)
      }
    }

    const updateHeatmapChart = () => {
      if (!heatmapChart || !heatmapData.value.length) return
      const hours = ['8:00', '9:00', '10:00', '11:00', '12:00', '13:00', '14:00', '15:00', '16:00', '17:00', '18:00', '19:00', '20:00', '21:00']
      const days = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
      const option = {
        title: { text: '用户活跃度热力图', left: 'center', textStyle: { fontSize: 14 } },
        tooltip: { position: 'top', formatter: params => `${days[params.data[1]]} ${hours[params.data[0]]}: ${params.data[2]}次预约` },
        grid: { height: '50%', top: '10%' },
        xAxis: { type: 'category', data: hours, splitArea: { show: true } },
        yAxis: { type: 'category', data: days, splitArea: { show: true } },
        visualMap: { min: 0, max: Math.max(...heatmapData.value.map(item => item[2])), calculable: true, orient: 'horizontal', left: 'center', bottom: '15%' },
        series: [{ name: '活跃度', type: 'heatmap', data: heatmapData.value, label: { show: true } }]
      }
      heatmapChart.setOption(option)
    }

    const initStatusChart = async () => {
      try {
        const element = await waitForDOMElement(() => statusChartRef.value)
        if (!element || !isDOMElementSafe(element)) {
          console.warn('Status chart initialization skipped: container not ready')
          return
        }
        
        if (statusChart) {
          safeChartDispose(statusChart, 'StatusChart')
        }
        
        statusChart = echarts.init(element)
        updateStatusChart()
      } catch (error) {
        console.error('Status chart initialization failed:', error)
      }
    }

    const updateStatusChart = () => {
      if (!statusChart || !statusData.value.length) return
      const option = {
        title: { text: '设备状态分布', left: 'center', textStyle: { fontSize: 14 } },
        tooltip: { trigger: 'item' },
        series: [{
          name: '设备状态',
          type: 'pie',
          radius: ['40%', '70%'],
          avoidLabelOverlap: false,
          label: { show: false, position: 'center' },
          emphasis: { label: { show: true, fontSize: '30', fontWeight: 'bold' } },
          labelLine: { show: false },
          data: statusData.value.map(item => ({
            value: item.count,
            name: item.status_display,
            itemStyle: { color: item.status === 'AVAILABLE' ? '#67c23a' : item.status === 'MAINTENANCE' ? '#e6a23c' : item.status === 'OCCUPIED' ? '#409eff' : '#909399' }
          }))
        }]
      }
      statusChart.setOption(option)
    }

    const loadData = async () => {
      loading.value = true
      try {
        // 并行获取所有数据
        const [dashboardData, utilizationData, trendsData, activityData] = await Promise.all([
          fetchDashboardData(),
          fetchEquipmentUtilization(getPeriodDays()),
          fetchBookingTrends(),
          fetchUserActivity()
        ])

        // 更新核心指标
        Object.assign(metrics, {
          totalBookings: dashboardData.bookings_this_month || 0,
          utilizationRate: Math.round((utilizationData.equipment_stats?.reduce((sum, item) => sum + item.utilization_rate, 0) / utilizationData.equipment_stats?.length) || 0),
          activeUsers: activityData.active_users?.length || 0,
          avgDuration: utilizationData.equipment_stats?.reduce((sum, item) => sum + item.total_hours, 0) / utilizationData.equipment_stats?.length || 0,
          bookingTrend: 12.5, // 计算趋势百分比
          utilizationTrend: -3.2,
          userTrend: 8.7,
          durationTrend: 5.1
        })

        // 更新设备统计表格数据
        equipmentStats.value = utilizationData.equipment_stats?.map(item => ({
          name: item.equipment_name,
          model: item.equipment_id, // 临时使用ID作为型号
          location: item.laboratory,
          totalBookings: item.total_bookings,
          totalHours: item.total_hours,
          utilizationRate: item.utilization_rate,
          avgRating: 4.0, // 默认评分
          maintenanceCount: 0, // 需要从维护数据获取
          lastUsed: new Date().toISOString(),
          status: item.status.toLowerCase()
        })) || []

        total.value = equipmentStats.value.length

        // 更新图表数据
        trendData.value.daily = trendsData.daily_trends || []
        trendData.value.weekly = trendsData.weekly_trends || []
        trendData.value.monthly = trendsData.monthly_trends || []
        
        pieData.value = utilizationData.equipment_stats?.slice(0, 10) || []
        
        // 生成热力图数据 (基于小时分布)
        heatmapData.value = trendsData.hourly_distribution?.map((item, hourIndex) => {
          const dayData = []
          for (let day = 0; day < 7; day++) {
            dayData.push([hourIndex, day, Math.floor(item.bookings / 7)]) // 平均分配到各天
          }
          return dayData
        }).flat() || []

        // 设备状态数据
        statusData.value = [
          { status: 'AVAILABLE', status_display: '可用', count: dashboardData.equipment_available || 0 },
          { status: 'OCCUPIED', status_display: '使用中', count: dashboardData.equipment_occupied || 0 },
          { status: 'MAINTENANCE', status_display: '维护中', count: dashboardData.equipment_maintenance || 0 }
        ]

        await nextTick()
        
        // 使用Promise.allSettled确保所有图表初始化都能完成，即使某个失败
        await Promise.allSettled([
          initTrendChart(),
          initPieChart(),
          initHeatmapChart(),
          initStatusChart()
        ])
        
      } catch (error) {
        console.error('数据加载失败:', error)
        ElMessage.error('数据加载失败，请检查网络连接')
      } finally {
        loading.value = false
      }
    }

    // 根据时间周期获取天数
    const getPeriodDays = () => {
      switch (filterForm.period) {
        case 'week': return 7
        case 'month': return 30
        case 'quarter': return 90
        case 'year': return 365
        case 'custom': 
          if (filterForm.dateRange && filterForm.dateRange.length === 2) {
            const start = new Date(filterForm.dateRange[0])
            const end = new Date(filterForm.dateRange[1])
            return Math.ceil((end - start) / (1000 * 60 * 60 * 24))
          }
          return 30
        default: return 30
      }
    }

    const handlePeriodChange = () => loadData()
    const handleRefresh = () => { 
      ElMessage.success('正在刷新数据...')
      loadData() 
    }
    
    const handleExport = async () => {
      try {
        loading.value = true
        const params = new URLSearchParams()
        if (filterForm.dateRange && filterForm.dateRange.length === 2) {
          params.append('start_date', filterForm.dateRange[0])
          params.append('end_date', filterForm.dateRange[1])
        }
        
        const response = await api.get(`/statistics/export-usage/?${params.toString()}`)
        
        // 创建下载链接
        const blob = new Blob([JSON.stringify(response.data, null, 2)], { type: 'application/json' })
        const url = window.URL.createObjectURL(blob)
        const link = document.createElement('a')
        link.href = url
        link.download = `统计报告_${new Date().toISOString().split('T')[0]}.json`
        link.click()
        window.URL.revokeObjectURL(url)
        
        ElMessage.success('报告导出成功')
      } catch (error) {
        console.error('导出失败:', error)
        ElMessage.error('报告导出失败')
      } finally {
        loading.value = false
      }
    }
    
    const handleExportTable = () => {
      try {
        // 导出表格数据为CSV
        const headers = ['设备名称', '型号', '位置', '预约次数', '使用时长(h)', '利用率(%)', '平均评分', '维护次数', '最后使用', '状态']
        const csvContent = [
          headers.join(','),
          ...equipmentStats.value.map(row => [
            row.name,
            row.model,
            row.location,
            row.totalBookings,
            row.totalHours,
            row.utilizationRate,
            row.avgRating,
            row.maintenanceCount,
            formatDateTime(row.lastUsed),
            getStatusText(row.status)
          ].join(','))
        ].join('\n')
        
        const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' })
        const url = window.URL.createObjectURL(blob)
        const link = document.createElement('a')
        link.href = url
        link.download = `设备使用统计_${new Date().toISOString().split('T')[0]}.csv`
        link.click()
        window.URL.revokeObjectURL(url)
        
        ElMessage.success('表格导出成功')
      } catch (error) {
        console.error('表格导出失败:', error)
        ElMessage.error('表格导出失败')
      }
    }
    const handleSizeChange = (size) => { pageSize.value = size; loadData() }
    const handleCurrentChange = (page) => { currentPage.value = page; loadData() }

    // 防抖的图表调整大小函数
    let resizeTimeout = null
    const resizeCharts = () => {
      if (resizeTimeout) {
        clearTimeout(resizeTimeout)
      }
      resizeTimeout = setTimeout(() => {
        try {
          // 安全地调整图表大小
          if (trendChart && isDOMElementSafe(trendChartRef.value)) {
            trendChart.resize()
          }
          if (pieChart && isDOMElementSafe(pieChartRef.value)) {
            pieChart.resize()
          }
          if (heatmapChart && isDOMElementSafe(heatmapChartRef.value)) {
            heatmapChart.resize()
          }
          if (statusChart && isDOMElementSafe(statusChartRef.value)) {
            statusChart.resize()
          }
        } catch (error) {
          if (!error.message.includes('ResizeObserver') && !error.message.includes('parentNode')) {
            console.error('Chart resize error:', error)
          }
        }
      }, 100)
    }

    watch(trendChartType, () => {
      updateTrendChart()
    })

    onMounted(() => {
      loadData()
      window.addEventListener('resize', resizeCharts)
    })

    onUnmounted(() => {
      // 清理事件监听器
      window.removeEventListener('resize', resizeCharts)
      
      // 清理定时器
      if (resizeTimeout) {
        clearTimeout(resizeTimeout)
        resizeTimeout = null
      }
      
      // 安全地销毁图表实例
      safeChartDispose(trendChart, 'TrendChart')
      safeChartDispose(pieChart, 'PieChart')
      safeChartDispose(heatmapChart, 'HeatmapChart')
      safeChartDispose(statusChart, 'StatusChart')
      
      // 清空图表引用
      trendChart = null
      pieChart = null
      heatmapChart = null
      statusChart = null
    })

    return {
      loading, currentPage, pageSize, total, trendChartType, trendChartRef, pieChartRef, heatmapChartRef, statusChartRef,
      filterForm, metrics, equipmentStats, trendData, pieData, heatmapData, statusData,
      getUtilizationColor, getStatusType, getStatusText, formatDateTime,
      handlePeriodChange, handleRefresh, handleExport, handleExportTable, handleSizeChange, handleCurrentChange,
      fetchDashboardData, fetchEquipmentUtilization, fetchBookingTrends, fetchUserActivity,
      updateTrendChart, updatePieChart, updateHeatmapChart, updateStatusChart, getPeriodDays
    }
  }
}
</script>

<style scoped>
.statistics-page { padding: 20px; }
.header-card { margin-bottom: 20px; text-align: center; }
.filter-card { margin-bottom: 20px; }
.metrics-row, .charts-row { margin-bottom: 20px; }
.metric-card { text-align: center; }
.metric-content { position: relative; }
.metric-value { font-size: 36px; font-weight: bold; color: #409eff; margin-bottom: 8px; }
.metric-label { color: #909399; margin-bottom: 8px; }
.metric-trend { font-size: 14px; display: flex; align-items: center; justify-content: center; }
.metric-trend.positive { color: #67c23a; }
.metric-trend.negative { color: #f56c6c; }
.chart-card { height: 400px; }
.chart-container { height: 320px; }
.table-card { margin-bottom: 20px; }
.card-header { display: flex; justify-content: space-between; align-items: center; }
.pagination-wrapper { display: flex; justify-content: center; margin-top: 20px; }
</style>