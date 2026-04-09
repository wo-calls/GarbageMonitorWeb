<!-- 用户管理页面 -->
<template>
  <div class="user-management">
    <!-- 搜索区（移出 data-card） -->
    <div class="search-content search-content-standalone">
      <el-form :model="searchForm" label-position="right" label-width="80px" class="search-form ele-form-label-right" id="searchForm">
        <el-row :gutter="8">
          <el-col :xs="24" :sm="24" :md="12" :lg="6">
            <el-form-item label="用户名称">
              <el-input
                v-model="searchForm.username"
                placeholder="请输入"
                clearable
                class="search-input"
                @keyup.enter="handleSearch"
              />
            </el-form-item>
          </el-col>
          <el-col :xs="24" :sm="24" :md="12" :lg="6">
            <el-form-item label="手机号码">
              <el-input
                v-model="searchForm.phone"
                placeholder="请输入"
                clearable
                class="search-input"
                @keyup.enter="handleSearch"
              />
            </el-form-item>
          </el-col>
          <el-col :xs="24" :sm="24" :md="18" :lg="8">
            <el-form-item label="创建时间">
              <el-date-picker
                v-model="searchForm.createTimeRange"
                type="daterange"
                range-separator="-"
                start-placeholder="开始日期"
                end-placeholder="结束日期"
                value-format="YYYY-MM-DD"
                class="search-daterange"
              />
            </el-form-item>
          </el-col>
          <el-col :xs="24" :sm="24" :md="6" :lg="4">
            <el-form-item class="search-buttons" label-width="0">
              <el-button type="primary" @click="handleSearch" class="search-button">
                <el-icon><Search /></el-icon>
                搜索
              </el-button>
              <el-button @click="handleReset" class="search-button search-button-reset">
                <el-icon><RefreshRight /></el-icon>
                重置
              </el-button>
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>
    </div>

    <!-- 数据卡片：工具栏 + 表格 + 分页 -->
    <div class="data-card">
      <div class="ele-toolbar is-plain table-toolbar">
        <div class="toolbar-left">
          <el-button type="primary" @click="handleAdd" class="toolbar-btn">
            <el-icon><Plus /></el-icon>
            新增
          </el-button>
          <el-button type="danger" :disabled="selectedRows.length === 0" @click="handleBatchDelete" class="toolbar-btn">
            <el-icon><Delete /></el-icon>
            删除
          </el-button>
        </div>
        <div class="toolbar-right">
          <el-button link @click="handleRefresh" class="toolbar-refresh-btn" title="刷新数据">
            <el-icon><RefreshRight /></el-icon>
          </el-button>
        </div>
      </div>

      <div class="ele-pro-table-block">
        <el-table
        v-loading="showLoadingMask"
        :data="tableData"
        style="width: 100%"
        class="data-table ele-pro-table-view"
        :header-cell-style="{ background: '#fafafa', color: '#606266', fontWeight: '500', textAlign: 'center' }"
        @selection-change="handleSelectionChange"
      >
        <el-table-column type="selection" width="48" align="center" />
        <el-table-column type="index" label="" width="60" align="center" />
        <el-table-column prop="username" label="用户名称" min-width="90" align="center" />
        <el-table-column prop="realName" label="用户昵称" min-width="90" align="center" />
        <el-table-column prop="phone" label="手机号码" width="120" align="center" show-overflow-tooltip />
        <el-table-column prop="email" label="邮箱" min-width="140" align="center" show-overflow-tooltip />
        <el-table-column prop="role" label="角色" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="row.role === 1 ? 'danger' : 'info'" size="small">
              {{ row.role === 1 ? '管理员' : '普通用户' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="120" align="center">
          <template #default="{ row }">
            <div class="status-cell">
              <el-switch
                :model-value="row.status === 1"
                :loading="statusLoading[row.id]"
                active-text=""
                inactive-text=""
                @change="(val) => onStatusChange(row, !!val)"
              />
              <span class="status-text">{{ row.status === 1 ? '启用' : '禁用' }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="createTime" label="创建时间" width="180" align="center">
          <template #default="{ row }">
            {{ formatCreateTime(row.createTime) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" align="center">
          <template #default="{ row }">
            <div class="action-column">
              <el-button type="primary" link @click="handleEdit(row)" class="action-link">
                <el-icon><Edit /></el-icon>
                修改
              </el-button>
              <span class="action-divider">|</span>
              <el-button type="danger" link @click="handleDelete(row)" class="action-link">
                <el-icon><Delete /></el-icon>
                删除
              </el-button>
              <span class="action-divider">|</span>
              <el-dropdown trigger="click" @command="(cmd: string) => handleMoreCommand(cmd, row)">
                <el-button link class="action-link more-btn">
                  更多<el-icon class="el-icon--right"><ArrowDown /></el-icon>
                </el-button>
                <template #dropdown>
                  <el-dropdown-menu>
                    <el-dropdown-item command="resetPassword">
                      <el-icon><Key /></el-icon>
                      重置密码
                    </el-dropdown-item>
                  </el-dropdown-menu>
                </template>
              </el-dropdown>
            </div>
          </template>
        </el-table-column>
      </el-table>
      <div class="pagination-container">
        <el-config-provider :locale="zhCn">
          <el-pagination
            v-model:current-page="pagination.current"
            v-model:page-size="pagination.size"
            :total="pagination.total"
            :page-sizes="[10, 20, 50, 100]"
            layout="total, sizes, prev, pager, next, jumper"
            background
            @size-change="handleSizeChange"
            @current-change="handleCurrentChange"
          />
        </el-config-provider>
      </div>
      </div>
    </div>

    <!-- 用户表单对话框 -->
    <el-dialog
      v-model="dialogVisible"
      width="500px"
      :show-close="true"
      class="user-form-dialog"
    >
      <template #header>
        <div class="user-modal-header">
          {{ dialogType === 'add' ? '新增用户' : '编辑用户' }}
        </div>
      </template>
      <div class="user-modal-body is-form">
        <el-form
          ref="formRef"
          :model="form"
          :rules="formRules"
          label-width="80px"
          class="user-form"
          id="userForm"
        >
          <el-form-item
            v-if="dialogType === 'add'"
            label="用户名称"
            prop="username"
          >
            <el-input
              v-model="form.username"
              placeholder="请输入用户名称"
            />
          </el-form-item>
          <el-form-item
            v-if="dialogType === 'edit'"
            label="用户名称"
          >
            <el-input
              :model-value="form.username"
              disabled
              placeholder="用户名称"
            />
          </el-form-item>
          <el-form-item
            v-if="dialogType === 'add'"
            label="用户密码"
            prop="password"
          >
            <el-input
              v-model="form.password"
              type="password"
              show-password
              placeholder="请输入用户密码"
            />
          </el-form-item>
          <el-form-item label="用户昵称" prop="realName">
            <el-input
              v-model="form.realName"
              placeholder="请输入用户昵称"
            />
          </el-form-item>
          <el-form-item label="手机号码" prop="phone">
            <el-input
              v-model="form.phone"
              placeholder="请输入手机号码"
            />
          </el-form-item>
          <el-form-item label="邮箱" prop="email">
            <el-input
              v-model="form.email"
              placeholder="请输入邮箱"
            />
          </el-form-item>
          <el-form-item label="角色" prop="role">
            <el-select
              v-model="form.role"
              placeholder="请选择角色"
              style="width: 100%"
              popper-class="role-select-dropdown"
              id="formRoleSelect"
            >
              <el-option
                v-for="item in roleOptions"
                :key="item.value"
                :label="item.label"
                :value="item.value"
              />
            </el-select>
          </el-form-item>
        </el-form>
      </div>
      <template #footer>
        <div class="user-modal-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button
            type="primary"
            :loading="submitLoading"
            @click="handleSubmit"
          >
            确定
          </el-button>
        </div>
      </template>
    </el-dialog>

    <!-- 重置密码对话框 -->
    <el-dialog
      v-model="resetPasswordVisible"
      title="重置密码"
      width="400px"
      id="resetPasswordDialog"
    >
      <div class="reset-password-content">
        <p>确定要重置该用户的密码吗？</p>
        <p class="warning-text">重置后密码将变为：123456</p>
      </div>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="resetPasswordVisible = false">取消</el-button>
          <el-button
            type="primary"
            :loading="resetPasswordLoading"
            @click="handleResetPasswordSubmit"
          >
            确定
          </el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import type { FormInstance, FormItemRule } from 'element-plus'
import { ElMessage, ElMessageBox } from 'element-plus'
import zhCn from 'element-plus/es/locale/lang/zh-cn'
import { Edit, Key, Delete, Plus, Search, RefreshRight, ArrowDown } from '@element-plus/icons-vue'
import type { UserInfo } from '@/types/user'
import { useUserStore } from '@/stores/user'
import {
  getUserList,
  addUser,
  updateUser,
  deleteUser,
  resetPassword,
  updateUserStatus
} from '@/api/user'

// 搜索表单
const searchForm = ref({
  username: '',
  phone: '',
  createTimeRange: null as [string, string] | null
})

// 角色选项
const roleOptions = [
  { label: '管理员', value: 1 },
  { label: '普通用户', value: 0 }
]

// 状态选项
const statusOptions = [
  { label: '正常', value: 1 },
  { label: '禁用', value: 0 }
]

// 表格数据
const tableData = ref<UserInfo[]>([])
const loading = ref(false)
// 延迟显示 loading，避免快速请求时页面闪烁（仅当请求超过 300ms 才显示遮罩）
const loadingDelayTimer = ref<ReturnType<typeof setTimeout> | null>(null)
const showLoadingMask = ref(false)
// 状态开关 loading（按用户 id）
const statusLoading = ref<Record<number, boolean>>({})

// 分页信息
const pagination = ref({
  current: 1,
  size: 10,
  total: 0
})

// 对话框相关
const dialogVisible = ref(false)
const dialogType = ref<'add' | 'edit'>('add')
const submitLoading = ref(false)
const formRef = ref<FormInstance>()

// 表单数据
const form = ref({
  id: undefined as number | undefined,
  username: '',
  password: '',
  realName: '',
  phone: '',
  email: '',
  role: 0,
  status: 1 as number
})

// 表单校验规则
const formRules = {
  username: [
    { required: true, message: '请输入用户名称', trigger: 'blur' },
    { min: 2, max: 32, message: '用户名称长度应在2-32个字符之间', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入用户密码', trigger: 'blur' },
    { min: 6, max: 20, message: '用户密码长度应在6-20个字符之间', trigger: 'blur' }
  ],
  realName: [
    { required: true, message: '请输入用户昵称', trigger: 'blur' },
    { min: 2, max: 20, message: '用户昵称长度应在2-20个字符之间', trigger: 'blur' }
  ],
  phone: [
    { required: true, message: '请输入手机号码', trigger: 'blur' },
    { pattern: /^1[3-9]\d{9}$/, message: '请输入正确的手机号码', trigger: 'blur' }
  ],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { pattern: /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/, message: '请输入正确的邮箱地址', trigger: 'blur' }
  ],
  role: [
    { required: true, message: '请选择角色', trigger: 'change' }
  ]
} as const satisfies Record<string, FormItemRule[]>

// 重置密码相关
const resetPasswordVisible = ref(false)
const resetPasswordLoading = ref(false)
const currentUserId = ref<number>()
const userStore = useUserStore()

// 表格多选
const selectedRows = ref<UserInfo[]>([])
const handleSelectionChange = (rows: UserInfo[]) => {
  selectedRows.value = rows
}

// 加载数据
const loadData = async () => {
  if (loadingDelayTimer.value) {
    clearTimeout(loadingDelayTimer.value)
    loadingDelayTimer.value = null
  }
  try {
    loading.value = true
    showLoadingMask.value = false
    loadingDelayTimer.value = setTimeout(() => {
      loadingDelayTimer.value = null
      showLoadingMask.value = true
    }, 300)

    const { createTimeRange, ...rest } = searchForm.value
    const params: import('@/types/user').UserQueryParams = {
      current: pagination.value.current,
      size: pagination.value.size,
      ...rest
    }
    if (createTimeRange && createTimeRange.length === 2) {
      params.createTimeStart = createTimeRange[0]
      params.createTimeEnd = createTimeRange[1]
    }

    const res = await getUserList(params)
    tableData.value = res.records
    pagination.value.total = res.total
  } catch (error) {
    console.error('加载数据失败:', error)
    ElMessage.error('加载数据失败')
  } finally {
    if (loadingDelayTimer.value) {
      clearTimeout(loadingDelayTimer.value)
      loadingDelayTimer.value = null
    }
    loading.value = false
    showLoadingMask.value = false
  }
}

// 处理搜索
const handleSearch = () => {
  pagination.value.current = 1
  loadData()
}

// 处理重置
const handleReset = () => {
  searchForm.value = {
    username: '',
    phone: '',
    createTimeRange: null
  }
  handleSearch()
}

// 刷新表格数据（保持当前分页与筛选）
const handleRefresh = () => {
  loadData()
}

// 创建时间格式化
const formatCreateTime = (createTime?: string) => {
  if (!createTime) return '--'
  try {
    const d = new Date(createTime)
    return d.toLocaleString('zh-CN', { year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false }).replace(/\//g, '-')
  } catch {
    return createTime
  }
}

// 更多操作下拉
const handleMoreCommand = (command: string, row: UserInfo) => {
  if (command === 'resetPassword') handleResetPassword(row)
}

// 批量删除
const handleBatchDelete = async () => {
  if (selectedRows.value.length === 0) {
    ElMessage.warning('请至少选择一条记录')
    return
  }
  try {
    await ElMessageBox.confirm(`确定要删除选中的 ${selectedRows.value.length} 条用户吗？`, '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    for (const row of selectedRows.value) {
      await deleteUser(row.id)
    }
    ElMessage.success('删除成功')
    loadData()
  } catch (e) {
    if (e !== 'cancel') {
      console.error(e)
      ElMessage.error('删除失败')
    }
  }
}

// 处理页码改变
const handleCurrentChange = (current: number) => {
  pagination.value.current = current
  loadData()
}

// 处理每页条数改变
const handleSizeChange = (size: number) => {
  pagination.value.size = size
  pagination.value.current = 1
  loadData()
}

// 处理添加
const handleAdd = () => {
  dialogType.value = 'add'
  form.value = {
    id: undefined,
    username: '',
    password: '',
    realName: '',
    phone: '',
    email: '',
    role: 0,
    status: 1
  }
  dialogVisible.value = true
}

// 处理编辑
const handleEdit = (row: UserInfo) => {
  dialogType.value = 'edit'
  form.value = {
    id: row.id,
    username: row.username,
    password: '',
    realName: row.realName || '',
    phone: row.phone || '',
    email: row.email || '',
    role: row.role,
    status: row.status ?? 1
  }
  dialogVisible.value = true
}

// 处理提交
const handleSubmit = async () => {
  if (!formRef.value) return

  try {
    await formRef.value.validate()
    submitLoading.value = true

    const payload = { ...form.value }
    if (dialogType.value === 'add') {
      payload.username = form.value.username || ''
      await addUser(payload)
      ElMessage.success('添加成功')
    } else {
      await updateUser(payload)
      ElMessage.success('更新成功')
    }

    dialogVisible.value = false
    loadData()
  } catch (error) {
    console.error('提交失败:', error)
  } finally {
    submitLoading.value = false
  }
}

// 处理重置密码
const handleResetPassword = (row: UserInfo) => {
  currentUserId.value = row.id
  resetPasswordVisible.value = true
}

// 处理重置密码提交
const handleResetPasswordSubmit = async () => {
  if (!currentUserId.value) return

  try {
    resetPasswordLoading.value = true
    await resetPassword(currentUserId.value)
    ElMessage.success('密码已重置为：123456')
    resetPasswordVisible.value = false
  } catch (error) {
    console.error('重置密码失败:', error)
  } finally {
    resetPasswordLoading.value = false
  }
}

// 状态开关变更（@change：先确认再请求，成功后刷新列表，开关由 row.status 驱动）
const onStatusChange = async (row: UserInfo, newVal: boolean) => {
  const action = newVal ? '启用' : '禁用'
  try {
    await ElMessageBox.confirm(`确定要${action}该用户吗？`, '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
  } catch {
    return
  }
  statusLoading.value[row.id] = true
  try {
    await updateUserStatus({ id: row.id, status: newVal ? 1 : 0 })
    ElMessage.success(`${action}成功`)
    await loadData()
  } catch (e) {
    console.error('操作失败:', e)
    ElMessage.error(`${action}失败`)
  } finally {
    statusLoading.value[row.id] = false
  }
}

// 处理删除
const handleDelete = async (row: UserInfo) => {
  if (userStore.userInfo && row.id === userStore.userInfo.id) {
    ElMessage.warning('不能删除自己的账号')
    return
  }
  if (row.role === 1) {
    ElMessage.warning('不能删除管理员账号')
    return
  }
  try {
    await ElMessageBox.confirm(
      '确定要删除该用户吗？',
      '提示',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    await deleteUser(row.id)
    ElMessage.success('删除成功')
    loadData()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除失败:', error)
      ElMessage.error('删除失败')
    }
  }
}

onMounted(() => {
  loadData()
})
</script>

<style lang="scss" scoped>
.user-management {
  padding: 0;
}

.search-content.search-content-standalone {
  @extend .card-common;
  padding: 16px 20px;
  margin-bottom: 16px;
  &:hover {
    box-shadow: 0 1px 4px rgba(0, 0, 0, 0.05);
  }
  .search-form {
    :deep(.el-form-item) { margin-bottom: 0; }
    :deep(.el-row) { row-gap: 12px; }
  }
  .search-input,
  .search-daterange { width: 100%; }
  .search-buttons :deep(.el-form-item__content) { display: flex; gap: 8px; flex-wrap: nowrap; justify-content: flex-start; padding-left: 15px; padding-right: 15px; }
  .search-button { display: inline-flex; align-items: center; gap: 4px; }
  .search-button.el-button--primary { width: 75px; }
  .search-button-reset {
    box-shadow: 0 1px 4px rgba(0, 0, 0, 0.12);
    transition: transform 0.2s ease, box-shadow 0.2s ease, background-color 0.2s ease, border-color 0.2s ease, color 0.2s ease;
  }
  .search-button-reset:hover {
    transform: translateY(-2px);
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
    background-color: #fff !important;
    border-color: #dcdfe6 !important;
    color: #606266 !important;
  }
  .search-button-reset:active {
    transform: translateY(0);
    box-shadow: 0 1px 4px rgba(0, 0, 0, 0.12);
  }
  :deep(.el-form-item__label) { padding-right: 8px; font-size: 14px; color: #606266; }
}

.status-cell {
  display: inline-flex;
  align-items: center;
  gap: 8px;
}
.status-text {
  font-size: 14px;
  color: var(--el-text-color-regular);
}

// 卡片通用
.card-common {
  border-radius: 8px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.05);
  background-color: #fff;
  margin-bottom: 16px;
  overflow: hidden;
  transition: all 0.3s;
  border: 1px solid #e4e7ed;
}

.data-card {
  @extend .card-common;
  padding: 0;
  display: flex;
  flex-direction: column;
  box-shadow: none !important;
  filter: none !important;
  border-radius: 8px;
  overflow: hidden;
  &:hover {
    box-shadow: none !important;
    filter: none !important;
  }
  .ele-toolbar.table-toolbar {
    box-shadow: none !important;
  }
  .ele-toolbar.is-plain.table-toolbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 12px 24px 12px 20px;
    background: #fff;
    border-radius: 8px 8px 0 0;
    .toolbar-left { display: flex; gap: 8px; align-items: center; }
    .toolbar-btn { display: inline-flex; align-items: center; gap: 4px; }
    .toolbar-right { display: flex; align-items: center; }
    .toolbar-refresh-btn { 
      display: inline-flex; 
      align-items: center; 
      justify-content: center;
      padding: 6px;
      min-width: auto;
      width: auto;
      color: #000 !important;
      border: none !important;
      background: transparent !important;
      box-shadow: none !important;
      transition: transform 0.2s ease, color 0.2s ease;
      &:hover {
        color: #00b894 !important;
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
        transform: translateY(-2px);
      }
      &:active {
        transform: translateY(0);
      }
      &:focus {
        color: #000 !important;
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
      }
      :deep(.el-icon) {
        font-size: 18px;
        width: 18px;
        height: 18px;
        color: inherit;
      }
      &:hover :deep(.el-icon) {
        color: #00b894;
      }
    }
  }
  .ele-pro-table-block {
    padding: 0 24px 16px 20px;
    background: #fff;
    box-shadow: none !important;
    filter: none !important;
    border-radius: 0 0 8px 8px;
    overflow: hidden;
  }
  .ele-pro-table-block .data-table.ele-pro-table-view {
    margin: 0;
    box-shadow: none !important;
    filter: none !important;
  }
  .data-table.ele-pro-table-view {
    box-shadow: none !important;
    filter: none !important;
    border-bottom-left-radius: 8px !important;
    border-bottom-right-radius: 8px !important;
    :deep(.el-table__inner-wrapper),
    :deep(.el-table),
    :deep(.el-table__body-wrapper) {
      border-bottom-left-radius: 8px !important;
      border-bottom-right-radius: 8px !important;
    }
    /* 参考 ele-pro-table：仅保留无边框、无阴影，表头与行悬停 */
    :deep(.el-table__inner-wrapper),
    :deep(.el-table),
    :deep(.el-table__body-wrapper),
    :deep(.el-scrollbar__wrap) {
      box-shadow: none !important;
    }
    :deep(.el-table__inner-wrapper::before) {
      display: none !important;
      content: none !important;
    }
    :deep(.el-table__header-wrapper) {
      thead th {
        background-color: #fafafa;
        color: #606266;
        font-weight: 500;
        padding: 10px 0;
      }
    }
    :deep(.el-table__body-wrapper) .el-table__row:hover > td {
      background-color: #f5f7fa !important;
    }
    :deep(.el-table) {
      --el-table-border-color: transparent;
      --el-table-header-bg-color: #fafafa;
    }
    :deep(.el-table td.el-table__cell),
    :deep(.el-table th.el-table__cell) {
      border-bottom: 1px solid var(--el-border-color-lighter, #ebeef5);
    }
    :deep(.el-table__header-wrapper th.el-table__cell) {
      border-bottom-width: 1px;
    }
    :deep(.el-table__body-wrapper tr.el-table__row:last-child td.el-table__cell) {
      border-bottom: 1px solid var(--el-border-color-lighter, #ebeef5);
      border-bottom-width: 1px !important;
    }
    :deep(.el-table__body-wrapper),
    :deep(.el-table__inner-wrapper) {
      border-bottom: none !important;
    }
  }
  }

.action-column {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 8px;
  flex-wrap: nowrap;
  white-space: nowrap;
  :deep(.el-dropdown) {
    flex-shrink: 0;
  }
  .action-divider {
    color: var(--el-border-color);
    font-size: 12px;
    user-select: none;
    padding: 0 4px;
    flex-shrink: 0;
  }
  .action-link {
    padding: 2px 0;
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    transition: all 0.2s ease !important;
    display: inline-flex;
    align-items: center;
    gap: 2px;
    white-space: nowrap;
    flex-shrink: 0;
    .el-icon { margin-right: 2px; font-size: 14px !important; }
    /* 编辑：主色蓝 */
    &.el-button--primary {
      color: #409eff !important;
      &:hover { background: rgba(64, 158, 255, 0.1) !important; color: #409eff !important; border-radius: 4px !important; padding: 2px 8px !important; }
    }
    /* 重置密码：橙色 */
    &.el-button--warning {
      color: #e6a23c !important;
      &:hover { background: rgba(230, 162, 60, 0.1) !important; color: #e6a23c !important; border-radius: 4px !important; padding: 2px 8px !important; }
    }
    /* 启用：绿色 */
    &.el-button--success {
      color: #67c23a !important;
      &:hover { background: rgba(103, 194, 58, 0.1) !important; color: #67c23a !important; border-radius: 4px !important; padding: 2px 8px !important; }
    }
    /* 禁用/删除：红色 */
    &.el-button--danger {
      color: #f56c6c !important;
      &:hover { background: rgba(245, 108, 108, 0.1) !important; color: #f56c6c !important; border-radius: 4px !important; padding: 2px 8px !important; }
    }
    &.more-btn { color: #606266 !important; padding-left: 4px; .el-icon--right { margin-left: 2px; } }
  }
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

.reset-password-content {
  text-align: center;
  padding: 20px 0;
}

.warning-text {
  color: #E6A23C;
  font-weight: bold;
  margin-top: 10px;
}
</style>

<style>
.role-select-dropdown {
  min-width: 140px !important;
}

.status-select-dropdown {
  min-width: 140px !important;
}

/* 用户表单对话框：参考 ele-modal 结构（header / body / footer） */
.user-management .user-form-dialog.el-dialog {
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
</style> 