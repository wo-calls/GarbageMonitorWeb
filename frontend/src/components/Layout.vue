<!-- 基础布局组件 -->
<template>
  <el-container class="layout-container">
    <!-- 侧边栏 -->
    <el-aside :width="isCollapse ? '64px' : '200px'" class="aside">
      <div class="logo" :class="{ 'logo-collapse': isCollapse }">
        <img src="@/assets/images/logo.png" alt="logo" />
        <span v-show="!isCollapse">校园垃圾检测系统</span>
      </div>
      <el-menu
        :default-active="activeMenu"
        class="menu"
        :router="true"
        :collapse="isCollapse"
        background-color="transparent"
        text-color="#475569"
        active-text-color="#00d4aa"
      >
        <!-- 普通用户菜单 -->
        <template v-if="!isAdmin">
          <el-menu-item index="/dashboard">
            <el-icon><Monitor /></el-icon>
            <template #title>监控首页</template>
          </el-menu-item>
          <el-menu-item index="/camera">
            <el-icon><VideoCamera /></el-icon>
            <template #title>监控设备</template>
          </el-menu-item>
          <el-menu-item index="/detection/record">
            <el-icon><Document /></el-icon>
            <template #title>检测记录</template>
          </el-menu-item>
          <el-menu-item index="/sms-notification">
            <el-icon><Bell /></el-icon>
            <template #title>短信通知</template>
          </el-menu-item>
          <el-menu-item index="/monitor">
            <el-icon><View /></el-icon>
            <template #title>实时监控</template>
          </el-menu-item>
          <el-menu-item index="/map">
            <el-icon><Location /></el-icon>
            <template #title>地图监控</template>
          </el-menu-item>
          <el-menu-item index="/bigscreen">
            <el-icon><Platform /></el-icon>
            <template #title>系统控制台</template>
          </el-menu-item>
        </template>

        <!-- 管理员菜单 -->
        <template v-else>
          <el-menu-item index="/admin/users">
            <el-icon><User /></el-icon>
            <template #title>用户管理</template>
          </el-menu-item>
          <el-menu-item index="/camera">
            <el-icon><VideoCamera /></el-icon>
            <template #title>监控设备</template>
          </el-menu-item>
          <el-menu-item index="/detection/record">
            <el-icon><Warning /></el-icon>
            <template #title>检测记录</template>
          </el-menu-item>
          <el-menu-item index="/sms-notification">
            <el-icon><Bell /></el-icon>
            <template #title>短信通知</template>
          </el-menu-item>
          <el-menu-item index="/monitor">
            <el-icon><View /></el-icon>
            <template #title>实时监控</template>
          </el-menu-item>
          <el-menu-item index="/map">
            <el-icon><Location /></el-icon>
            <template #title>地图监控</template>
          </el-menu-item>
          <el-menu-item index="/bigscreen">
            <el-icon><Platform /></el-icon>
            <template #title>系统控制台</template>
          </el-menu-item>
          <el-menu-item index="/admin">
            <el-icon><Platform /></el-icon>
            <template #title>可视化大屏</template>
          </el-menu-item>
        </template>
      </el-menu>
    </el-aside>

    <!-- 主要内容区 -->
    <el-container class="right-container">
      <!-- 头部 -->
      <el-header class="header">
        <div class="header-left">
          <el-icon
            class="collapse-btn"
            @click="toggleCollapse"
          >
            <Fold v-if="!isCollapse" />
            <Expand v-else />
          </el-icon>
          <el-breadcrumb separator="/">
            <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
            <el-breadcrumb-item>{{ route.meta.title }}</el-breadcrumb-item>
          </el-breadcrumb>
        </div>
        <div class="header-right">
          <AlgoHealthCheck class="health-check" />
          <div class="header-tool" @click="openSmsRecipientDialog">
            <el-tooltip content="短信通知设置" placement="bottom">
              <div class="el-tooltip__trigger">
                <el-badge :value="notificationCount" :hidden="notificationCount === 0" :max="99">
                  <el-icon class="header-tool-icon"><Bell /></el-icon>
                </el-badge>
              </div>
            </el-tooltip>
          </div>
          <div class="header-user-tool">
            <el-dropdown popper-class="user-dropdown-popper" @command="handleCommand">
              <div class="user-info-trigger">
                <el-avatar :size="28" :src="(userInfo?.avatarUrl && String(userInfo.avatarUrl).trim()) ? userInfo.avatarUrl : undefined" />
                <span class="user-info-name">{{ userInfo?.username }}</span>
                <el-icon class="user-info-arrow"><ArrowDown /></el-icon>
              </div>
              <template #dropdown>
                <el-dropdown-menu class="user-dropdown-menu">
                  <el-dropdown-item command="profile">
                    <el-icon class="dropdown-item-icon"><User /></el-icon>
                    <span>个人信息</span>
                  </el-dropdown-item>
                  <el-dropdown-item command="password">
                    <el-icon class="dropdown-item-icon"><Lock /></el-icon>
                    <span>修改密码</span>
                  </el-dropdown-item>
                  <el-dropdown-item command="logout" divided>
                    <el-icon class="dropdown-item-icon"><SwitchButton /></el-icon>
                    <span>退出登录</span>
                  </el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </div>
        </div>
      </el-header>

      <!-- 短信通知设置（顶栏铃铛，与监控设备表单弹窗同款样式） -->
      <el-dialog
        v-model="smsRecipientDialogVisible"
        width="520px"
        align-center
        class="user-form-dialog sms-recipient-dialog"
        destroy-on-close
        show-close
        @closed="onSmsRecipientDialogClosed"
      >
        <template #header>
          <div class="user-modal-header">短信通知设置</div>
        </template>
        <div class="user-modal-body is-form">
          <el-form label-position="top" class="sms-recipient-dialog__form">
            <el-form-item label="启用短信通知">
              <el-switch
                v-model="smsNotification.enabled"
                active-text="开"
                inactive-text="关"
                inline-prompt
              />
            </el-form-item>
            <el-form-item v-if="smsNotification.enabled" label="通知接收人" class="sms-recipient-dialog__item-recipients">
              <div class="sms-recipient-panel" ref="smsRecipientPanelRef">
                <el-select
                  v-model="recipientIds"
                  multiple
                  filterable
                  placeholder="选择接收人（可多选）"
                  class="sms-user-select-multi"
                  :loading="loadingUsers"
                  no-data-text="无匹配用户，请调整筛选条件或清空搜索"
                  @change="onRecipientChange"
                >
                  <el-option
                    v-for="user in filteredSystemUsers"
                    :key="user.id"
                    :label="formatUserLabel(user)"
                    :value="user.id"
                  />
                </el-select>
              </div>
            </el-form-item>
            <div
              v-if="smsNotification.enabled && smsNotification.recipients.length === 0"
              class="sms-form__hint sms-recipient-dialog__hint"
            >
              <el-icon><WarningFilled /></el-icon>
              未选择接收人时，监控页不会发送任何通知。
            </div>
          </el-form>
        </div>
        <template #footer>
          <div class="user-modal-footer sms-recipient-dialog__footer">
            <div class="sms-recipient-dialog__footer-actions">
              <el-button @click="smsRecipientDialogVisible = false">取消</el-button>
              <el-button type="primary" :loading="smsPanelSaving" @click="handleSmsPanelSave">
                保存设置
              </el-button>
            </div>
          </div>
        </template>
      </el-dialog>

      <!-- 修改密码弹窗（与 user-form-dialog 同款样式） -->
      <el-dialog
        v-model="passwordDialogVisible"
        class="user-form-dialog"
        width="420px"
        align-center
        destroy-on-close
        @close="resetPasswordForm"
      >
        <template #header>
          <div class="user-modal-header">修改密码</div>
        </template>
        <div class="user-modal-body is-form">
          <el-form
            ref="passwordFormRef"
            :model="passwordForm"
            :rules="passwordRules"
            label-width="80px"
            label-position="right"
            status-icon
          >
            <el-form-item label="旧密码" prop="oldPassword">
              <el-input
                v-model="passwordForm.oldPassword"
                type="password"
                show-password
                placeholder="请输入旧密码"
              />
            </el-form-item>
            <el-form-item label="新密码" prop="newPassword">
              <el-input
                v-model="passwordForm.newPassword"
                type="password"
                show-password
                placeholder="请输入新密码"
              />
            </el-form-item>
            <el-form-item label="确认密码" prop="confirmPassword">
              <el-input
                v-model="passwordForm.confirmPassword"
                type="password"
                show-password
                placeholder="请确认新密码"
              />
            </el-form-item>
          </el-form>
        </div>
        <template #footer>
          <div class="user-modal-footer">
            <el-button @click="passwordDialogVisible = false">取消</el-button>
            <el-button type="primary" :loading="passwordLoading" @click="handleChangePassword">
              保存
            </el-button>
          </div>
        </template>
      </el-dialog>

      <!-- 内容区 -->
      <el-main class="main">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { useSmsRecipientPanel } from '@/composables/useSmsRecipientPanel'
import { ElMessage } from 'element-plus'
import type { FormInstance, FormItemRule } from 'element-plus'
import {
  Monitor,
  User,
  Fold,
  Expand,
  View,
  Warning,
  VideoCamera,
  Document,
  Platform,
  Location,
  ArrowDown,
  Bell,
  Lock,
  SwitchButton,
  Search,
  WarningFilled,
} from '@element-plus/icons-vue'
import AlgoHealthCheck from './AlgoHealthCheck.vue'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

// 计算当前激活的菜单项
const activeMenu = computed(() => route.path)

// 用户信息
const userInfo = computed(() => userStore.userInfo)

// 是否是管理员
const isAdmin = computed(() => userStore.isAdmin())

// 侧边栏折叠状态
const isCollapse = ref(false)

const smsRecipientDialogVisible = ref(false)
const smsPanelSaving = ref(false)

const {
  smsNotification,
  systemUsers,
  userSearchKeyword,
  loadingUsers,
  recipientIds,
  filteredSystemUsers,
  formatUserLabel,
  fetchSystemUsers,
  onRecipientChange,
  resetSearch,
  persistSettings,
} = useSmsRecipientPanel()

/** 顶栏角标：本地会话中的发送记录条数 */
const notificationCount = computed(() => smsNotification.value.history.length)

watch(smsRecipientDialogVisible, (open) => {
  if (open) {
    resetSearch()
    fetchSystemUsers()
  }
})

const openSmsRecipientDialog = () => {
  smsRecipientDialogVisible.value = true
}

const onSmsRecipientDialogClosed = () => {
  resetSearch()
}

const handleSmsPanelSave = () => {
  smsPanelSaving.value = true
  try {
    persistSettings()
    ElMessage.success('设置已保存到本地浏览器')
    smsRecipientDialogVisible.value = false
  } finally {
    smsPanelSaving.value = false
  }
}

// 切换侧边栏折叠状态
const toggleCollapse = () => {
  isCollapse.value = !isCollapse.value
}

// 处理下拉菜单命令
const handleCommand = (command: string) => {
  switch (command) {
    case 'profile':
      router.push('/profile')
      break
    case 'password':
      passwordDialogVisible.value = true
      break
    case 'logout':
      userStore.logout()
      break
  }
}

// ---------- 修改密码弹窗（顶栏下拉「修改密码」打开） ----------
const passwordDialogVisible = ref(false)
const passwordForm = ref({
  oldPassword: '',
  newPassword: '',
  confirmPassword: ''
})
const validatePass2 = (_rule: unknown, value: string, callback: (err?: Error) => void) => {
  if (value === '') {
    callback(new Error('请再次输入密码'))
  } else if (value !== passwordForm.value.newPassword) {
    callback(new Error('两次输入密码不一致!'))
  } else {
    callback()
  }
}
const passwordRules: Record<string, FormItemRule[]> = {
  oldPassword: [
    { required: true, message: '请输入旧密码', trigger: 'blur' },
    { min: 6, max: 20, message: '密码长度应在6-20个字符之间', trigger: 'blur' }
  ],
  newPassword: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, max: 20, message: '密码长度应在6-20个字符之间', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请再次输入密码', trigger: 'blur' },
    { validator: validatePass2, trigger: 'blur' }
  ]
}
const passwordLoading = ref(false)
const passwordFormRef = ref<FormInstance>()

const resetPasswordForm = () => {
  passwordForm.value = { oldPassword: '', newPassword: '', confirmPassword: '' }
}

const handleChangePassword = async () => {
  if (!passwordFormRef.value) return
  try {
    await passwordFormRef.value.validate()
    passwordLoading.value = true
    await userStore.changePassword({
      id: userInfo.value?.id as number,
      oldPassword: passwordForm.value.oldPassword,
      newPassword: passwordForm.value.newPassword
    })
    ElMessage.success('密码修改成功')
    passwordDialogVisible.value = false
    resetPasswordForm()
  } catch (error) {
    console.error('修改密码失败:', error)
  } finally {
    passwordLoading.value = false
  }
}

</script>

<style>
/* 全局样式重置 */
html, body {
  margin: 0;
  padding: 0;
  width: 100%;
  height: 100%;
  overflow: hidden;
}

/* 修改密码弹窗：与用户管理 user-form-dialog 同款样式 */
.user-form-dialog.el-dialog {
  .el-dialog__header {
    padding: 0 !important;
    margin: 0 !important;
    border: none !important;
  }
  .el-dialog__body {
    padding: 0 !important;
    margin: 0 !important;
    border: none !important;
  }
  .el-dialog__footer {
    padding: 0 !important;
    margin: 0 !important;
    border: none !important;
  }
}

.user-modal-header {
  height: 54px;
  line-height: 1.25;
  padding: 16px 24px 0;
  font-size: 18px;
  font-weight: 600;
  color: var(--el-text-color-primary);
  background: #fff;
  display: flex;
  align-items: flex-start;
  justify-content: flex-start;
}

.user-modal-body.is-form {
  padding: 24px;
  min-height: 200px;
  background: #fff;
}
.user-modal-body.is-form .el-form-item {
  margin-bottom: 18px;
}

.user-modal-footer {
  height: 58px;
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 12px;
  padding: 14px 32px 16px 24px;
  background: #fff;
}

/* 顶栏：短信通知设置弹窗（header/body/footer 无边框，由 user-form-dialog 统一去掉） */
.sms-recipient-dialog__form .el-form-item {
  margin-bottom: 16px;
}
.sms-recipient-dialog__item-recipients .el-form-item__content {
  line-height: normal;
}
.sms-recipient-panel {
  width: 100%;
  padding: 12px 14px 12px;
  border-radius: 10px;
  background: var(--el-fill-color-light);
  border: 1px solid var(--el-border-color-lighter);
}
.sms-user-search {
  width: 100%;
}
.sms-user-search .el-input__wrapper {
  border-radius: 8px;
}
.sms-user-search__icon {
  color: var(--el-text-color-placeholder);
  font-size: 16px;
}
.sms-recipient-meta {
  display: flex;
  align-items: center;
  min-height: 22px;
  margin: 8px 0 10px;
}
.sms-recipient-meta__text {
  font-size: 12px;
  color: var(--el-text-color-secondary);
  line-height: 1.4;
}
.sms-recipient-meta__text strong {
  color: var(--el-color-primary);
  font-weight: 600;
}
.sms-user-select-multi {
  width: 100%;
}
.sms-user-select-multi .el-select__wrapper {
  border-radius: 8px;
}
.sms-recipient-dialog__hint.sms-form__hint {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-top: 4px;
  padding: 10px 12px;
  font-size: 12px;
  color: var(--el-color-warning-dark-2);
  background: var(--el-color-warning-light-9);
  border-radius: 8px;
}
.sms-recipient-dialog__footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  width: 100%;
  flex-wrap: wrap;
  gap: 8px;
}
.sms-recipient-dialog__footer-actions {
  display: flex;
  gap: 8px;
  margin-left: auto;
}

</style>

<style scoped>
.layout-container {
  width: 100%;
  height: 100vh;
  display: flex;
  overflow: hidden;
}

.right-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.aside {
  height: 100vh;
  background: linear-gradient(180deg, #ffffff 0%, #f8fafc 50%, #f1f5f9 100%);
  transition: width 0.3s;
  overflow: hidden;
  box-shadow: 2px 0 12px rgba(0, 0, 0, 0.06);
  position: relative;
}

.aside::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(135deg, rgba(0, 212, 170, 0.04) 0%, rgba(0, 230, 184, 0.02) 100%);
  pointer-events: none;
}

.logo {
  height: 64px;
  display: flex;
  align-items: center;
  padding: 0 20px;
  color: #1e293b;
  transition: all 0.3s;
  overflow: hidden;
  white-space: nowrap;
  background: linear-gradient(90deg, rgba(0, 212, 170, 0.08) 0%, rgba(0, 230, 184, 0.05) 100%);
  border-bottom: 1px solid #e2e8f0;
  font-weight: 600;
  font-size: 15px;
  position: relative;
  z-index: 1;
}

.logo-collapse {
  padding: 0 16px;
}

.logo img {
  width: 32px;
  height: 32px;
  margin-right: 12px;
  flex-shrink: 0;
  filter: drop-shadow(0 1px 2px rgba(0, 0, 0, 0.08));
}

.menu {
  border-right: none;
  background-color: transparent;
  position: relative;
  z-index: 1;
  --el-menu-text-color: #475569;
  --el-menu-hover-text-color: #00b894;
  --el-menu-bg-color: transparent;
  --el-menu-hover-bg-color: rgba(0, 212, 170, 0.08);
  --el-menu-active-color: #00d4aa;
}

.menu:not(.el-menu--collapse) {
  width: 200px;
}

:deep(.el-menu--collapse) {
  width: 64px;
}

:deep(.el-menu-item) {
  margin: 4px 8px;
  border-radius: 8px;
  transition: all 0.3s ease;
  
  &.is-active {
    background: rgba(0, 212, 170, 0.12);
    border-right: 3px solid #00d4aa;
    color: #00d4aa;
    box-shadow: 0 2px 8px rgba(0, 212, 170, 0.15);
    transform: translateX(2px);
  }

  &:hover {
    background: rgba(0, 212, 170, 0.08);
    color: #00b894;
    transform: translateX(2px);
  }
}

.header {
  height: 64px;
  background: linear-gradient(90deg, #ffffff 0%, #f8fafc 100%);
  border-bottom: 1px solid #e2e8f0;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  position: relative;
}



.header-left {
  display: flex;
  align-items: center;
}

.collapse-btn {
  font-size: 16px;
  cursor: pointer;
  margin-right: 20px;
  transition: all 0.3s;
  color: #1e293b;
  padding: 8px;
  border-radius: 6px;
  background: rgba(255, 255, 255, 0.9);
  border: 1px solid #e2e8f0;
  display: flex;
  align-items: center;
  justify-content: center;
  min-width: 32px;
  min-height: 32px;
  
  .el-icon {
    font-size: 16px;
    font-weight: bold;
  }
  
  &:hover {
    background: linear-gradient(135deg, rgba(0, 212, 170, 0.15) 0%, rgba(0, 230, 184, 0.1) 100%);
    color: #00d4aa;
    transform: scale(1.05);
    border-color: rgba(0, 212, 170, 0.3);
  }
}

/* 面包屑导航样式 */
:deep(.el-breadcrumb) {
  font-size: 14px;
  
  .el-breadcrumb__item {
    .el-breadcrumb__inner {
      color: #64748b;
      transition: all 0.3s ease;
      
      &:hover {
        color: #00d4aa;
        text-decoration: none;
      }
      
      &.is-link {
        color: #00d4aa;
        
        &:hover {
          color: #00b894;
        }
      }
    }
    
    &:last-child {
      .el-breadcrumb__inner {
        color: #1e293b;
        font-weight: 500;
      }
    }
  }
  
  .el-breadcrumb__separator {
    color: #94a3b8;
    margin: 0 8px;
  }
}

/* 下拉菜单样式 */
:deep(.el-dropdown-menu) {
  border-radius: 8px;
  box-shadow: 0 4px 16px rgba(0, 212, 170, 0.15);
  border: 1px solid rgba(0, 212, 170, 0.2);
  
  .el-dropdown-menu__item {
    transition: all 0.3s ease;
    
    &:hover {
      background: linear-gradient(135deg, rgba(0, 212, 170, 0.15) 0%, rgba(0, 230, 184, 0.1) 100%);
      color: #00d4aa;
    }
    
    &:not(.is-disabled):hover {
      background: linear-gradient(135deg, rgba(0, 212, 170, 0.15) 0%, rgba(0, 230, 184, 0.1) 100%);
      color: #00d4aa;
    }
  }
}

/* 头像组件样式 */
:deep(.el-avatar) {
  border: 2px solid rgba(0, 212, 170, 0.3);
  transition: all 0.3s ease;
  
  &:hover {
    border-color: rgba(0, 212, 170, 0.5);
    transform: scale(1.05);
    box-shadow: 0 4px 12px rgba(0, 212, 170, 0.25);
  }
}

.header-right {
  display: flex;
  align-items: center;
  gap: 16px;
}

.header-tool {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 38px;
  height: 38px;
  border-radius: 6px;
  cursor: pointer;
  transition: background-color 0.2s, color 0.2s;
  &:hover {
    background: rgba(0, 212, 170, 0.1);
    color: #00d4aa;
  }
  .el-tooltip__trigger {
    outline: none;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .el-badge {
    height: 18px;
  }
  .header-tool-icon {
    font-size: 18px;
  }
}

.header-user-tool {
  display: flex;
  align-items: center;
  height: 38px;
  padding: 0 8px;
  border-radius: 6px;
  cursor: pointer;
  transition: background-color 0.2s, color 0.2s;
  &:hover {
    background: rgba(0, 212, 170, 0.1);
    color: #00d4aa;
  }
  .user-info-trigger {
    display: flex;
    align-items: center;
    height: 100%;
    outline: none;
  }
  .user-info-name {
    margin-left: 4px;
    line-height: 1.5;
    font-size: 14px;
    font-weight: 500;
    color: inherit;
  }
  .user-info-arrow {
    margin-left: 4px;
    font-size: 13px;
  }
}

.health-check {
  margin-right: 8px;
}

.user-info {
  display: flex;
  align-items: center;
  cursor: pointer;
  color: #475569;
  font-size: 14px;
  font-weight: 500;
  padding: 8px 12px;
  border-radius: 8px;
  transition: all 0.3s;
  
  &:hover {
    background: linear-gradient(135deg, rgba(0, 212, 170, 0.15) 0%, rgba(0, 230, 184, 0.1) 100%);
    color: #00d4aa;
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(0, 212, 170, 0.2);
  }
}

.user-info span {
  margin-left: 8px;
}

/* 顶栏用户下拉菜单（popper 在 body，需全局样式） */
.user-dropdown-popper.el-dropdown__popper {
  padding: 4px 0;
}
.user-dropdown-popper .el-dropdown-menu {
  min-width: 120px;
  padding: 4px 0;
  border-radius: 8px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.12);
}
.user-dropdown-popper .el-dropdown-menu__item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 16px;
  font-size: 14px;
  line-height: 1.5;
}
.user-dropdown-popper .el-dropdown-menu__item .dropdown-item-icon {
  font-size: 16px;
  color: #64748b;
  flex-shrink: 0;
}
.user-dropdown-popper .el-dropdown-menu__item:hover .dropdown-item-icon {
  color: #00d4aa;
}
.user-dropdown-popper .el-dropdown-menu__item.is-divided {
  border-top: 1px solid var(--el-border-color-lighter);
  margin-top: 4px;
  padding-top: 8px;
}

.main {
  flex: 1;
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  padding: 24px;
  overflow-y: auto;
  position: relative;
}



/* 路由过渡动画 */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

/* 自定义滚动条样式 */
.main::-webkit-scrollbar {
  width: 6px;
}

.main::-webkit-scrollbar-track {
  background: rgba(0, 0, 0, 0.05);
  border-radius: 3px;
}

.main::-webkit-scrollbar-thumb {
  background: linear-gradient(180deg, #00d4aa 0%, #3b82f6 100%);
  border-radius: 3px;
}

.main::-webkit-scrollbar-thumb:hover {
  background: linear-gradient(180deg, #00b894 0%, #2563eb 100%);
}
</style> 