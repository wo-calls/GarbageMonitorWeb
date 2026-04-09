<!-- 个人中心页面 -->
<template>
  <div class="profile">
    <div class="user-wrapper">
      <el-row :gutter="20">
        <!-- 用户信息卡片：窄屏时占满一行并换行显示，宽屏时固定比例不收缩 -->
        <el-col :xs="24" :sm="24" :md="8" :lg="8" class="profile-card-col">
          <el-card class="profile-card" shadow="hover">
            <template #header>
              <div class="card-header">
                <span class="header-title">个人信息</span>
              </div>
            </template>
          <div class="profile-info">
            <el-upload
              class="avatar-uploader"
              :auto-upload="false"
              :show-file-list="false"
              :on-change="handleAvatarChange"
              :before-upload="beforeAvatarUpload"
            >
              <div class="info-user-avatar">
                <el-avatar
                  :size="100"
                  :src="(userInfo?.avatarUrl && String(userInfo?.avatarUrl).trim()) ? userInfo.avatarUrl : undefined"
                />
                <el-icon class="info-user-avatar-icon">
                  <svg class="info-user-avatar-icon-svg" viewBox="0 0 1024 1024" xmlns="http://www.w3.org/2000/svg">
                    <path d="M481.749333 353.792c16.682667-16.64 43.690667-16.64 60.373334 0l120.917333 120.832 3.541333 4.010667a42.666667 42.666667 0 0 1-63.872 56.32L554.666667 486.954667V896a42.666667 42.666667 0 0 1-85.333334 0v-409.173333l-48.170666 48.128a42.666667 42.666667 0 0 1-60.330667 0l-3.541333-4.010667a42.666667 42.666667 0 0 1 3.541333-56.32zM512 85.333333c122.538667 0 227.84 73.813333 273.92 179.370667A213.333333 213.333333 0 0 1 725.333333 682.666667a42.666667 42.666667 0 0 1-4.992-85.034667L725.333333 597.333333a128 128 0 0 0 36.394667-250.794666l-38.144-11.264-15.914667-36.437334a213.376 213.376 0 0 0-407.296 58.026667l-7.381333 58.368-57.173333 13.824A85.418667 85.418667 0 0 0 256 597.333333h42.666667a42.666667 42.666667 0 0 1 0 85.333334H256a170.666667 170.666667 0 0 1-40.277333-336.554667A298.709333 298.709333 0 0 1 512 85.333333z" fill="currentColor"/>
                  </svg>
                </el-icon>
              </div>
            </el-upload>
            <div class="profile-summary">
              <div class="profile-main-name">{{ userInfo?.realName || userInfo?.username || '—' }}</div>
            </div>
            <div class="profile-info-separator"></div>
            <div class="info-list">
              <div class="info-item">
                <el-icon class="info-item-icon"><User /></el-icon>
                <span class="label">用户名称：</span>
                <span class="value">{{ userInfo?.username }}</span>
              </div>
              <div class="info-item">
                <el-icon class="info-item-icon"><Iphone /></el-icon>
                <span class="label">手机号码：</span>
                <span class="value">{{ userInfo?.phone }}</span>
              </div>
              <div class="info-item">
                <el-icon class="info-item-icon"><Message /></el-icon>
                <span class="label">邮箱账号：</span>
                <span class="value">{{ userInfo?.email }}</span>
              </div>
              <div class="info-item">
                <el-icon class="info-item-icon"><Key /></el-icon>
                <span class="label">所属角色：</span>
                <span class="value">{{ userInfo?.role === 1 ? '管理员' : '普通用户' }}</span>
              </div>
            </div>
          </div>
        </el-card>
        </el-col>

        <!-- 修改资料卡片：填充剩余空间，窄屏时占满一行并换行，宽度缩小时仅本列收缩直至分行 -->
        <el-col :xs="24" :sm="24" :md="16" :lg="16" class="profile-edit-col">
          <el-card class="profile-edit-card" shadow="hover">
            <template #header>
              <div class="card-header">
                <span class="header-title">修改资料</span>
              </div>
            </template>
            <el-form
              ref="editFormRef"
              :model="editForm"
              :rules="editRules"
              label-width="80px"
              label-position="right"
              status-icon
              hide-required-asterisk
              class="profile-edit-form"
            >
              <el-form-item label="用户昵称" prop="realName">
                <el-input
                  v-model="editForm.realName"
                  placeholder="请输入用户昵称"
                />
              </el-form-item>
              <el-form-item label="手机号码" prop="phone">
                <el-input
                  v-model="editForm.phone"
                  placeholder="请输入手机号码"
                />
              </el-form-item>
              <el-form-item label="邮箱" prop="email">
                <el-input
                  v-model="editForm.email"
                  placeholder="请输入邮箱"
                />
              </el-form-item>
              <el-form-item>
                <el-button
                  type="primary"
                  :loading="editLoading"
                  @click="handleSaveEdit"
                >
                  保存修改
                </el-button>
              </el-form-item>
            </el-form>
          </el-card>
        </el-col>
      </el-row>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import type { FormInstance, UploadProps, FormItemRule } from 'element-plus'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'
import { updateUser, updateProfile } from '@/api/user'
import { fileRequest } from '@/api/file_request'
import type { UpdateUserParams } from '@/types/user'
import { User, Iphone, Message, Key } from '@element-plus/icons-vue'

const userStore = useUserStore()

onMounted(() => {
  syncEditFormFromUser()
})

// 用户信息
const userInfo = computed(() => userStore.userInfo)

// 将用户信息同步到编辑表单（修改资料卡片）
function syncEditFormFromUser() {
  const u = userStore.userInfo
  editForm.value = {
    realName: u?.realName || '',
    phone: u?.phone || '',
    email: u?.email || ''
  }
}

// 编辑表单
const editForm = ref({
  realName: '',
  phone: '',
  email: ''
})

// 编辑表单校验规则
const editRules = {
  realName: [
    { required: true, message: '请输入真实姓名', trigger: 'blur' },
    { min: 2, max: 20, message: '真实姓名长度应在2-20个字符之间', trigger: 'blur' }
  ],
  phone: [
    { required: true, message: '请输入手机号', trigger: 'blur' },
    { pattern: /^1[3-9]\d{9}$/, message: '请输入正确的手机号', trigger: 'blur' }
  ],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { pattern: /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/, message: '请输入正确的邮箱地址', trigger: 'blur' }
  ]
} satisfies Record<string, FormItemRule[]>

const editLoading = ref(false)
const editFormRef = ref<FormInstance>()

// 处理保存编辑（修改资料卡片内提交）
const handleSaveEdit = async () => {
  if (!editFormRef.value) return

  try {
    await editFormRef.value.validate()
    editLoading.value = true

    await updateUser({
      id: userInfo.value?.id as number,
      realName: editForm.value.realName,
      phone: editForm.value.phone,
      email: editForm.value.email,
      role: userInfo.value?.role as number,
      status: userInfo.value?.status as number
    })

    // 更新本地用户信息
    const storedUserInfo = localStorage.getItem('userInfo')
    if (storedUserInfo) {
      const data = JSON.parse(storedUserInfo)
      data.userInfo = {
        ...data.userInfo,
        realName: editForm.value.realName,
        phone: editForm.value.phone,
        email: editForm.value.email
      }
      localStorage.setItem('userInfo', JSON.stringify(data))
      userStore.initUserInfo()
    }

    ElMessage.success('个人信息修改成功')
  } catch (error) {
    console.error('修改个人信息失败:', error)
  } finally {
    editLoading.value = false
  }
}

// 处理头像上传前的验证
const beforeAvatarUpload: UploadProps['beforeUpload'] = (file) => {
  const isJPG = file.type === 'image/jpeg'
  const isPNG = file.type === 'image/png'
  const isLt2M = file.size / 1024 / 1024 < 2

  if (!isJPG && !isPNG) {
    ElMessage.error('头像只能是 JPG 或 PNG 格式!')
    return false
  }
  if (!isLt2M) {
    ElMessage.error('头像大小不能超过 2MB!')
    return false
  }
  return true
}

// 处理头像文件改变（使用 avatar 桶，并保存后端返回的 /api/static 地址，避免走 /file/ 接口触发 404）
const handleAvatarChange: UploadProps['onChange'] = async (uploadFile) => {
  if (!uploadFile.raw) return
  
  try {
    const res = await fileRequest.upload<{ url: string; bucket: string; objectKey: string }>('avatar', uploadFile.raw)
    const avatarUrl = res?.url ?? (res?.bucket && res?.objectKey ? fileRequest.getFileUrl(res.bucket, res.objectKey) : '')
    if (!avatarUrl) {
      ElMessage.error('头像上传失败')
      return
    }

    await updateProfile({ avatarUrl })
    
    const storedUserInfo = localStorage.getItem('userInfo')
    if (storedUserInfo) {
      const data = JSON.parse(storedUserInfo)
      data.userInfo = { ...data.userInfo, avatarUrl }
      localStorage.setItem('userInfo', JSON.stringify(data))
      userStore.initUserInfo()
    }
    
    ElMessage.success('头像更新成功')
  } catch (error) {
    console.error('头像上传失败:', error)
    ElMessage.error('头像上传失败')
  }
}
</script>

<style scoped>
/* 与用户管理页对齐：去掉左右内边距，由 main 统一留白 */
.profile {
  padding: 0;
  min-height: calc(100vh - 140px);
  background-color: #f5f7fa;
}

.user-wrapper {
  max-width: 1105px;
  margin: 0;
  min-height: 439px;
}

/* 宽屏：第一列固定宽度不随宽度变化，第二列填充剩余并随宽度收缩，不足时第二列换行 */
@media (min-width: 992px) {
  .user-wrapper .el-row {
    display: flex;
    flex-wrap: wrap;
  }
  .user-wrapper .el-row .profile-card-col {
    flex: 0 0 305px;
    width: 305px;
    min-width: 305px;
    max-width: 305px;
  }
  .user-wrapper .el-row .profile-edit-col {
    flex: 1 1 0;
    min-width: 260px;
    max-width: none;
  }
}

/* 窄屏分行时，第二列与第一列之间留出间距 */
@media (max-width: 991px) {
  .user-wrapper .profile-edit-col {
    margin-top: 20px;
  }
}

.profile-card,
.profile-edit-card {
  height: 100%;
  transition: all 0.3s;
}

.profile-card:hover,
.profile-edit-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-title {
  font-size: 16px;
  font-weight: bold;
  display: flex;
  align-items: center;
  gap: 8px;
}

.profile-info {
  display: flex;
  flex-direction: column;
  align-items: center;
  background: #fff;
}

.profile-summary {
  text-align: center;
  margin-bottom: 16px;
}

.profile-main-name {
  font-size: 18px;
  font-weight: bold;
  color: #303133;
  margin-bottom: 4px;
}

.profile-info-separator {
  width: 100%;
  height: 0;
  border-top: 1px dashed #e4e7ed;
  margin-bottom: 20px;
}

.avatar-uploader {
  margin-bottom: 20px;
}
.avatar-uploader :deep(.el-upload) {
  display: block;
}
.avatar-uploader :deep(.el-upload.el-upload--text) {
  width: 100px;
  height: 100px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto;
}

.info-user-avatar {
  position: relative;
  width: 100%;
  height: 100%;
  min-width: 100px;
  min-height: 100px;
  border-radius: 50%;
  overflow: hidden;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
}
.info-user-avatar .el-avatar {
  position: absolute;
  left: 0;
  top: 0;
  width: 100%;
  height: 100%;
}
.info-user-avatar .el-avatar img {
  object-fit: cover;
}
.info-user-avatar-icon {
  position: absolute;
  left: 50%;
  top: 50%;
  transform: translate(-50%, -50%);
  display: flex;
  align-items: center;
  justify-content: center;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.4);
  color: #fff;
  font-size: 28px;
  opacity: 0;
  transition: opacity 0.2s;
  pointer-events: none;
}
.info-user-avatar:hover .info-user-avatar-icon {
  opacity: 1;
}
.info-user-avatar-icon-svg {
  width: 28px;
  height: 28px;
  display: block;
}

.info-list {
  width: 100%;
  padding: 0 20px 0 8px;
}

.info-item {
  display: flex;
  align-items: center;
  margin-bottom: 8px;
  line-height: 24px;
  gap: 0px;
}

.info-item-icon {
  flex-shrink: 0;
  font-size: 16px;
  color: #909399;
}

.info-item .label {
  width: 80px;
  flex-shrink: 0;
  text-align: right;
  color: #606266;
  font-weight: 500;
  font-size: 14px;
}

.info-item .value {
  color: #303133;
  flex: 1;
  min-width: 0;
  font-size: 14px;
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

/* 修改资料表单：与左侧 info-list 一致的标签右对齐与左侧留白 */
.profile-edit-card :deep(.el-form-item) {
  padding-left: 8px;
  padding-right: 20px;
}
.profile-edit-card :deep(.el-form-item__label) {
  width: 80px;
  text-align: right;
  color: #606266;
  font-weight: 500;
}
.profile-edit-card :deep(.el-form-item__content) {
  flex: 1;
  min-width: 0;
}

:deep(.el-form-item__content) {
  flex-wrap: nowrap;
}

:deep(.el-input__wrapper) {
  box-shadow: 0 0 0 1px #dcdfe6 inset;
}

:deep(.el-input__wrapper:hover) {
  box-shadow: 0 0 0 1px #409eff inset;
}

:deep(.el-form--label-top .el-form-item__label) {
  margin-bottom: 8px;
}

:deep(.el-button--primary) {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
}

/* 个人中心对话框样式优化 */
:deep(.el-dialog) {
  .el-dialog__header {
    background: #ffffff !important;
    border-bottom: 1px solid var(--el-border-color-light) !important;
    padding: 20px 24px !important;
    margin: 0 !important;
  }
  
  .el-dialog__body {
    background: #ffffff !important;
    padding: 24px !important;
    margin: 0 !important;
  }
  
  .el-dialog__footer {
    background: #ffffff !important;
    border-top: 1px solid var(--el-border-color-light) !important;
    padding: 16px 24px !important;
    margin: 0 !important;
  }
}
</style> 