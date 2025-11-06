<template>
  <div class="debug-page">
    <el-card>
      <h2>审批页面调试信息</h2>
      
      <el-divider content-position="left">用户认证状态</el-divider>
      <el-descriptions :column="2" border>
        <el-descriptions-item label="是否已认证">
          <el-tag :type="isAuthenticated ? 'success' : 'danger'">
            {{ isAuthenticated ? '已认证' : '未认证' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="用户角色">
          <el-tag>{{ userInfo.role || '无' }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="用户姓名">{{ userInfo.real_name || '无' }}</el-descriptions-item>
        <el-descriptions-item label="用户名">{{ userInfo.username || '无' }}</el-descriptions-item>
        <el-descriptions-item label="可以审批">
          <el-tag :type="canApprove ? 'success' : 'danger'">
            {{ canApprove ? '是' : '否' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="API基础URL">{{ apiBaseUrl }}</el-descriptions-item>
      </el-descriptions>
      
      <el-divider content-position="left">API测试</el-divider>
      <el-space direction="vertical" style="width: 100%">
        <el-button @click="testCurrentUser" :loading="loading.currentUser">
          测试当前用户API
        </el-button>
        <el-button @click="testPendingAPI" :loading="loading.pending">
          测试待审批API
        </el-button>
        <el-button @click="testStatsAPI" :loading="loading.stats">
          测试统计API
        </el-button>
      </el-space>
      
      <el-divider content-position="left">API响应结果</el-divider>
      <el-card v-if="apiResults.length > 0">
        <div v-for="(result, index) in apiResults" :key="index" class="api-result">
          <h4>{{ result.title }}</h4>
          <el-tag :type="result.success ? 'success' : 'danger'">
            {{ result.success ? '成功' : '失败' }}
          </el-tag>
          <pre>{{ result.data }}</pre>
        </div>
      </el-card>
      <el-empty v-else description="暂无API测试结果" />
      
      <el-divider content-position="left">快速操作</el-divider>
      <el-space>
        <el-button @click="goToLogin" type="primary">前往登录</el-button>
        <el-button @click="clearResults">清空结果</el-button>
        <el-button @click="refreshAuth">刷新认证状态</el-button>
      </el-space>
    </el-card>
  </div>
</template>

<script>
import { ref, reactive, computed } from 'vue'
import { useStore } from 'vuex'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import api from '@/utils/api'

export default {
  name: 'ApprovalDebug',
  setup() {
    const store = useStore()
    const router = useRouter()
    
    const loading = reactive({
      currentUser: false,
      pending: false,
      stats: false
    })
    
    const apiResults = ref([])
    
    const isAuthenticated = computed(() => store.getters['user/isAuthenticated'])
    const userInfo = computed(() => store.getters['user/userInfo'])
    const canApprove = computed(() => store.getters['user/canApprove'])
    
    const apiBaseUrl = api.defaults.baseURL
    
    const addResult = (title, success, data) => {
      apiResults.value.unshift({
        title,
        success,
        data: typeof data === 'object' ? JSON.stringify(data, null, 2) : data,
        timestamp: new Date().toLocaleString()
      })
    }
    
    const testCurrentUser = async () => {
      loading.currentUser = true
      try {
        const response = await api.get('/auth/current-user/')
        addResult('当前用户API', true, response.data)
        ElMessage.success('当前用户API调用成功')
      } catch (error) {
        addResult('当前用户API', false, {
          status: error.response?.status,
          message: error.response?.data?.detail || error.message,
          url: error.config?.url
        })
        ElMessage.error('当前用户API调用失败')
      } finally {
        loading.currentUser = false
      }
    }
    
    const testPendingAPI = async () => {
      loading.pending = true
      try {
        const response = await api.get('/approval/pending/')
        addResult('待审批API', true, {
          count: response.data.count || response.data.length,
          results: response.data.results || response.data
        })
        ElMessage.success('待审批API调用成功')
      } catch (error) {
        addResult('待审批API', false, {
          status: error.response?.status,
          message: error.response?.data?.detail || error.message,
          url: error.config?.url
        })
        ElMessage.error('待审批API调用失败')
      } finally {
        loading.pending = false
      }
    }
    
    const testStatsAPI = async () => {
      loading.stats = true
      try {
        const response = await api.get('/approval/stats/')
        addResult('统计API', true, response.data)
        ElMessage.success('统计API调用成功')
      } catch (error) {
        addResult('统计API', false, {
          status: error.response?.status,
          message: error.response?.data?.detail || error.message,
          url: error.config?.url
        })
        ElMessage.error('统计API调用失败')
      } finally {
        loading.stats = false
      }
    }
    
    const goToLogin = () => {
      router.push('/login')
    }
    
    const clearResults = () => {
      apiResults.value = []
    }
    
    const refreshAuth = async () => {
      try {
        await store.dispatch('user/checkAuth')
        ElMessage.success('认证状态已刷新')
      } catch (error) {
        ElMessage.error('刷新认证状态失败')
      }
    }
    
    return {
      loading,
      apiResults,
      isAuthenticated,
      userInfo,
      canApprove,
      apiBaseUrl,
      testCurrentUser,
      testPendingAPI,
      testStatsAPI,
      goToLogin,
      clearResults,
      refreshAuth
    }
  }
}
</script>

<style scoped>
.debug-page {
  padding: 20px;
}

.api-result {
  margin-bottom: 20px;
  padding: 15px;
  border: 1px solid #ddd;
  border-radius: 4px;
  background-color: #f9f9f9;
}

.api-result h4 {
  margin: 0 0 10px 0;
  color: #333;
}

.api-result pre {
  background-color: #f5f5f5;
  padding: 10px;
  border-radius: 4px;
  overflow-x: auto;
  font-size: 12px;
  margin-top: 10px;
}
</style>