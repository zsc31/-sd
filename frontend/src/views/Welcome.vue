<template>
  <div class="welcome">
    <div class="welcome-header">
      <h1>🧪 实验室设备管理系统</h1>
      <p class="subtitle">Laboratory Equipment Management System</p>
      <div class="status-badges">
        <el-tag type="success" size="large">
          <el-icon><Check /></el-icon>
          系统运行正常
        </el-tag>
        <el-tag type="info" size="large">
          版本 v1.0.0
        </el-tag>
      </div>
    </div>

    <el-row :gutter="30" class="feature-cards">
      <el-col :span="8">
        <el-card class="feature-card" shadow="hover" @click="$router.push('/login')">
          <div class="feature-content">
            <div class="feature-icon login">
              <el-icon><User /></el-icon>
            </div>
            <h3>用户登录</h3>
            <p>登录系统开始使用设备管理功能</p>
            <el-button type="primary" size="large">立即登录</el-button>
          </div>
        </el-card>
      </el-col>

      <el-col :span="8">
        <el-card class="feature-card" shadow="hover" @click="$router.push('/test')">
          <div class="feature-content">
            <div class="feature-icon test">
              <el-icon><Monitor /></el-icon>
            </div>
            <h3>系统测试</h3>
            <p>检查前后端连接状态和系统功能</p>
            <el-button type="success" size="large">运行测试</el-button>
          </div>
        </el-card>
      </el-col>

      <el-col :span="8">
        <el-card class="feature-card" shadow="hover" @click="openAdmin">
          <div class="feature-content">
            <div class="feature-icon admin">
              <el-icon><Setting /></el-icon>
            </div>
            <h3>管理后台</h3>
            <p>访问Django管理界面进行系统配置</p>
            <el-button type="warning" size="large">打开后台</el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="info-section">
      <el-col :span="12">
        <el-card>
          <template #header>
            <h3>🚀 系统特性</h3>
          </template>
          <ul class="feature-list">
            <li><el-icon><Check /></el-icon> 设备预约管理</li>
            <li><el-icon><Check /></el-icon> 多级审批流程</li>
            <li><el-icon><Check /></el-icon> 设备维护记录</li>
            <li><el-icon><Check /></el-icon> 使用统计分析</li>
            <li><el-icon><Check /></el-icon> 权限角色管理</li>
            <li><el-icon><Check /></el-icon> 实时状态监控</li>
          </ul>
        </el-card>
      </el-col>

      <el-col :span="12">
        <el-card>
          <template #header>
            <h3>📋 快速开始</h3>
          </template>
          <el-steps direction="vertical" :active="0">
            <el-step title="登录系统" description="使用管理员账户 admin/admin123 登录" />
            <el-step title="查看设备" description="浏览可用的实验设备列表" />
            <el-step title="创建预约" description="选择设备并提交使用申请" />
            <el-step title="审批管理" description="处理预约申请和设备维护" />
          </el-steps>
        </el-card>
      </el-col>
    </el-row>

    <div class="system-info">
      <el-card>
        <template #header>
          <h3>🔧 系统信息</h3>
        </template>
        <el-descriptions :column="3" border>
          <el-descriptions-item label="前端服务">
            <el-tag type="success">Vue.js 3 + Element Plus</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="后端服务">
            <el-tag type="primary">Django + DRF</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="数据库">
            <el-tag type="info">SQLite</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="前端地址">
            <el-link :href="frontendUrl" target="_blank">{{ frontendUrl }}</el-link>
          </el-descriptions-item>
          <el-descriptions-item label="后端地址">
            <el-link :href="backendUrl" target="_blank">{{ backendUrl }}</el-link>
          </el-descriptions-item>
          <el-descriptions-item label="管理后台">
            <el-link :href="adminUrl" target="_blank">{{ adminUrl }}</el-link>
          </el-descriptions-item>
        </el-descriptions>
      </el-card>
    </div>
  </div>
</template>

<script>
export default {
  name: 'Welcome',
  data() {
    return {
      frontendUrl: window.location.origin,
      backendUrl: 'http://localhost:8000',
      adminUrl: 'http://localhost:8000/admin'
    }
  },
  methods: {
    openAdmin() {
      window.open(this.adminUrl, '_blank')
    }
  }
}
</script>

<style scoped>
.welcome {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 40px 20px;
}

.welcome-header {
  text-align: center;
  color: white;
  margin-bottom: 50px;
}

.welcome-header h1 {
  font-size: 3rem;
  margin: 0 0 10px 0;
  font-weight: 300;
}

.subtitle {
  font-size: 1.2rem;
  margin: 0 0 20px 0;
  opacity: 0.9;
}

.status-badges {
  display: flex;
  justify-content: center;
  gap: 15px;
}

.feature-cards {
  margin-bottom: 40px;
}

.feature-card {
  cursor: pointer;
  transition: transform 0.3s ease;
  height: 280px;
}

.feature-card:hover {
  transform: translateY(-5px);
}

.feature-content {
  text-align: center;
  padding: 20px;
  height: 100%;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.feature-icon {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 20px;
  font-size: 32px;
  color: white;
}

.feature-icon.login {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.feature-icon.test {
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
}

.feature-icon.admin {
  background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
}

.feature-content h3 {
  margin: 0 0 10px 0;
  color: #303133;
}

.feature-content p {
  color: #606266;
  margin: 0 0 20px 0;
  line-height: 1.5;
}

.info-section {
  margin-bottom: 40px;
}

.feature-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.feature-list li {
  display: flex;
  align-items: center;
  padding: 8px 0;
  color: #606266;
}

.feature-list li .el-icon {
  color: #67c23a;
  margin-right: 10px;
}

.system-info {
  max-width: 1200px;
  margin: 0 auto;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .welcome-header h1 {
    font-size: 2rem;
  }
  
  .feature-cards .el-col {
    margin-bottom: 20px;
  }
  
  .status-badges {
    flex-direction: column;
    align-items: center;
  }
}
</style>