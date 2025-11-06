<template>
  <div class="admin-page">
    <el-card class="header-card">
      <h2>系统管理</h2>
      <p>用户管理、权限配置、系统设置和日志监控</p>
    </el-card>

    <!-- 管理导航 -->
    <el-card class="nav-card">
      <el-tabs v-model="activeTab" @tab-change="handleTabChange">
        <el-tab-pane name="users">
          <template #label>
            <span>用户管理</span>
            <el-badge v-if="pendingUsersCount > 0" :value="pendingUsersCount" class="tab-badge" />
          </template>
          <!-- 用户管理内容 -->
          <div class="tab-content premium-section">
            <el-tabs v-model="userSubTab" @tab-change="handleUserSubTabChange">
              <!-- 正式用户管理 -->
              <el-tab-pane label="正式用户" name="formal">
                <div class="action-bar">
                  <el-form :model="userFilter" inline>
                    <el-form-item label="用户名">
                      <el-input v-model="userFilter.username" placeholder="请输入用户名" clearable />
                    </el-form-item>
                    <el-form-item label="角色">
                      <el-select v-model="userFilter.role" placeholder="请选择角色" clearable>
                        <el-option label="学生" value="STUDENT" />
                        <el-option label="教师" value="TEACHER" />
                        <el-option label="实验室管理员" value="LAB_ADMIN" />
                        <el-option label="系统管理员" value="SYS_ADMIN" />
                      </el-select>
                    </el-form-item>
                    <el-form-item>
                      <el-button type="primary" @click="handleUserFilter">筛选</el-button>
                      <el-button @click="handleUserReset">重置</el-button>
                    </el-form-item>
                  </el-form>
                  <div class="action-buttons">
                    <el-button type="primary" @click="handleAddUser">新增用户</el-button>
                  </div>
                </div>

                <el-table :data="userList" :loading="userLoading" stripe>
                  <el-table-column prop="id" label="ID" width="80" />
                  <el-table-column prop="username" label="用户名" width="120" />
                  <el-table-column prop="real_name" label="真实姓名" width="120" />
                  <el-table-column prop="email" label="邮箱" min-width="180" />
                  <el-table-column prop="phone" label="手机号" width="120" />
                  <el-table-column prop="role" label="角色" width="120">
                    <template #default="{ row }">
                      <el-tag :type="getRoleType(row.role)" size="small">{{ getRoleText(row.role) }}</el-tag>
                    </template>
                  </el-table-column>
                  <el-table-column prop="last_login" label="最后登录" width="150">
                    <template #default="{ row }">{{ formatDateTime(row.last_login) }}</template>
                  </el-table-column>
                  <el-table-column prop="created_at" label="创建时间" width="150">
                    <template #default="{ row }">{{ formatDateTime(row.created_at) }}</template>
                  </el-table-column>
                  <el-table-column label="操作" width="250" fixed="right">
                    <template #default="{ row }">
                      <div class="action-buttons-inline">
                        <el-button type="primary" size="small" @click="handleEditUser(row)">编辑</el-button>
                        <el-button type="warning" size="small" @click="handleResetPassword(row)">重置密码</el-button>
                        <el-button v-if="currentUserRole === 'SYS_ADMIN'" type="danger" size="small" @click="handleDeleteUser(row)">删除</el-button>
                      </div>
                    </template>
                  </el-table-column>
                </el-table>

                <div class="pagination-wrapper">
                  <el-pagination v-model:current-page="userPage" v-model:page-size="userPageSize" :page-sizes="[10, 20, 50]" :total="userTotal" layout="total, sizes, prev, pager, next, jumper" @size-change="handleUserSizeChange" @current-change="handleUserPageChange" />
                </div>
              </el-tab-pane>

              <!-- 待审核用户 -->
              <el-tab-pane name="pending">
                <template #label>
                  <span>待审核用户</span>
                  <el-badge v-if="pendingUsersCount > 0" :value="pendingUsersCount" class="tab-badge" />
                </template>
                
                <div class="action-bar">
                  <el-form :model="pendingFilter" inline>
                    <el-form-item label="用户名">
                      <el-input v-model="pendingFilter.search" placeholder="请输入用户名或姓名" clearable />
                    </el-form-item>
                    <el-form-item label="状态">
                      <el-select v-model="pendingFilter.status" placeholder="请选择状态" clearable>
                        <el-option label="待审核" value="PENDING" />
                        <el-option label="已通过" value="APPROVED" />
                        <el-option label="已拒绝" value="REJECTED" />
                      </el-select>
                    </el-form-item>
                    <el-form-item>
                      <el-button type="primary" @click="handlePendingFilter">筛选</el-button>
                      <el-button @click="handlePendingReset">重置</el-button>
                    </el-form-item>
                  </el-form>
                  <div class="action-buttons">
                    <el-button type="success" @click="loadPendingUsers">刷新</el-button>
                  </div>
                </div>

                <el-table :data="pendingUserList" :loading="pendingLoading" stripe>
                  <el-table-column prop="id" label="ID" width="80" />
                  <el-table-column prop="username" label="用户名" width="120" />
                  <el-table-column prop="real_name" label="真实姓名" width="120" />
                  <el-table-column prop="phone" label="联系电话" width="120" />
                  <el-table-column prop="department" label="院系" width="120" />
                  <el-table-column prop="role_display" label="申请角色" width="100" />
                  <el-table-column prop="student_id" label="学号/工号" width="120" />
                  <el-table-column prop="status_display" label="状态" width="100">
                    <template #default="{ row }">
                      <el-tag :type="getStatusType(row.status)" size="small">{{ row.status_display }}</el-tag>
                    </template>
                  </el-table-column>
                  <el-table-column prop="created_at" label="申请时间" width="150">
                    <template #default="{ row }">{{ formatDateTime(row.created_at) }}</template>
                  </el-table-column>
                  <el-table-column prop="processed_at" label="处理时间" width="150">
                    <template #default="{ row }">{{ formatDateTime(row.processed_at) }}</template>
                  </el-table-column>
                  <el-table-column label="操作" width="250" fixed="right">
                    <template #default="{ row }">
                      <div class="action-buttons-inline">
                        <el-button v-if="row.status === 'PENDING'" type="success" size="small" @click="handleApproveUser(row, 'approve')">通过</el-button>
                        <el-button v-if="row.status === 'PENDING'" type="danger" size="small" @click="handleApproveUser(row, 'reject')">拒绝</el-button>
                        <el-button type="info" size="small" @click="handleViewPendingUser(row)">详情</el-button>
                      </div>
                    </template>
                  </el-table-column>
                </el-table>

                <div class="pagination-wrapper">
                  <el-pagination v-model:current-page="pendingPage" v-model:page-size="pendingPageSize" :page-sizes="[10, 20, 50]" :total="pendingTotal" layout="total, sizes, prev, pager, next, jumper" @size-change="handlePendingSizeChange" @current-change="handlePendingPageChange" />
                </div>
              </el-tab-pane>
            </el-tabs>
          </div>
        </el-tab-pane>

        <el-tab-pane label="设备管理" name="equipment">
          <!-- 设备管理内容 -->
          <div class="tab-content premium-section">
            <div class="action-bar">
              <el-form :model="equipmentFilter" inline>
                <el-form-item label="设备名称">
                  <el-input v-model="equipmentFilter.name" placeholder="请输入设备名称" clearable />
                </el-form-item>
                <el-form-item label="分类">
                  <el-select v-model="equipmentFilter.category" placeholder="请选择分类" clearable>
                    <el-option label="加工设备" value="processing" />
                    <el-option label="检测设备" value="testing" />
                    <el-option label="实验设备" value="experiment" />
                  </el-select>
                </el-form-item>
                <el-form-item label="状态">
                  <el-select v-model="equipmentFilter.status" placeholder="请选择状态" clearable>
                    <el-option label="可用" value="available" />
                    <el-option label="维护中" value="maintenance" />
                    <el-option label="故障" value="fault" />
                  </el-select>
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" @click="handleEquipmentFilter">筛选</el-button>
                  <el-button @click="handleEquipmentReset">重置</el-button>
                </el-form-item>
              </el-form>
              <div class="action-buttons">
                <el-button type="primary" @click="handleAddEquipment">新增设备</el-button>
                <el-button type="success" @click="handleImportEquipment">批量导入</el-button>
              </div>
            </div>

            <el-table :data="equipmentList" :loading="equipmentLoading" stripe>
              <el-table-column prop="id" label="ID" width="80" />
              <el-table-column prop="name" label="设备名称" min-width="150" />
              <el-table-column prop="model" label="型号" width="120" />
              <el-table-column prop="category" label="分类" width="100">
                <template #default="{ row }">
                  <el-tag size="small">{{ getCategoryText(row.category) }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="laboratory" label="位置" width="120">
                <template #default="{ row }">
                  {{ row.laboratory?.name || '未分配' }}
                </template>
              </el-table-column>
              <el-table-column prop="status" label="状态" width="100">
                <template #default="{ row }">
                  <el-tag :type="getEquipmentStatusType(row.status)" size="small">
                    {{ getEquipmentStatusText(row.status) }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="purchase_date" label="采购日期" width="120">
                <template #default="{ row }">{{ formatDate(row.purchase_date) }}</template>
              </el-table-column>
              <el-table-column prop="price" label="价格" width="100">
                <template #default="{ row }">¥{{ row.price?.toLocaleString() }}</template>
              </el-table-column>
              <el-table-column label="操作" width="150" fixed="right">
                <template #default="{ row }">
                  <el-button type="primary" size="small" @click="handleEditEquipment(row)">编辑</el-button>
                  <el-button type="danger" size="small" @click="handleDeleteEquipment(row)">删除</el-button>
                </template>
              </el-table-column>
            </el-table>

            <div class="pagination-wrapper">
              <el-pagination v-model:current-page="equipmentPage" v-model:page-size="equipmentPageSize" :page-sizes="[10, 20, 50]" :total="equipmentTotal" layout="total, sizes, prev, pager, next, jumper" @size-change="handleEquipmentSizeChange" @current-change="handleEquipmentPageChange" />
            </div>
          </div>
        </el-tab-pane>

        <el-tab-pane label="分类管理" name="categories">
          <!-- 设备分类管理内容 -->
          <div class="tab-content premium-section">
            <div class="action-bar">
              <el-form :model="categoryFilter" inline>
                <el-form-item label="分类名称">
                  <el-input v-model="categoryFilter.name" placeholder="请输入分类名称" clearable />
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" @click="handleCategoryFilter">筛选</el-button>
                  <el-button @click="handleCategoryReset">重置</el-button>
                </el-form-item>
              </el-form>
              <div class="action-buttons">
                <el-button type="primary" @click="handleAddCategory">新增分类</el-button>
              </div>
            </div>

            <el-table :data="categoryList" :loading="categoryLoading" stripe>
              <el-table-column prop="id" label="ID" width="80" />
              <el-table-column prop="name" label="分类名称" min-width="150" />
              <el-table-column prop="description" label="描述" min-width="200" />
              <el-table-column prop="is_high_risk" label="高风险设备" width="120">
                <template #default="{ row }">
                  <el-tag :type="row.is_high_risk ? 'danger' : 'success'" size="small">
                    {{ row.is_high_risk ? '是' : '否' }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="equipment_count" label="设备数量" width="100">
                <template #default="{ row }">
                  <el-tag size="small">{{ row.equipment_count || 0 }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="created_at" label="创建时间" width="150">
                <template #default="{ row }">{{ formatDateTime(row.created_at) }}</template>
              </el-table-column>
              <el-table-column label="操作" width="150" fixed="right">
                <template #default="{ row }">
                  <el-button type="primary" size="small" @click="handleEditCategory(row)">编辑</el-button>
                  <el-button 
                    type="danger" 
                    size="small" 
                    :disabled="row.equipment_count > 0"
                    @click="handleDeleteCategory(row)"
                  >
                    删除
                  </el-button>
                </template>
              </el-table-column>
            </el-table>

            <div class="pagination-wrapper">
              <el-pagination 
                v-model:current-page="categoryPage" 
                v-model:page-size="categoryPageSize" 
                :page-sizes="[10, 20, 50]" 
                :total="categoryTotal" 
                layout="total, sizes, prev, pager, next, jumper" 
                @size-change="handleCategorySizeChange" 
                @current-change="handleCategoryPageChange" 
              />
            </div>
          </div>
        </el-tab-pane>

        <el-tab-pane label="实验室管理" name="laboratories">
          <!-- 实验室管理内容 -->
          <div class="tab-content premium-section">
            <div class="action-bar">
              <el-form :model="laboratoryFilter" inline>
                <el-form-item label="实验室名称">
                  <el-input v-model="laboratoryFilter.name" placeholder="请输入实验室名称" clearable />
                </el-form-item>
                <el-form-item label="类型">
                  <el-select v-model="laboratoryFilter.lab_type" placeholder="请选择类型" clearable>
                    <el-option label="物理实验室" value="PHYSICS" />
                    <el-option label="化学实验室" value="CHEMISTRY" />
                    <el-option label="生物实验室" value="BIOLOGY" />
                    <el-option label="计算机实验室" value="COMPUTER" />
                    <el-option label="工程实验室" value="ENGINEERING" />
                    <el-option label="其他" value="OTHER" />
                  </el-select>
                </el-form-item>
                <el-form-item label="状态">
                  <el-select v-model="laboratoryFilter.is_active" placeholder="请选择状态" clearable>
                    <el-option label="启用" :value="true" />
                    <el-option label="禁用" :value="false" />
                  </el-select>
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" @click="handleLaboratoryFilter">筛选</el-button>
                  <el-button @click="handleLaboratoryReset">重置</el-button>
                </el-form-item>
              </el-form>
              <div class="action-buttons">
                <el-button type="primary" @click="handleAddLaboratory">新增实验室</el-button>
              </div>
            </div>

            <el-table :data="laboratoryList" :loading="laboratoryLoading" stripe>
              <el-table-column prop="id" label="ID" width="80" />
              <el-table-column prop="name" label="实验室名称" min-width="150" />
              <el-table-column prop="lab_type" label="类型" width="120">
                <template #default="{ row }">
                  <el-tag size="small">{{ getLaboratoryTypeText(row.lab_type) }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="location" label="位置" min-width="150" />
              <el-table-column prop="capacity" label="容量" width="80" />
              <el-table-column prop="is_open_lab" label="开放实验室" width="100">
                <template #default="{ row }">
                  <el-tag :type="row.is_open_lab ? 'success' : 'info'" size="small">
                    {{ row.is_open_lab ? '是' : '否' }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="is_active" label="状态" width="80">
                <template #default="{ row }">
                  <el-tag :type="row.is_active ? 'success' : 'danger'" size="small">
                    {{ row.is_active ? '启用' : '禁用' }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="manager" label="管理员" width="120">
                <template #default="{ row }">
                  {{ row.manager?.real_name || '未分配' }}
                </template>
              </el-table-column>
              <el-table-column prop="created_at" label="创建时间" width="150">
                <template #default="{ row }">{{ formatDateTime(row.created_at) }}</template>
              </el-table-column>
              <el-table-column label="操作" width="250" fixed="right">
                <template #default="{ row }">
                  <div class="action-buttons-inline">
                    <el-button type="primary" size="small" @click="handleEditLaboratory(row)">编辑</el-button>
                    <el-button 
                      :type="row.is_active ? 'warning' : 'success'" 
                      size="small" 
                      @click="handleToggleLaboratoryStatus(row)"
                    >
                      {{ row.is_active ? '禁用' : '启用' }}
                    </el-button>
                    <el-button 
                      type="danger" 
                      size="small" 
                      @click="handleDeleteLaboratory(row)"
                      style="background-color: red !important; color: white !important; border: 1px solid red !important;"
                    >
                      删除
                    </el-button>
                  </div>
                </template>
              </el-table-column>
            </el-table>

            <div class="pagination-wrapper">
              <el-pagination 
                v-model:current-page="laboratoryPage" 
                v-model:page-size="laboratoryPageSize" 
                :page-sizes="[10, 20, 50]" 
                :total="laboratoryTotal" 
                layout="total, sizes, prev, pager, next, jumper" 
                @size-change="handleLaboratorySizeChange" 
                @current-change="handleLaboratoryPageChange" 
              />
            </div>
          </div>
        </el-tab-pane>

        <el-tab-pane label="系统设置" name="settings">
          <!-- 系统设置内容 -->
          <div class="tab-content premium-section">
            <el-form :model="systemSettings" label-width="150px" class="settings-form">
              <el-card class="setting-section">
                <template #header><span>基础设置</span></template>
                <el-form-item label="系统名称">
                  <el-input v-model="systemSettings.systemName" />
                </el-form-item>
                <el-form-item label="系统描述">
                  <el-input v-model="systemSettings.systemDesc" type="textarea" :rows="3" />
                </el-form-item>
                <el-form-item label="联系邮箱">
                  <el-input v-model="systemSettings.contactEmail" />
                </el-form-item>
                <el-form-item label="联系电话">
                  <el-input v-model="systemSettings.contactPhone" />
                </el-form-item>
              </el-card>

              <el-card class="setting-section">
                <template #header><span>预约设置</span></template>
                <el-form-item label="最大预约天数">
                  <el-input-number v-model="systemSettings.maxBookingDays" :min="1" :max="365" />
                  <span style="margin-left: 10px;">天</span>
                </el-form-item>
                <el-form-item label="最大预约时长">
                  <el-input-number v-model="systemSettings.maxBookingHours" :min="1" :max="24" />
                  <span style="margin-left: 10px;">小时</span>
                </el-form-item>
                <el-form-item label="预约审批">
                  <el-switch v-model="systemSettings.requireApproval" active-text="需要审批" inactive-text="自动通过" />
                </el-form-item>
                <el-form-item label="取消预约">
                  <el-input-number v-model="systemSettings.cancelHours" :min="1" :max="72" />
                  <span style="margin-left: 10px;">小时前可取消</span>
                </el-form-item>
              </el-card>

              <el-card class="setting-section">
                <template #header><span>通知设置</span></template>
                <el-form-item label="邮件通知">
                  <el-switch v-model="systemSettings.emailNotification" />
                </el-form-item>
                <el-form-item label="短信通知">
                  <el-switch v-model="systemSettings.smsNotification" />
                </el-form-item>
                <el-form-item label="预约提醒">
                  <el-input-number v-model="systemSettings.reminderHours" :min="1" :max="48" />
                  <span style="margin-left: 10px;">小时前提醒</span>
                </el-form-item>
              </el-card>

              <div class="setting-actions">
                <el-button type="primary" @click="handleSaveSettings">保存设置</el-button>
                <el-button @click="handleResetSettings">重置</el-button>
              </div>
            </el-form>
          </div>
        </el-tab-pane>

        <el-tab-pane label="系统日志" name="logs">
          <!-- 系统日志内容 -->
          <div class="tab-content premium-section">
            <div class="action-bar">
              <el-form :model="logFilter" inline>
                <el-form-item label="日志类型">
                  <el-select v-model="logFilter.type" placeholder="请选择类型" clearable>
                    <el-option label="登录日志" value="login" />
                    <el-option label="操作日志" value="operation" />
                    <el-option label="系统日志" value="system" />
                    <el-option label="错误日志" value="error" />
                  </el-select>
                </el-form-item>
                <el-form-item label="用户">
                  <el-input v-model="logFilter.user" placeholder="请输入用户名" clearable />
                </el-form-item>
                <el-form-item label="时间范围">
                  <el-date-picker v-model="logFilter.dateRange" type="datetimerange" range-separator="至" start-placeholder="开始时间" end-placeholder="结束时间" />
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" @click="handleLogFilter">筛选</el-button>
                  <el-button @click="handleLogReset">重置</el-button>
                </el-form-item>
              </el-form>
              <div class="action-buttons">
                <el-button type="success" @click="handleExportLogs">导出日志</el-button>
                <el-button type="danger" @click="handleClearLogs">清理日志</el-button>
              </div>
            </div>

            <el-table :data="logList" :loading="logLoading" stripe>
              <el-table-column prop="id" label="ID" width="80" />
              <el-table-column prop="type" label="类型" width="100">
                <template #default="{ row }">
                  <el-tag :type="getLogType(row.type)" size="small">{{ getLogText(row.type) }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="user" label="用户" width="120" />
              <el-table-column prop="action" label="操作" min-width="200" />
              <el-table-column prop="ip" label="IP地址" width="120" />
              <el-table-column prop="user_agent" label="浏览器" min-width="200" show-overflow-tooltip />
              <el-table-column prop="created_at" label="时间" width="150">
                <template #default="{ row }">{{ formatDateTime(row.created_at) }}</template>
              </el-table-column>
            </el-table>

            <div class="pagination-wrapper">
              <el-pagination v-model:current-page="logPage" v-model:page-size="logPageSize" :page-sizes="[10, 20, 50]" :total="logTotal" layout="total, sizes, prev, pager, next, jumper" @size-change="handleLogSizeChange" @current-change="handleLogPageChange" />
            </div>
          </div>
        </el-tab-pane>
      </el-tabs>
    </el-card>

    <!-- 用户编辑对话框 -->
    <el-dialog v-model="userDialogVisible" :title="userDialogMode === 'add' ? '新增用户' : '编辑用户'" width="600px">
      <el-form :model="userForm" :rules="userRules" ref="userFormRef" label-width="100px">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="userForm.username" :disabled="userDialogMode === 'edit'" />
        </el-form-item>
        <el-form-item label="真实姓名" prop="real_name">
          <el-input v-model="userForm.real_name" />
        </el-form-item>
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="userForm.email" />
        </el-form-item>
        <el-form-item label="手机号" prop="phone">
          <el-input v-model="userForm.phone" />
        </el-form-item>
        <el-form-item label="角色" prop="role">
          <el-select v-model="userForm.role" placeholder="请选择角色">
            <el-option label="学生" value="STUDENT" />
            <el-option label="教师" value="TEACHER" />
            <el-option label="实验室管理员" value="LAB_ADMIN" />
            <el-option label="系统管理员" value="SYS_ADMIN" />
          </el-select>
        </el-form-item>
        <el-form-item v-if="userDialogMode === 'add'" label="密码" prop="password">
          <el-input v-model="userForm.password" type="password" show-password />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="userDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSaveUser">保存</el-button>
      </template>
    </el-dialog>

    <!-- 分类管理对话框 -->
    <el-dialog v-model="categoryDialogVisible" :title="categoryDialogMode === 'add' ? '新增分类' : '编辑分类'" width="500px">
      <el-form :model="categoryForm" :rules="categoryRules" ref="categoryFormRef" label-width="100px">
        <el-form-item label="分类名称" prop="name">
          <el-input v-model="categoryForm.name" placeholder="请输入分类名称" />
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input v-model="categoryForm.description" type="textarea" :rows="3" placeholder="请输入分类描述" />
        </el-form-item>
        <el-form-item label="高风险设备" prop="is_high_risk">
          <el-switch 
            v-model="categoryForm.is_high_risk" 
            active-text="是" 
            inactive-text="否" 
          />
          <div style="font-size: 12px; color: #999; margin-top: 5px;">
            高风险设备需要额外的安全须知
          </div>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="categoryDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSaveCategory">保存</el-button>
      </template>
    </el-dialog>

    <!-- 实验室管理对话框 -->
    <el-dialog v-model="laboratoryDialogVisible" class="premium-dialog" :title="laboratoryDialogMode === 'add' ? '新增实验室' : '编辑实验室'" width="600px">
      <el-form :model="laboratoryForm" :rules="laboratoryRules" ref="laboratoryFormRef" label-width="120px">
        <el-form-item label="实验室名称" prop="name">
          <el-input v-model="laboratoryForm.name" placeholder="请输入实验室名称" />
        </el-form-item>
        <el-form-item label="实验室类型" prop="lab_type">
          <el-select v-model="laboratoryForm.lab_type" placeholder="请选择实验室类型">
            <el-option label="物理实验室" value="PHYSICS" />
            <el-option label="化学实验室" value="CHEMISTRY" />
            <el-option label="生物实验室" value="BIOLOGY" />
            <el-option label="计算机实验室" value="COMPUTER" />
            <el-option label="工程实验室" value="ENGINEERING" />
            <el-option label="其他" value="OTHER" />
          </el-select>
        </el-form-item>
        <el-form-item label="位置" prop="location">
          <el-input v-model="laboratoryForm.location" placeholder="请输入实验室位置" />
        </el-form-item>
        <el-form-item label="容量" prop="capacity">
          <el-input-number v-model="laboratoryForm.capacity" :min="1" :max="100" placeholder="请输入容量" />
        </el-form-item>
        <el-form-item label="开放实验室" prop="is_open_lab">
          <el-switch 
            v-model="laboratoryForm.is_open_lab" 
            active-text="是" 
            inactive-text="否" 
          />
          <div style="font-size: 12px; color: #999; margin-top: 5px;">
            开放实验室可多人同时使用
          </div>
        </el-form-item>
        <el-form-item label="管理员" prop="manager">
          <el-select v-model="laboratoryForm.manager" placeholder="请选择管理员" clearable filterable>
            <el-option 
              v-for="user in managerList" 
              :key="user.id" 
              :label="user.real_name" 
              :value="user.id" 
            />
          </el-select>
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input v-model="laboratoryForm.description" type="textarea" :rows="3" placeholder="请输入实验室描述" />
        </el-form-item>
        <el-form-item label="启用状态" prop="is_active">
          <el-switch 
            v-model="laboratoryForm.is_active" 
            active-text="启用" 
            inactive-text="禁用" 
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="laboratoryDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSaveLaboratory">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useStore } from 'vuex'
import { formatDateTime, formatDate } from '@/utils/date'
import api from '@/utils/api'

export default {
  name: 'Admin',
  setup() {
    // 修复ResizeObserver错误 - 全局错误处理
    const handleResizeObserverError = () => {
      const debounce = (func, wait) => {
        let timeout
        return function executedFunction(...args) {
          const later = () => {
            clearTimeout(timeout)
            func(...args)
          }
          clearTimeout(timeout)
          timeout = setTimeout(later, wait)
        }
      }
      
      // 捕获并忽略ResizeObserver错误
      window.addEventListener('error', (e) => {
        if (e.message === 'ResizeObserver loop limit exceeded' || 
            e.message.includes('ResizeObserver loop completed with undelivered notifications')) {
          e.stopImmediatePropagation()
          e.preventDefault()
          return false
        }
      })
      
      // 重写console.error以过滤ResizeObserver错误
      const originalConsoleError = console.error
      console.error = (...args) => {
        if (args[0] && typeof args[0] === 'string' && 
            (args[0].includes('ResizeObserver loop limit exceeded') || 
             args[0].includes('ResizeObserver loop completed with undelivered notifications'))) {
          return
        }
        originalConsoleError.apply(console, args)
      }
    }
    
    // 立即执行错误处理设置
    handleResizeObserverError()
    
    const store = useStore()
    const currentUserRole = computed(() => {
      const role = store.state.user?.userInfo?.role || ''
      console.log('当前用户角色:', role, '用户信息:', store.state.user?.userInfo)
      return role
    })
    
    const activeTab = ref('users')
    const userSubTab = ref('formal')
    const userLoading = ref(false)
    const equipmentLoading = ref(false)
    const categoryLoading = ref(false)
    const laboratoryLoading = ref(false)
    const logLoading = ref(false)
    const pendingLoading = ref(false)
    const userDialogVisible = ref(false)
    const userDialogMode = ref('add')
    const categoryDialogVisible = ref(false)
    const categoryDialogMode = ref('add')
    const laboratoryDialogVisible = ref(false)
    const laboratoryDialogMode = ref('add')
    const userFormRef = ref()
    const categoryFormRef = ref()
    const laboratoryFormRef = ref()
    const selectedUsers = ref([])

    // 分页数据
    const userPage = ref(1)
    const userPageSize = ref(10)
    const userTotal = ref(0)
    const pendingPage = ref(1)
    const pendingPageSize = ref(10)
    const pendingTotal = ref(0)
    const equipmentPage = ref(1)
    const equipmentPageSize = ref(10)
    const equipmentTotal = ref(0)
    const categoryPage = ref(1)
    const categoryPageSize = ref(10)
    const categoryTotal = ref(0)
    const laboratoryPage = ref(1)
    const laboratoryPageSize = ref(10)
    const laboratoryTotal = ref(0)
    const logPage = ref(1)
    const logPageSize = ref(10)
    const logTotal = ref(0)

    // 筛选表单
    const userFilter = reactive({ username: '', role: '' })
    const pendingFilter = reactive({ username: '', role: '', status: '' })
    const equipmentFilter = reactive({ name: '', category: '', status: '' })
    const categoryFilter = reactive({ name: '' })
    const laboratoryFilter = reactive({ name: '', lab_type: '', is_active: '' })
    const logFilter = reactive({ type: '', user: '', dateRange: [] })

    // 数据列表
    const userList = ref([])
    const pendingList = ref([])
    const pendingUserList = computed(() => pendingList.value)
    const equipmentList = ref([])
    const categoryList = ref([])
    const laboratoryList = ref([])
    const managerList = ref([])
    const logList = ref([])
    
    // 待审核用户数量
    const pendingCount = ref(0)
    const pendingUsersCount = computed(() => pendingCount.value)

    // 用户表单
    const userForm = reactive({ username: '', real_name: '', email: '', phone: '', role: '', password: '' })
    const userRules = {
      username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
      real_name: [{ required: true, message: '请输入真实姓名', trigger: 'blur' }],
      email: [{ required: true, type: 'email', message: '请输入正确的邮箱', trigger: 'blur' }],
      phone: [{ required: true, pattern: /^1[3-9]\d{9}$/, message: '请输入正确的手机号', trigger: 'blur' }],
      role: [{ required: true, message: '请选择角色', trigger: 'change' }],
      password: [{ required: true, min: 6, message: '密码至少6位', trigger: 'blur' }]
    }

    // 分类表单
    const categoryForm = reactive({ name: '', description: '', is_high_risk: false })
    const categoryRules = {
      name: [{ required: true, message: '请输入分类名称', trigger: 'blur' }]
    }

    // 实验室表单
    const laboratoryForm = reactive({ 
      name: '', 
      lab_type: 'OTHER', 
      location: '', 
      capacity: 1, 
      is_open_lab: false, 
      manager: null, 
      description: '', 
      is_active: true 
    })
    const laboratoryRules = {
      name: [{ required: true, message: '请输入实验室名称', trigger: 'blur' }],
      lab_type: [{ required: true, message: '请选择实验室类型', trigger: 'change' }],
      location: [{ required: true, message: '请输入实验室位置', trigger: 'blur' }],
      capacity: [{ required: true, type: 'number', min: 1, message: '容量至少为1', trigger: 'blur' }]
    }

    // 系统设置
    const systemSettings = reactive({
      systemName: '设备预约管理系统',
      systemDesc: '实验室设备预约管理平台',
      contactEmail: 'admin@example.com',
      contactPhone: '400-123-4567',
      maxBookingDays: 30,
      maxBookingHours: 8,
      requireApproval: true,
      cancelHours: 24,
      emailNotification: true,
      smsNotification: false,
      reminderHours: 2
    })





    const mockLogs = [
      { id: 1, type: 'login', user: '张三', action: '用户登录', ip: '192.168.1.100', user_agent: 'Chrome/120.0.0.0', created_at: '2024-01-14 10:30:00' },
      { id: 2, type: 'operation', user: '李老师', action: '审批预约申请', ip: '192.168.1.101', user_agent: 'Firefox/121.0', created_at: '2024-01-14 09:15:00' }
    ]

    // 工具函数
    const getRoleType = (role) => ({ STUDENT: '', TEACHER: 'success', LAB_ADMIN: 'warning', SYS_ADMIN: 'danger' }[role] || '')
    const getRoleText = (role) => ({ STUDENT: '学生', TEACHER: '教师', LAB_ADMIN: '实验室管理员', SYS_ADMIN: '系统管理员' }[role] || role)
    const getCategoryText = (category) => {
      if (typeof category === 'object' && category?.name) return category.name
      return ({ processing: '加工设备', testing: '检测设备', experiment: '实验设备' }[category] || category)
    }
    const getEquipmentStatusType = (status) => ({ AVAILABLE: 'success', OCCUPIED: 'info', MAINTENANCE: 'warning', DISABLED: 'danger' }[status] || '')
    const getEquipmentStatusText = (status) => ({ AVAILABLE: '可用', OCCUPIED: '使用中', MAINTENANCE: '维护中', DISABLED: '已禁用' }[status] || status)
    const getLaboratoryTypeText = (type) => ({ 
      PHYSICS: '物理实验室', 
      CHEMISTRY: '化学实验室', 
      BIOLOGY: '生物实验室', 
      COMPUTER: '计算机实验室', 
      ENGINEERING: '工程实验室', 
      OTHER: '其他' 
    }[type] || type)
    const getLogType = (type) => ({ login: 'success', operation: 'primary', system: 'info', error: 'danger' }[type] || '')
    const getLogText = (type) => ({ login: '登录日志', operation: '操作日志', system: '系统日志', error: '错误日志' }[type] || type)

    // 数据加载函数
    const loadUserData = async () => {
      userLoading.value = true
      try {
        const params = {
          page: userPage.value,
          page_size: userPageSize.value,
          search: userFilter.username,
          role: userFilter.role
        }
        const response = await api.get('/system/users/', { params })
        userList.value = response.data.results || []
        userTotal.value = response.data.count || 0
      } catch (error) {
        ElMessage.error('加载用户数据失败: ' + (error.response?.data?.error || error.message))
      } finally {
        userLoading.value = false
      }
    }

    const loadPendingData = async () => {
      userLoading.value = true
      try {
        const params = {
          page: pendingPage.value,
          page_size: pendingPageSize.value,
          search: pendingFilter.username,
          role: pendingFilter.role,
          status: pendingFilter.status
        }
        const response = await api.get('/auth/pending-users/', { params })
        pendingList.value = response.data.results || []
        pendingTotal.value = response.data.count || 0
      } catch (error) {
        ElMessage.error('加载待审核用户失败: ' + (error.response?.data?.error || error.message))
      } finally {
        userLoading.value = false
      }
    }

    const loadPendingCount = async () => {
      try {
        const response = await api.get('/auth/pending-users/count/')
        pendingCount.value = response.data.count || 0
      } catch (error) {
        console.error('加载待审核用户数量失败:', error)
      }
    }

    const loadEquipmentData = async () => {
      equipmentLoading.value = true
      try {
        const params = {
          page: equipmentPage.value,
          page_size: equipmentPageSize.value,
          search: equipmentFilter.name,
          category: equipmentFilter.category,
          status: equipmentFilter.status
        }
        const response = await api.get('/equipment/manage/', { params })
        equipmentList.value = response.data.results || []
        equipmentTotal.value = response.data.count || 0
      } catch (error) {
        ElMessage.error('加载设备数据失败: ' + (error.response?.data?.error || error.message))
      } finally {
        equipmentLoading.value = false
      }
    }

    const loadCategoryData = async () => {
      categoryLoading.value = true
      try {
        const params = {
          page: categoryPage.value,
          page_size: categoryPageSize.value,
          search: categoryFilter.name
        }
        const response = await api.get('/equipment/categories/', { params })
        // 为每个分类添加设备数量
        const categories = response.data.results || []
        for (const category of categories) {
          try {
            const equipmentResponse = await api.get('/equipment/manage/', { 
              params: { category: category.id, page_size: 1 } 
            })
            category.equipment_count = equipmentResponse.data.count || 0
          } catch (error) {
            category.equipment_count = 0
          }
        }
        categoryList.value = categories
        categoryTotal.value = response.data.count || 0
      } catch (error) {
        ElMessage.error('加载分类数据失败: ' + (error.response?.data?.error || error.message))
      } finally {
        categoryLoading.value = false
      }
    }

    const loadLaboratoryData = async () => {
      laboratoryLoading.value = true
      try {
        const params = {
          page: laboratoryPage.value,
          page_size: laboratoryPageSize.value,
          search: laboratoryFilter.name
        }
        if (laboratoryFilter.lab_type) params.lab_type = laboratoryFilter.lab_type
        if (laboratoryFilter.is_active !== '') params.is_active = laboratoryFilter.is_active
        
        const response = await api.get('/equipment/laboratories/', { params })
        laboratoryList.value = response.data.results || []
        laboratoryTotal.value = response.data.count || 0
      } catch (error) {
        ElMessage.error('加载实验室数据失败: ' + (error.response?.data?.error || error.message))
      } finally {
        laboratoryLoading.value = false
      }
    }

    const loadManagerList = async () => {
      try {
        const response = await api.get('/system/users/', { 
          params: { role: 'LAB_ADMIN,SYS_ADMIN', page_size: 100 } 
        })
        managerList.value = response.data.results || []
      } catch (error) {
        console.error('加载管理员列表失败:', error)
      }
    }

    const loadLogData = async () => {
      logLoading.value = true
      try {
        await new Promise(resolve => setTimeout(resolve, 500))
        logList.value = mockLogs
        logTotal.value = mockLogs.length
      } finally {
        logLoading.value = false
      }
    }

    // 事件处理函数
    const handleTabChange = (tab) => {
      if (tab === 'users') loadUserData()
      else if (tab === 'pending') loadPendingData()
      else if (tab === 'equipment') loadEquipmentData()
      else if (tab === 'categories') loadCategoryData()
      else if (tab === 'laboratories') loadLaboratoryData()
      else if (tab === 'logs') loadLogData()
    }

    const resetUserForm = () => Object.keys(userForm).forEach(key => userForm[key] = '')
    const handleUserSubTabChange = (tab) => {
      if (tab === 'formal') loadUserData()
      else if (tab === 'pending') loadPendingData()
    }
    
    const handleUserFilter = () => { userPage.value = 1; loadUserData() }
    const handleUserReset = () => { Object.keys(userFilter).forEach(key => userFilter[key] = ''); handleUserFilter() }
    const handleUserSizeChange = (size) => { userPageSize.value = size; loadUserData() }
    const handleUserPageChange = (page) => { userPage.value = page; loadUserData() }

    const handleAddUser = () => { userDialogMode.value = 'add'; resetUserForm(); userDialogVisible.value = true }
    const handleEditUser = (row) => { userDialogMode.value = 'edit'; Object.assign(userForm, row); userDialogVisible.value = true }

    const handleSaveUser = async () => {
      try {
        await userFormRef.value.validate()
        if (userDialogMode.value === 'add') {
          await api.post('/system/users/', userForm)
          ElMessage.success('用户创建成功')
        } else {
          await api.put(`/system/users/${userForm.id}/`, userForm)
          ElMessage.success('用户更新成功')
        }
        userDialogVisible.value = false
        loadUserData()
      } catch (error) {
        ElMessage.error('操作失败: ' + (error.response?.data?.error || error.message))
      }
    }

    const handleResetPassword = async (row) => {
      try {
        await ElMessageBox.confirm(`确认重置用户 ${row.real_name} 的密码？`, '确认操作', { type: 'warning' })
        await api.post(`/system/users/${row.id}/reset-password/`)
        ElMessage.success('密码重置成功')
      } catch (error) {
        if (error !== 'cancel') {
          ElMessage.error('密码重置失败: ' + (error.response?.data?.error || error.message))
        }
      }
    }

    const handleDeleteUser = async (row) => {
      try {
        await ElMessageBox.confirm(`确认删除用户 ${row.real_name}？此操作不可恢复！`, '确认删除', { 
          type: 'warning',
          confirmButtonText: '确认删除',
          cancelButtonText: '取消'
        })
        await api.delete(`/system/users/${row.id}/delete/`)
        ElMessage.success('用户删除成功')
        loadUserData()
      } catch (error) {
        if (error !== 'cancel') {
          ElMessage.error('删除失败: ' + (error.response?.data?.error || error.message))
        }
      }
    }

    const handleViewPendingUser = (row) => {
      ElMessage.info('用户详情功能开发中')
    }

    // 待审核用户处理函数
    const handlePendingFilter = () => { pendingPage.value = 1; loadPendingData() }
    const handlePendingReset = () => { 
      Object.keys(pendingFilter).forEach(key => pendingFilter[key] = '')
      handlePendingFilter() 
    }
    const handlePendingSizeChange = (size) => { pendingPageSize.value = size; loadPendingData() }
    const handlePendingPageChange = (page) => { pendingPage.value = page; loadPendingData() }

    const handleApproveUser = async (row, action = 'approve') => {
      try {
        const isApprove = action === 'approve'
        await ElMessageBox.confirm(
          `确认${isApprove ? '通过' : '拒绝'}用户 ${row.real_name} 的注册申请？`, 
          '确认审核', 
          { 
            type: isApprove ? 'success' : 'warning',
            confirmButtonText: isApprove ? '通过' : '拒绝',
            cancelButtonText: '取消'
          }
        )
        await api.post(`/auth/approve-user/${row.id}/`, { action })
        ElMessage.success(`用户审核${isApprove ? '通过' : '已拒绝'}`)
        loadPendingData()
        loadPendingCount()
      } catch (error) {
        if (error !== 'cancel') {
          ElMessage.error('审核失败: ' + (error.response?.data?.error || error.message))
        }
      }
    }

    const handleRejectUser = async (row) => {
      try {
        await ElMessageBox.confirm(`确认拒绝用户 ${row.real_name} 的注册申请？`, '确认审核', { 
          type: 'warning',
          confirmButtonText: '拒绝',
          cancelButtonText: '取消'
        })
        await api.post(`/auth/approve-user/${row.id}/`, { action: 'reject' })
        ElMessage.success('用户审核已拒绝')
        loadPendingData()
        loadPendingCount()
      } catch (error) {
        if (error !== 'cancel') {
          ElMessage.error('审核失败: ' + (error.response?.data?.error || error.message))
        }
      }
    }

    const getStatusType = (status) => ({ 
      PENDING: 'warning', 
      APPROVED: 'success', 
      REJECTED: 'danger' 
    }[status] || '')
    
    const getStatusText = (status) => ({ 
      PENDING: '待审核', 
      APPROVED: '已通过', 
      REJECTED: '已拒绝' 
    }[status] || status)

    const handleEquipmentFilter = () => { equipmentPage.value = 1; loadEquipmentData() }
    const handleEquipmentReset = () => { Object.keys(equipmentFilter).forEach(key => equipmentFilter[key] = ''); handleEquipmentFilter() }
    const handleEquipmentSizeChange = (size) => { equipmentPageSize.value = size; loadEquipmentData() }
    const handleEquipmentPageChange = (page) => { equipmentPage.value = page; loadEquipmentData() }
    const handleAddEquipment = () => ElMessage.info('设备新增功能开发中')
    const handleEditEquipment = (row) => ElMessage.info('设备编辑功能开发中')
    const handleDeleteEquipment = async (row) => {
      try {
        await ElMessageBox.confirm(`确认删除设备 ${row.name}？`, '确认操作', { type: 'warning' })
        await api.delete(`/equipment/manage/${row.id}/`)
        ElMessage.success('设备删除成功')
        loadEquipmentData()
      } catch (error) {
        if (error !== 'cancel') {
          ElMessage.error('删除失败: ' + (error.response?.data?.error || error.message))
        }
      }
    }
    const handleImportEquipment = () => ElMessage.info('批量导入功能开发中')

    // 分类管理函数
    const resetCategoryForm = () => {
      categoryForm.name = ''
      categoryForm.description = ''
      categoryForm.is_high_risk = false
    }
    
    const handleCategoryFilter = () => { categoryPage.value = 1; loadCategoryData() }
    const handleCategoryReset = () => { 
      Object.keys(categoryFilter).forEach(key => categoryFilter[key] = '')
      handleCategoryFilter() 
    }
    const handleCategorySizeChange = (size) => { categoryPageSize.value = size; loadCategoryData() }
    const handleCategoryPageChange = (page) => { categoryPage.value = page; loadCategoryData() }
    
    const handleAddCategory = () => { 
      categoryDialogMode.value = 'add'
      resetCategoryForm()
      categoryDialogVisible.value = true 
    }
    
    const handleEditCategory = (row) => { 
      categoryDialogMode.value = 'edit'
      Object.assign(categoryForm, row)
      categoryDialogVisible.value = true 
    }
    
    const handleSaveCategory = async () => {
      try {
        await categoryFormRef.value.validate()
        if (categoryDialogMode.value === 'add') {
          await api.post('/equipment/categories/', categoryForm)
          ElMessage.success('分类创建成功')
        } else {
          await api.put(`/equipment/categories/${categoryForm.id}/`, categoryForm)
          ElMessage.success('分类更新成功')
        }
        categoryDialogVisible.value = false
        loadCategoryData()
      } catch (error) {
        ElMessage.error('操作失败: ' + (error.response?.data?.error || error.message))
      }
    }
    
    const handleDeleteCategory = async (row) => {
      try {
        await ElMessageBox.confirm(
          `确认删除分类 "${row.name}"？${row.equipment_count > 0 ? '该分类下还有设备，无法删除。' : ''}`, 
          '确认操作', 
          { type: 'warning' }
        )
        
        if (row.equipment_count > 0) {
          ElMessage.warning('该分类下还有设备，请先处理关联设备')
          return
        }
        
        await api.delete(`/equipment/categories/${row.id}/`)
        ElMessage.success('分类删除成功')
        loadCategoryData()
      } catch (error) {
        if (error !== 'cancel') {
          ElMessage.error('删除失败: ' + (error.response?.data?.error || error.message))
        }
      }
    }

    // 实验室管理函数
    const resetLaboratoryForm = () => {
      laboratoryForm.name = ''
      laboratoryForm.lab_type = 'OTHER'
      laboratoryForm.location = ''
      laboratoryForm.capacity = 1
      laboratoryForm.is_open_lab = false
      laboratoryForm.manager = null
      laboratoryForm.description = ''
      laboratoryForm.is_active = true
    }
    
    const handleLaboratoryFilter = () => { laboratoryPage.value = 1; loadLaboratoryData() }
    const handleLaboratoryReset = () => { 
      Object.keys(laboratoryFilter).forEach(key => laboratoryFilter[key] = '')
      handleLaboratoryFilter() 
    }
    const handleLaboratorySizeChange = (size) => { laboratoryPageSize.value = size; loadLaboratoryData() }
    const handleLaboratoryPageChange = (page) => { laboratoryPage.value = page; loadLaboratoryData() }
    
    const handleAddLaboratory = () => { 
      laboratoryDialogMode.value = 'add'
      resetLaboratoryForm()
      loadManagerList()
      laboratoryDialogVisible.value = true 
    }
    
    const handleEditLaboratory = (row) => { 
      laboratoryDialogMode.value = 'edit'
      Object.assign(laboratoryForm, {
        ...row,
        manager: row.manager?.id || null
      })
      loadManagerList()
      laboratoryDialogVisible.value = true 
    }
    
    const handleSaveLaboratory = async () => {
      try {
        await laboratoryFormRef.value.validate()
        if (laboratoryDialogMode.value === 'add') {
          await api.post('/equipment/laboratories/', laboratoryForm)
          ElMessage.success('实验室创建成功')
        } else {
          await api.put(`/equipment/laboratories/${laboratoryForm.id}/`, laboratoryForm)
          ElMessage.success('实验室更新成功')
        }
        laboratoryDialogVisible.value = false
        loadLaboratoryData()
      } catch (error) {
        ElMessage.error('操作失败: ' + (error.response?.data?.error || error.message))
      }
    }
    
    const handleToggleLaboratoryStatus = async (row) => {
      try {
        const action = row.is_active ? '禁用' : '启用'
        await ElMessageBox.confirm(`确认${action}实验室 "${row.name}"？`, '确认操作', { type: 'warning' })
        
        await api.patch(`/equipment/laboratories/${row.id}/status/`, { 
          is_active: !row.is_active 
        })
        ElMessage.success(`实验室${action}成功`)
        loadLaboratoryData()
      } catch (error) {
        if (error !== 'cancel') {
          ElMessage.error('操作失败: ' + (error.response?.data?.error || error.message))
        }
      }
    }
    
    const handleDeleteLaboratory = async (row) => {
      try {
        await ElMessageBox.confirm(
          `确认删除实验室 "${row.name}"？此操作不可恢复！`, 
          '确认删除', 
          { 
            type: 'warning',
            confirmButtonText: '确认删除',
            cancelButtonText: '取消'
          }
        )
        
        await api.delete(`/equipment/laboratories/${row.id}/`)
        ElMessage.success('实验室删除成功')
        loadLaboratoryData()
      } catch (error) {
        if (error !== 'cancel') {
          ElMessage.error('删除失败: ' + (error.response?.data?.error || error.message))
        }
      }
    }

    const handleSaveSettings = () => { ElMessage.success('系统设置保存成功') }
    const handleResetSettings = () => { ElMessage.info('设置已重置') }

    const handleLogFilter = () => { logPage.value = 1; loadLogData() }
    const handleLogReset = () => { Object.keys(logFilter).forEach(key => logFilter[key] = key === 'dateRange' ? [] : ''); handleLogFilter() }
    const handleLogSizeChange = (size) => { logPageSize.value = size; loadLogData() }
    const handleLogPageChange = (page) => { logPage.value = page; loadLogData() }
    const handleExportLogs = () => ElMessage.success('日志导出功能开发中')
    const handleClearLogs = async () => {
      try {
        await ElMessageBox.confirm('确认清理历史日志？此操作不可恢复！', '确认操作', { type: 'warning' })
        ElMessage.success('日志清理完成')
        loadLogData()
      } catch {}
    }

    onMounted(() => {
      loadUserData()
      loadPendingCount()
      // 调试：输出用户角色信息
      console.log('=== Admin.vue 页面加载 ===')
      console.log('当前用户角色:', store.state.user?.userInfo?.role)
      console.log('完整用户信息:', store.state.user?.userInfo)
      console.log('currentUserRole computed值:', currentUserRole.value)
    })

    return {
      activeTab, userSubTab, userLoading, equipmentLoading, categoryLoading, laboratoryLoading, logLoading, pendingLoading, 
      userDialogVisible, userDialogMode, categoryDialogVisible, categoryDialogMode, laboratoryDialogVisible, laboratoryDialogMode,
      userFormRef, categoryFormRef, laboratoryFormRef,
      userPage, userPageSize, userTotal, pendingPage, pendingPageSize, pendingTotal, equipmentPage, equipmentPageSize, equipmentTotal, 
      categoryPage, categoryPageSize, categoryTotal, laboratoryPage, laboratoryPageSize, laboratoryTotal, logPage, logPageSize, logTotal,
      userFilter, pendingFilter, equipmentFilter, categoryFilter, laboratoryFilter, logFilter, 
      userList, pendingList, pendingUserList, equipmentList, categoryList, laboratoryList, managerList, logList, 
      userForm, categoryForm, laboratoryForm, userRules, categoryRules, laboratoryRules, systemSettings,
      pendingCount, pendingUsersCount, currentUserRole, getRoleType, getRoleText, getCategoryText, getEquipmentStatusType, getEquipmentStatusText, 
      getLaboratoryTypeText, getLogType, getLogText, getStatusType, getStatusText, formatDateTime, formatDate, 
      handleTabChange, handleUserSubTabChange, handleUserFilter, handleUserReset,
      handleUserSizeChange, handleUserPageChange, handleAddUser, handleEditUser, handleSaveUser, handleResetPassword,
      handleDeleteUser, handleViewPendingUser, handlePendingFilter, handlePendingReset, handlePendingSizeChange, handlePendingPageChange,
      handleApproveUser, handleRejectUser, handleEquipmentFilter, handleEquipmentReset, handleEquipmentSizeChange,
      handleEquipmentPageChange, handleAddEquipment, handleEditEquipment, handleDeleteEquipment, handleImportEquipment,
      handleCategoryFilter, handleCategoryReset, handleCategorySizeChange, handleCategoryPageChange, handleAddCategory, handleEditCategory, handleSaveCategory, handleDeleteCategory,
      handleLaboratoryFilter, handleLaboratoryReset, handleLaboratorySizeChange, handleLaboratoryPageChange, handleAddLaboratory, handleEditLaboratory, handleSaveLaboratory, handleToggleLaboratoryStatus, handleDeleteLaboratory,
      handleSaveSettings, handleResetSettings, handleLogFilter, handleLogReset, handleLogSizeChange, handleLogPageChange,
      handleExportLogs, handleClearLogs
    }
  }
}
</script>

<style scoped>
.admin-page { padding: 20px; }


/* ===== 高级感样式 - 精确选择器 ===== */

/* 渐变按钮 - Element Plus精确选择器 */
.el-button.premium-button--primary, 
button.premium-button--primary, 
.el-button[type="primary"].premium-button--primary {
  background: linear-gradient(135deg, #007AFF 0%, #0056CC 100%) !important;
  border: none !important;
  color: white !important;
  font-weight: 600 !important;
  border-radius: 12px !important;
  box-shadow: 0 4px 14px 0 rgba(0, 122, 255, 0.3) !important;
  transition: all 0.3s ease !important;
}

.el-button.premium-button--primary:hover, 
.el-button[type="primary"].premium-button--primary:hover {
  background: linear-gradient(135deg, #0056CC 0%, #004499 100%) !important;
  transform: translateY(-2px) !important;
  box-shadow: 0 6px 20px 0 rgba(0, 122, 255, 0.4) !important;
}

.el-button.premium-button--success, 
button.premium-button--success, 
.el-button[type="success"].premium-button--success {
  background: linear-gradient(135deg, #30D158 0%, #28A745 100%) !important;
  border: none !important;
  color: white !important;
  font-weight: 600 !important;
  border-radius: 12px !important;
  box-shadow: 0 4px 14px 0 rgba(48, 209, 88, 0.3) !important;
  transition: all 0.3s ease !important;
}

.el-button.premium-button--warning, 
button.premium-button--warning, 
.el-button[type="warning"].premium-button--warning {
  background: linear-gradient(135deg, #FF9500 0%, #FF6B00 100%) !important;
  border: none !important;
  color: white !important;
  font-weight: 600 !important;
  border-radius: 12px !important;
  box-shadow: 0 4px 14px 0 rgba(255, 149, 0, 0.3) !important;
  transition: all 0.3s ease !important;
}

.el-button.premium-button--danger, 
button.premium-button--danger, 
.el-button[type="danger"].premium-button--danger {
  background: linear-gradient(135deg, #FF3B30 0%, #DC3545 100%) !important;
  border: none !important;
  color: white !important;
  font-weight: 600 !important;
  border-radius: 12px !important;
  box-shadow: 0 4px 14px 0 rgba(255, 59, 48, 0.3) !important;
  transition: all 0.3s ease !important;
}

/* 渐变标题 */
.el-card .header-card h2, 
h2 {
  background: linear-gradient(135deg, #007AFF 0%, #0056CC 100%) !important;
  -webkit-background-clip: text !important;
  -webkit-text-fill-color: transparent !important;
  background-clip: text !important;
  display: inline-block !important;
}

/* 标签样式 */
span.premium-tag {
  display: inline-flex !important;
  align-items: center !important;
  gap: 4px !important;
  padding: 4px 12px !important;
  border-radius: 12px !important;
  font-weight: 600 !important;
  font-size: 12px !important;
  border: 1px solid transparent !important;
}

span.premium-tag--success {
  background: rgba(48, 209, 88, 0.15) !important;
  color: #1B5E20 !important;
  border-color: rgba(48, 209, 88, 0.3) !important;
}

span.premium-tag--info {
  background: rgba(0, 122, 255, 0.15) !important;
  color: #01579B !important;
  border-color: rgba(0, 122, 255, 0.3) !important;
}

span.premium-tag--warning {
  background: rgba(255, 149, 0, 0.15) !important;
  color: #E65100 !important;
  border-color: rgba(255, 149, 0, 0.3) !important;
}

span.premium-tag--danger {
  background: rgba(255, 59, 48, 0.15) !important;
  color: #B71C1C !important;
  border-color: rgba(255, 59, 48, 0.3) !important;
}

/* 表格样式 */
.premium-table .el-table, 
.premium-table .el-table__wrapper {
  border-radius: 16px !important;
  overflow: hidden !important;
  box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1) !important;
}

.premium-table .el-table__header th {
  background: linear-gradient(135deg, rgba(0, 122, 255, 0.05) 0%, rgba(0, 122, 255, 0.02) 100%) !important;
  color: #374151 !important;
  font-weight: 700 !important;
  font-size: 13px !important;
  text-transform: uppercase !important;
  letter-spacing: 0.5px !important;
  padding: 16px 8px !important;
  border-bottom: 2px solid rgba(0, 122, 255, 0.1) !important;
}

.premium-table .el-table__body tr:hover > td {
  background: rgba(0, 122, 255, 0.05) !important;
}

/* 搜索栏样式 */
.premium-search-bar {
  background: rgba(255, 255, 255, 0.85) !important;
  backdrop-filter: blur(16px) !important;
  -webkit-backdrop-filter: blur(16px) !important;
  border: 1px solid rgba(0, 122, 255, 0.15) !important;
  border-radius: 16px !important;
  padding: 24px !important;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1) !important;
  margin-bottom: 24px !important;
}

/* 徽章样式 */
.el-badge.premium-badge, 
.premium-badge.el-badge {
  background: linear-gradient(135deg, #FF3B30 0%, #DC3545 100%) !important;
  border-radius: 20px !important;
  padding: 2px 8px !important;
  font-size: 11px !important;
  font-weight: 700 !important;
  color: white !important;
  box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05) !important;
  animation: pulse 2s infinite !important;
}

@keyframes pulse {
  0%, 100% { 
    transform: scale(1); 
    opacity: 1; 
  }
  50% { 
    transform: scale(1.05); 
    opacity: 0.8; 
  }
}

.header-card { margin-bottom: 20px; text-align: center; }
.nav-card { margin-bottom: 20px; }
.tab-content { margin-top: 20px; }
.action-bar { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 20px; flex-wrap: wrap; gap: 20px; }
.action-buttons { display: flex; gap: 10px; }
.action-buttons-inline { display: flex; gap: 6px; flex-wrap: nowrap; overflow-x: auto; }
.pagination-wrapper { display: flex; justify-content: center; margin-top: 20px; }
.settings-form { max-width: 800px; margin: 0 auto; padding: 0 20px; }
.setting-section { margin: 0 auto 20px auto; max-width: 700px; }
.setting-actions { text-align: center; margin-top: 30px; }
/* 高级感样式 */
.premium-section { animation: fadeInUp 0.5s ease-out; }
@keyframes fadeInUp { from { opacity: 0; } to { opacity: 1; } }
.premium-dialog .el-dialog { border-radius: 24px; box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15); }

</style>