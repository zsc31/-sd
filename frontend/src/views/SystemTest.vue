<template>
  <div class="system-test">
    <el-card>
      <template #header>
        <h3>系统连接测试</h3>
      </template>
      
      <el-row :gutter="20">
        <el-col :span="12">
          <el-card>
            <template #header>
              <span>后端API连接</span>
            </template>
            <div class="test-item">
              <el-button @click="testApiRoot" :loading="loading.apiRoot">
                测试API根路径
              </el-button>
              <div class="test-result" v-if="results.apiRoot">
                <el-tag :type="results.apiRoot.success ? 'success' : 'danger'">
                  {{ results.apiRoot.success ? '连接成功' : '连接失败' }}
                </el-tag>
                <pre v-if="results.apiRoot.data">{{ JSON.stringify(results.apiRoot.data, null, 2) }}</pre>
                <div v-if="results.apiRoot.error" class="error-msg">
                  {{ results.apiRoot.error }}
                </div>
              </div>
            </div>
            
            <div class="test-item">
              <el-button @click="testCsrfToken" :loading="loading.csrf">
                测试CSRF Token
              </el-button>
              <div class="test-result" v-if="results.csrf">
                <el-tag :type="results.csrf.success ? 'success' : 'danger'">
                  {{ results.csrf.success ? '获取成功' : '获取失败' }}
                </el-tag>
                <div v-if="results.csrf.token" class="token-display">
                  Token: {{ results.csrf.token.substring(0, 20) }}...
                </div>
                <div v-if="results.csrf.error" class="error-msg">
                  {{ results.csrf.error }}
                </div>
              </div>
            </div>
          </el-card>
        </el-col>
        
        <el-col :span="12">
          <el-card>
            <template #header>
              <span>认证系统测试</span>
            </template>
            <div class="test-item">
              <el-button @click="testCurrentUser" :loading="loading.currentUser">
                测试当前用户
              </el-button>
              <div class="test-result" v-if="results.currentUser">
                <el-tag :type="results.currentUser.success ? 'success' : 'warning'">
                  {{ results.currentUser.success ? '已登录' : '未登录' }}
                </el-tag>
                <pre v-if="results.currentUser.data">{{ JSON.stringify(results.currentUser.data, null, 2) }}</pre>
                <div v-if="results.currentUser.error" class="error-msg">
                  {{ results.currentUser.error }}
                </div>
              </div>
            </div>
            
            <div class="test-item">
              <el-form inline>
                <el-form-item label="用户名">
                  <el-input v-model="testLogin.username" placeholder="admin" />
                </el-form-item>
                <el-form-item label="密码">
                  <el-input v-model="testLogin.password" type="password" placeholder="admin123" />
                </el-form-item>
                <el-form-item>
                  <el-button @click="testLoginApi" :loading="loading.login" type="primary">
                    测试登录
                  </el-button>
                </el-form-item>
              </el-form>
              <div class="test-result" v-if="results.login">
                <el-tag :type="results.login.success ? 'success' : 'danger'">
                  {{ results.login.success ? '登录成功' : '登录失败' }}
                </el-tag>
                <pre v-if="results.login.data">{{ JSON.stringify(results.login.data, null, 2) }}</pre>
                <div v-if="results.login.error" class="error-msg">
                  {{ results.login.error }}
                </div>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
      
      <el-row style="margin-top: 20px;">
        <el-col :span="24">
          <el-card>
            <template #header>
              <span>系统信息</span>
            </template>
            <el-descriptions :column="2" border>
              <el-descriptions-item label="前端地址">
                {{ frontendUrl }}
              </el-descriptions-item>
              <el-descriptions-item label="后端地址">
                {{ backendUrl }}
              </el-descriptions-item>
              <el-descriptions-item label="当前时间">
                {{ currentTime }}
              </el-descriptions-item>
              <el-descriptions-item label="浏览器">
                {{ browserInfo }}
              </el-descriptions-item>
            </el-descriptions>
          </el-card>
        </el-col>
      </el-row>
    </el-card>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'SystemTest',
  data() {
    return {
      loading: {
        apiRoot: false,
        csrf: false,
        currentUser: false,
        login: false
      },
      results: {
        apiRoot: null,
        csrf: null,
        currentUser: null,
        login: null
      },
      testLogin: {
        username: 'admin',
        password: 'admin123'
      },
      frontendUrl: window.location.origin,
      backendUrl: 'http://localhost:8000',
      currentTime: new Date().toLocaleString()
    }
  },
  computed: {
    browserInfo() { // 安全获取浏览器信息
      if (typeof navigator !== 'undefined' && navigator.userAgent) {
        return navigator.userAgent.split(' ')[0] || '未知浏览器'
      }
      return '浏览器信息不可用'
    }
  },
  methods: {
    async testApiRoot() {
      this.loading.apiRoot = true
      try {
        const response = await axios.get('http://localhost:8000/api/', {
          withCredentials: true
        })
        this.results.apiRoot = {
          success: true,
          data: response.data
        }
      } catch (error) {
        this.results.apiRoot = {
          success: false,
          error: error.message,
          data: error.response?.data
        }
      } finally {
        this.loading.apiRoot = false
      }
    },
    
    async testCsrfToken() {
      this.loading.csrf = true
      try {
        const response = await axios.get('http://localhost:8000/api/csrf/', {
          withCredentials: true
        })
        this.results.csrf = {
          success: true,
          token: response.data.csrfToken
        }
      } catch (error) {
        this.results.csrf = {
          success: false,
          error: error.message
        }
      } finally {
        this.loading.csrf = false
      }
    },
    
    async testCurrentUser() {
      this.loading.currentUser = true
      try {
        const response = await this.$http.get('/auth/current-user/')
        this.results.currentUser = {
          success: true,
          data: response.data
        }
      } catch (error) {
        this.results.currentUser = {
          success: false,
          error: error.message,
          data: error.response?.data
        }
      } finally {
        this.loading.currentUser = false
      }
    },
    
    async testLoginApi() {
      this.loading.login = true
      try {
        const response = await this.$http.post('/auth/login/', this.testLogin)
        this.results.login = {
          success: true,
          data: response.data
        }
        // 登录成功后重新测试当前用户
        setTimeout(() => {
          this.testCurrentUser()
        }, 1000)
      } catch (error) {
        this.results.login = {
          success: false,
          error: error.message,
          data: error.response?.data
        }
      } finally {
        this.loading.login = false
      }
    }
  },
  
  mounted() {
    // 自动运行基础测试
    this.testApiRoot()
    this.testCsrfToken()
    this.testCurrentUser()
    
    // 更新时间
    setInterval(() => {
      this.currentTime = new Date().toLocaleString()
    }, 1000)
  }
}
</script>

<style scoped>
.system-test {
  padding: 20px;
}

.test-item {
  margin-bottom: 20px;
  padding: 15px;
  border: 1px solid #ebeef5;
  border-radius: 4px;
}

.test-result {
  margin-top: 10px;
  padding: 10px;
  background-color: #f5f7fa;
  border-radius: 4px;
}

.error-msg {
  color: #f56c6c;
  margin-top: 5px;
  font-size: 12px;
}

.token-display {
  font-family: monospace;
  font-size: 12px;
  color: #67c23a;
  margin-top: 5px;
}

pre {
  background-color: #f4f4f5;
  padding: 10px;
  border-radius: 4px;
  font-size: 12px;
  max-height: 200px;
  overflow-y: auto;
}
</style>