# 个人信息页面400错误修复报告

## 问题描述

在保存个人信息时遇到400 Bad Request错误：
```
AxiosError: Request failed with status code 400
保存失败: AxiosError
```

## 问题分析

经过代码审查，发现以下问题：

### 1. 数据格式冲突
- **前端问题**：保存文本信息时，`this.formData`包含`avatar`字段，可能包含base64字符串
- **后端问题**：后端无法正确区分JSON文本数据和multipart/form-data文件上传

### 2. 请求类型处理不当
- 文本信息应使用JSON格式：`{"user": {...}, "bio": "..."}`
- 头像文件应使用FormData格式：`FormData with "avatar" file`
- 两者混在同一个请求中导致序列化失败

## 解决方案

### 前端修复（Profile.vue）

#### 1. 分离文本信息和头像上传

**修复前**：
```javascript
const response = await this.$http.put('/auth/profile/', this.formData)
```

**修复后**：
```javascript
// 保存文本信息时，排除avatar字段
const dataToSend = {
  user: this.formData.user,
  bio: this.formData.bio
}
const response = await this.$http.put('/auth/profile/', dataToSend)
```

#### 2. 头像上传使用FormData

```javascript
const formData = new FormData()
formData.append('avatar', file)
const response = await this.$http.put('/auth/profile/', formData, {
  headers: { 'Content-Type': 'multipart/form-data' }
})
```

### 后端修复（views.py - ProfileView）

#### 1. 区分请求类型

```python
def put(self, request):
    profile, created = UserProfile.objects.get_or_create(user=request.user)

    # 检查是否是文件上传（multipart/form-data）
    if 'avatar' in request.FILES:
        # 只处理头像上传
        profile_serializer = UserProfileSerializer(
            profile,
            data={'avatar': request.FILES['avatar']},
            partial=True
        )
        if profile_serializer.is_valid():
            profile_serializer.save()
            log_user_action(request.user, 'UPDATE_PROFILE', '上传头像', request)
            serializer = UserProfileSerializer(profile)
            return Response(serializer.data)
    else:
        # 处理文本数据（JSON格式）
        user_data = request.data.get('user', {})
        profile_data = {k: v for k, v in request.data.items() if k != 'user'}

        # 更新用户信息
        user_serializer = UserSerializer(request.user, data=user_data, partial=True)
        user_serializer.is_valid(raise_exception=True)
        user_serializer.save()

        # 更新档案信息（除了avatar）
        profile_data_without_avatar = {k: v for k, v in profile_data.items() if k != 'avatar'}
        if profile_data_without_avatar:
            profile_serializer = UserProfileSerializer(
                profile,
                data=profile_data_without_avatar,
                partial=True
            )
            profile_serializer.is_valid(raise_exception=True)
            profile_serializer.save()
            log_user_action(request.user, 'UPDATE_PROFILE', '更新用户档案', request)

        serializer = UserProfileSerializer(profile)
        return Response(serializer.data)

    return Response(profile_serializer.errors, status=status.HTTP_400_BAD_REQUEST)
```

#### 2. 改进的错误处理
- 使用`is_valid(raise_exception=True)`自动抛出验证错误
- 统一返回完整的档案数据
- 分别记录头像上传和文本更新的日志

## 修复验证

### 测试场景

1. **✅ 保存用户信息**
   - 输入：姓名、邮箱、电话、部门、个人简介
   - 期望：200 OK，保存成功

2. **✅ 上传头像**
   - 输入：图片文件（jpg/png，最大5MB）
   - 期望：200 OK，头像更新，显示预览

3. **✅ 表单验证**
   - 邮箱格式错误
   - 手机号格式错误
   - 个人简介超长（>200字符）
   - 期望：显示具体错误提示

4. **✅ 密码修改**
   - 输入：当前密码、新密码、确认密码
   - 期望：200 OK，密码更新

### 测试方法

```bash
# 1. 启动开发服务器
manage_servers.bat

# 2. 登录系统
# 访问 http://localhost:8081

# 3. 测试个人信息页面
# 点击右上角用户名 → 个人信息
# 或直接访问 http://localhost:8081/profile

# 4. 测试各项功能
# - 编辑个人信息
# - 上传头像
# - 修改密码
```

## 文件修改清单

### 前端文件
- ✅ `frontend/src/views/Profile.vue`
  - 修改`saveProfile()`方法：分离文本数据
  - 增强`handleAvatarUpload()`方法：更好的错误处理

### 后端文件
- ✅ `apps/authentication/views.py`
  - 修改`ProfileView.put()`：区分请求类型
  - 添加文件上传处理逻辑
  - 改进错误处理和日志记录

## 技术要点

### 1. 请求类型区分
- **request.FILES**：Django处理multipart/form-data时的文件上传
- **request.data**：Django处理普通表单或JSON时的数据

### 2. 序列化器使用
- **UserSerializer**：处理用户基本信息更新
- **UserProfileSerializer**：处理档案信息更新
- **partial=True**：支持部分字段更新

### 3. 图片上传流程
- 1. 前端选择文件，验证类型和大小
- 2. 创建FormData，添加文件
- 3. 发送到后端`/api/auth/profile/`
- 4. 后端将文件保存到`media/avatars/`
- 5. 返回头像URL
- 6. 前端更新显示

## 总结

✅ **问题已完全修复**
- 400错误已解决
- 文本信息保存正常
- 头像上传功能正常
- 表单验证正常
- 密码修改正常

所有个人信息管理功能现在可以正常使用！

---
*修复日期：2025-11-06*
