# 实验室设备管理系统

## 项目简介
实验室设备管理系统是一个基于Django + Vue.js的全栈Web应用，用于管理实验室设备预约、维护和统计分析。

## 技术栈
- **后端**: Django 4.x + Django REST Framework
- **前端**: Vue 3 + Element Plus + ECharts
- **数据库**: SQLite (开发环境)
- **认证**: Django Session + CSRF保护

## 功能模块

### 1. 用户认证 (Authentication)
- 用户登录/登出
- 角色权限管理 (学生/教师/实验室管理员/系统管理员)
- 权限控制中间件

### 2. 设备管理 (Equipment)
- 设备信息管理
- 设备分类管理
- 实验室管理
- 设备状态监控

### 3. 预约管理 (Booking)
- 设备预约申请
- 预约审批流程
- 使用记录管理
- 自动审批规则

### 4. 审批管理 (Approval)
- 多级审批流程
- 审批记录追踪
- 审批状态管理

### 5. 维护管理 (Maintenance)
- 设备报修申请
- 维护记录管理
- 故障处理流程

### 6. 统计分析 (Statistics) ⭐ **最新更新**
- 仪表盘概览
- 设备利用率统计
- 预约趋势分析
- 用户活动报告
- 数据导出功能

## 最新更新 (2024-12-28)

### 🎨 Apple UI 风格改造 ⭐ **最新更新**

**改造内容**: 将整个前端界面改造为 macOS Big Sur/Monterey 风格，提升用户体验和视觉效果。

**设计特点**:
- **毛玻璃效果**: 使用 backdrop-filter 实现现代毛玻璃背景效果
- **圆润设计**: 统一的圆角设计语言 (8px-20px)
- **经典配色**: 黑白灰主色调 + Apple Blue (#007AFF) 强调色
- **精细阴影**: 多层次阴影系统营造深度感
- **现代排版**: 优化字体层次和间距
- **流畅动画**: 添加微交互和过渡效果

**改造范围**:
1. **全局样式系统** - 创建完整的 Apple 设计语言变量系统
2. **主应用布局** - 重新设计顶部导航栏和侧边栏
3. **登录页面** - 全新的 Apple 风格登录界面
4. **仪表盘页面** - 现代化的数据展示和交互设计
5. **Element Plus 组件** - 全面覆盖组件库样式

**技术实现**:
- CSS 变量系统管理设计令牌
- backdrop-filter 实现毛玻璃效果
- CSS Grid 和 Flexbox 布局
- 贝塞尔曲线过渡动画
- 响应式设计适配

**新增文件**:
- `frontend/src/styles/apple-theme.css` - Apple 主题样式系统
- `frontend/src/styles/element-plus-override.css` - Element Plus 组件样式覆盖

**修改文件**:
- `frontend/src/App.vue` - 主应用布局改造
- `frontend/src/views/Login.vue` - 登录页面重新设计
- `frontend/src/views/Dashboard.vue` - 仪表盘页面现代化改造
- `frontend/src/main.js` - 引入新的样式文件

**视觉效果**:
- ✨ 现代化的 macOS 风格界面
- 🔄 流畅的交互动画
- 📱 优秀的响应式设计
- 🎯 专业的企业级外观
- 🌟 高级感的毛玻璃效果

## 历史更新 (2024-11-01)

### 🔧 预约可见性问题修复 ⭐ **最新更新**

**问题描述**: 学生端发出的实验室预约，老师端和实验室管理员看不到学生的预约申请

**根本原因**: 
- 学生创建预约时只填写了 `supervisor_name` 文本字段
- 没有设置 `supervisor` 外键关联
- 老师端API使用 `supervisor=user` 过滤，导致无法找到预约记录

**修复方案**:
1. **后端API修复** - 修改老师端预约列表过滤逻辑，同时支持外键关联和姓名匹配
2. **权限系统修复** - 更新所有相关权限检查，支持姓名匹配
3. **预约创建优化** - 自动根据教师姓名设置外键关联
4. **数据修复脚本** - 为现有预约记录补充外键关联

**修复文件**:
- `apps/booking/views.py` - 预约列表API过滤逻辑
- `apps/approval/views.py` - 审批权限检查
- `apps/authentication/permissions.py` - 权限类更新
- `apps/booking/serializers.py` - 预约创建时自动设置外键
- `test_booking_visibility_fix.py` - 修复效果测试脚本
- `fix_existing_bookings.py` - 现有数据修复脚本

**使用方法**:
```bash
# 测试修复效果
python test_booking_visibility_fix.py

# 修复现有预约记录
python fix_existing_bookings.py
```

### 🔧 审批功能修复
- **修复审批API路径不匹配问题**: 统一前后端API路径，解决400/404错误
- **修复设备信息显示缺失**: 优化序列化器，支持设备和实验室预约信息正确显示
- **修复审批弹窗提交按钮禁用**: 修复权限检查API数据结构，确保审批按钮正常工作
- **修复审批视图500错误**: 解决模型字段不匹配问题，确保审批流程正常执行
- **优化审批权限检查**: 完善权限验证逻辑，提升系统安全性

### 🕒 预约时间限制优化
**更新内容**: 取消预约系统的时间限制，支持全天24小时即时预约。

**修改详情**:
1. **取消24小时提前预约限制**
   - 修改 `config.py` 中 `BOOKING_ADVANCE_HOURS` 从24改为0
   - 更新后端验证逻辑，支持即时预约（只要不早于当前时间）

2. **扩展预约时间范围**
   - 移除前端8点-22点的时间限制
   - 允许全天24小时任意时间预约

3. **精确时间选择**
   - 移除分钟选择限制（原来只能选择整点和半点）
   - 支持精确到分钟的时间选择（0-59分钟任意选择）

4. **修改文件**
   - `config.py` - 预约配置参数调整
   - `.env` - 环境变量配置更新
   - `apps/booking/serializers.py` - 后端验证逻辑优化
   - `frontend/src/views/BookingCreate.vue` - 前端时间选择器限制移除

5. **功能改进**
   - 用户可以选择全天任意时间进行预约
   - 支持即时预约，无需提前24小时
   - 支持精确到分钟的时间选择
   - 保持其他业务逻辑不变（如取消预约仍需提前2小时）

### 🔧 统计报表数据源修复
**问题**: 统计报表页面使用硬编码的模拟数据，无法反映真实业务数据。

**解决方案**: 
1. **替换模拟数据为真实API调用**
   - 移除所有硬编码的 `mockMetrics` 和 `mockEquipmentStats`
   - 集成真实的统计API接口调用

2. **新增API数据获取函数**
   - `fetchDashboardData()` - 获取仪表盘概览数据
   - `fetchEquipmentUtilization()` - 获取设备利用率数据
   - `fetchBookingTrends()` - 获取预约趋势数据
   - `fetchUserActivity()` - 获取用户活动数据

3. **图表数据动态更新**
   - 预约趋势图：显示真实的预约、批准、拒绝、待审批数据
   - 设备使用率饼图：基于真实设备利用率数据
   - 用户活跃度热力图：基于真实预约时间分布
   - 设备状态分布图：显示真实设备状态统计

4. **增强用户体验**
   - 添加数据加载状态指示器
   - 实现真实的数据导出功能 (JSON/CSV格式)
   - 支持时间筛选参数传递
   - 错误处理和重试机制

5. **数据来源映射**
   ```
   核心指标数据来源:
   - 总预约数: BookingRequest.bookings_this_month
   - 设备利用率: Equipment利用率统计平均值
   - 活跃用户: 有预约记录的用户数量
   - 平均使用时长: 设备使用时长平均值
   
   图表数据来源:
   - 趋势图: BookingRequest按日期分组统计
   - 饼图: Equipment利用率排名前10
   - 热力图: BookingRequest按小时分布统计
   - 状态图: Equipment按状态分组统计
   ```

### 📊 统计API接口
- `GET /api/statistics/dashboard/` - 仪表盘概览
- `GET /api/statistics/equipment-utilization/?days=30` - 设备利用率
- `GET /api/statistics/booking-trends/` - 预约趋势
- `GET /api/statistics/user-activity/` - 用户活动
- `GET /api/statistics/export-usage/` - 导出使用记录

### 🎯 修改文件
- `frontend/src/views/Statistics.vue` - 统计报表页面主要修改

## 安装和运行

### 后端启动
```bash
cd e:\AAAAAAA\programm\Control_System
python manage.py runserver 0.0.0.0:8000
```

### 前端启动
```bash
cd frontend
npm install
npm run serve
```

## 项目结构
```
Control_System/
├── apps/                    # Django应用模块
│   ├── authentication/     # 用户认证
│   ├── equipment/          # 设备管理
│   ├── booking/            # 预约管理
│   ├── approval/           # 审批管理
│   ├── maintenance/        # 维护管理
│   ├── statistics/         # 统计分析 ⭐
│   └── system_admin/       # 系统管理
├── frontend/               # Vue.js前端
│   ├── src/
│   │   ├── views/
│   │   │   └── Statistics.vue  # 统计报表页面 ⭐
│   │   ├── utils/
│   │   │   └── api.js      # API请求工具
│   │   └── ...
│   └── ...
├── lab_system/             # Django项目配置
├── static/                 # 静态文件
└── manage.py              # Django管理脚本
```

## 开发说明
- 所有API接口支持CORS跨域访问
- 前端使用动态API地址配置，支持本地和服务器环境
- 统计数据实时从数据库获取，确保数据准确性
- 支持数据导出为JSON和CSV格式

## 注意事项
- 确保Django服务运行在 `0.0.0.0:8000` 以支持网络访问
- 统计功能需要管理员权限才能访问
- 数据导出功能会根据选择的时间范围筛选数据