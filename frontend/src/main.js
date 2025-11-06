// 主应用入口
import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import store from './store'

// Element Plus（保持兼容，可逐步迁移到 Naive UI）
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'

// Naive UI（Vue 3 现代 UI 库）
import { create, NButton, NCard, NForm, NFormItem, NInput, NSelect, NIcon, NDivider, NAlert, NModal, NMessageProvider } from 'naive-ui'

// 引入样式文件
import api from './utils/api'
import { initErrorHandler } from './utils/errorHandler'
// 引入 Apple 主题样式
import './styles/apple-theme.css'
import './styles/element-plus-override.css'

// 初始化错误处理器（开发环境）
initErrorHandler()

const app = createApp(App)

// 创建 Naive UI 实例
const naive = create({
  components: [
    NButton, NCard, NForm, NFormItem, NInput, NSelect,
    NIcon, NDivider, NAlert, NModal, NMessageProvider
  ]
})

// Vue应用级错误处理器
app.config.errorHandler = (err, instance, info) => {
  // 处理 parentNode 相关错误
  if (err.message && err.message.includes('Cannot read properties of null (reading \'parentNode\')')) {
    console.warn('🔧 Vue component parentNode error handled safely:', info)
    return // 阻止错误传播
  }

  // 处理其他Vue运行时错误
  if (err.message && (
    err.message.includes('Cannot read properties of null') ||
    err.message.includes('Cannot read properties of undefined')
  )) {
    console.warn('🔧 Vue runtime DOM error handled safely:', err.message, info)
    return
  }

  // 其他错误正常处理
  console.error('Vue application error:', err, info)
}

// 注册所有图标
for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
  app.component(key, component)
}

// 全局API实例
app.config.globalProperties.$http = api

app.use(store)
app.use(router)
app.use(ElementPlus)
app.use(naive)
app.mount('#app')