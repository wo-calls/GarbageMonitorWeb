<template>
  <div class="camera">
    <!-- 搜索区（与用户管理一致：独立卡片、右对齐标签） -->
    <div class="search-content search-content-standalone">
      <el-form :model="queryParams" label-position="right" label-width="80px" class="search-form ele-form-label-right" id="searchForm">
        <el-row :gutter="8">
          <el-col :xs="24" :sm="24" :md="12" :lg="6">
            <el-form-item label="设备名称">
              <el-input
                v-model="queryParams.name"
                placeholder="请输入"
                clearable
                class="search-input"
                @keyup.enter="handleQuery"
              />
            </el-form-item>
          </el-col>
          <el-col :xs="24" :sm="24" :md="12" :lg="6">
            <el-form-item label="安装位置">
              <el-input
                v-model="queryParams.location"
                placeholder="请输入"
                clearable
                class="search-input"
                @keyup.enter="handleQuery"
              />
            </el-form-item>
          </el-col>
          <el-col :xs="24" :sm="24" :md="12" :lg="6">
            <el-form-item label="设备状态">
              <el-select v-model="queryParams.status" placeholder="请选择" clearable class="search-select status-select">
                <el-option
                  v-for="s in [0, 1]"
                  :key="s"
                  :label="formatDeviceStatus(s)"
                  :value="s"
                >
                  <el-tag :type="getStatusType(s)" size="small" effect="light">
                    {{ formatDeviceStatus(s) }}
                  </el-tag>
                </el-option>
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :xs="24" :sm="24" :md="6" :lg="4">
            <el-form-item class="search-buttons" label-width="0">
              <el-button type="primary" @click="handleQuery" class="search-button">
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

    <!-- 数据卡片：工具栏 + 表格 + 分页（与用户管理一致） -->
    <div class="data-card">
      <div class="ele-toolbar is-plain table-toolbar">
        <div class="toolbar-left">
          <el-button type="primary" @click="handleCreate" class="toolbar-btn">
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
          :data="list"
          style="width: 100%"
          class="data-table ele-pro-table-view"
          :header-cell-style="{ background: '#fafafa', color: '#606266', fontWeight: '500', textAlign: 'center' }"
          @selection-change="handleSelectionChange"
        >
          <el-table-column type="selection" width="48" align="center" />
          <el-table-column type="index" label="" width="60" align="center" />
          <el-table-column prop="name" label="设备名称" min-width="120" align="center" show-overflow-tooltip />
          <el-table-column prop="location" label="安装位置" min-width="120" align="center" show-overflow-tooltip />
          <el-table-column label="视频源" min-width="200" align="center" show-overflow-tooltip>
            <template #default="{ row }">
              <template v-if="row.isSimulated">
                {{ row.simulatedVideoPath || '使用服务默认' }}
              </template>
              <template v-else>
                {{ row.rtspUrl || '—' }}
              </template>
            </template>
          </el-table-column>
          <el-table-column label="类型" width="80" align="center">
            <template #default="{ row }">
              <el-tag v-if="row.isSimulated" type="info" size="small">模拟</el-tag>
              <el-tag v-else type="primary" size="small">真实</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="status" label="状态" width="100" align="center">
            <template #default="{ row }">
              <div v-if="checkingCameraIds.has(row.id)" class="checking-status">
                <el-icon class="is-loading"><Loading /></el-icon>
                <span>检测中...</span>
              </div>
              <el-tag v-else :type="getStatusType(row.status)" size="small">
                {{ formatDeviceStatus(row.status) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column v-if="userStore.isAdmin()" prop="userRealName" label="创建者" width="120" align="center">
            <template #default="{ row }">
              <span>{{ row.userRealName || row.userName || '未知' }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="createTime" label="创建时间" width="180" align="center">
            <template #default="{ row }">
              {{ formatDateTime(row.createTime) }}
            </template>
          </el-table-column>
          <el-table-column label="操作" width="200" align="center">
            <template #default="{ row }">
              <div class="action-column">
                <el-button type="primary" link @click="handleUpdate(row)" class="action-link">
                  <el-icon><Edit /></el-icon>
                  修改
                </el-button>
                <span class="action-divider">|</span>
                <el-button type="danger" link @click="handleDelete(row)" class="action-link">
                  <el-icon><Delete /></el-icon>
                  删除
                </el-button>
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

    <!-- 新增/编辑对话框（与 user-form-dialog 同款样式） -->
    <el-dialog
      v-model="dialogVisible"
      class="user-form-dialog camera-device-form-dialog"
      width="560px"
      @close="resetForm"
    >
      <template #header>
        <div class="user-modal-header">
          {{ dialogType === 'create' ? '新增监控设备' : '编辑监控设备' }}
        </div>
      </template>
      <div class="user-modal-body is-form">
        <el-form ref="formRef" :model="form" :rules="rules" label-width="80px">
          <el-form-item label="设备名称" prop="name">
            <el-input v-model="form.name" placeholder="请输入设备名称" />
          </el-form-item>
          <el-form-item label="安装位置" prop="location">
            <el-input v-model="form.location" placeholder="请输入安装位置" />
          </el-form-item>
          <el-form-item label="地理位置" prop="location">
            <div class="location-selector">
              <el-input 
                v-model="locationDisplay" 
                placeholder="请在地图上选择位置" 
                readonly 
                class="location-input-trigger"
                @click="mapPopupVisible = true"
              />
              <el-dialog
                v-model="mapPopupVisible"
                width="640px"
                class="user-form-dialog map-popup-dialog"
                destroy-on-close
                @closed="onMapPopupClosed"
              >
                <template #header>
                  <div class="user-modal-header">选择地理位置</div>
                </template>
                <div class="user-modal-body is-form">
                  <div class="map-popup-body">
                    <MapSelector v-if="mapPopupVisible" v-model="selectedLocation" />
                  </div>
                </div>
                <template #footer>
                  <div class="user-modal-footer">
                    <el-button @click="mapPopupVisible = false">取消</el-button>
                    <el-button type="primary" @click="mapPopupVisible = false">确定</el-button>
                  </div>
                </template>
              </el-dialog>
            </div>
          </el-form-item>
          <el-form-item v-if="dialogType === 'update'" label="设备状态" prop="status">
            <el-radio-group v-model="form.status">
              <el-radio
                v-for="status in [1, 0]"
                :key="status"
                :value="status"
              >
                {{ formatDeviceStatus(status) }}
              </el-radio>
            </el-radio-group>
          </el-form-item>
          <el-form-item label="设备类型" prop="isSimulated">
            <el-radio-group v-model="form.isSimulated">
              <el-radio :value="true">模拟</el-radio>
              <el-radio :value="false">真实</el-radio>
            </el-radio-group>
          </el-form-item>
          <el-form-item label="视频源" :prop="form.isSimulated ? 'simulatedVideoPath' : 'rtspUrl'">
            <el-input
              v-if="form.isSimulated"
              v-model="form.simulatedVideoPath"
              placeholder="请输入视频文件路径"
              clearable
              class="path-input-full"
            />
            <el-input
              v-else
              v-model="form.rtspUrl"
              placeholder="请输入RTSP地址"
              clearable
            />
          </el-form-item>
        </el-form>
      </div>
      <template #footer>
        <div class="user-modal-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" :loading="submitLoading" @click="submitForm">确定</el-button>
        </div>
      </template>
    </el-dialog>


  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, onBeforeUnmount, watch, computed } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import zhCn from 'element-plus/es/locale/lang/zh-cn'
import { Edit, Delete, Plus, Refresh, Search, RefreshRight } from '@element-plus/icons-vue'
import type { FormInstance, FormRules } from 'element-plus'
import type { Camera, MapPoint } from '@/types/camera'
import { getCameraList, createCamera, updateCamera, deleteCamera, updateCameraStatus } from '@/api/camera'
import { formatDateTime } from '@/utils/format'
import { validateRTSP, validateIP } from '@/utils/validate'
import MapSelector from '@/components/MapSelector/index.vue'
import wsClient from '@/utils/websocket'
import type { WebSocketMessage } from '@/utils/websocket'
import { useUserStore } from '@/stores/user'

// 用户store
const userStore = useUserStore()

// 路由
const route = useRoute()

// 设备状态格式化
const formatDeviceStatus = (status: number): string => {
  const statusMap: Record<number, string> = {
    0: '离线',
    1: '在线',
  }
  return statusMap[status] || '未知'
}

// 查询参数（不含分页，分页单独用 pagination）
const queryParams = reactive({
  name: undefined as string | undefined,
  location: undefined as string | undefined,
  ipAddress: undefined as string | undefined,
  status: undefined as number | undefined,
})

// 分页信息（与用户管理一致）
const pagination = ref({
  current: 1,
  size: 10,
  total: 0
})

// 数据列表
const list = ref<Camera[]>([])
const loading = ref(false)
const loadingDelayTimer = ref<ReturnType<typeof setTimeout> | null>(null)
const showLoadingMask = ref(false)
const checkingStatus = ref(false)
const checkingCameraIds = ref<Set<number>>(new Set())
const selectedRows = ref<Camera[]>([])

// 自动更新状态的定时器
let statusUpdateTimer: number | null = null

// 获取数据列表（与用户管理一致：延迟 300ms 显示 loading）
const handleSelectionChange = (rows: Camera[]) => {
  selectedRows.value = rows
}
const getList = async () => {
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

    const res = await getCameraList(
      { ...queryParams, current: pagination.value.current, size: pagination.value.size },
      { silent: true }
    )
    list.value = res?.records ?? []
    pagination.value.total = res?.total ?? 0
    if (list.value.length > 0) {
      checkAllCamerasStatus()
    }
  } catch (_) {
    list.value = []
    pagination.value.total = 0
  } finally {
    if (loadingDelayTimer.value) {
      clearTimeout(loadingDelayTimer.value)
      loadingDelayTimer.value = null
    }
    loading.value = false
    showLoadingMask.value = false
  }
}

// 查询
const handleQuery = () => {
  pagination.value.current = 1
  getList()
}

// 重置
const handleReset = () => {
  Object.assign(queryParams, {
    name: undefined,
    location: undefined,
    ipAddress: undefined,
    status: undefined,
  })
  pagination.value.current = 1
  getList()
}

// 刷新表格数据（保持当前分页与筛选）
const handleRefresh = () => {
  getList()
}

// 分页：页码变化
const handleCurrentChange = (current: number) => {
  pagination.value.current = current
  getList()
}

// 分页：每页条数变化
const handleSizeChange = (size: number) => {
  pagination.value.size = size
  pagination.value.current = 1
  getList()
}

// 获取状态类型
const getStatusType = (status: number): 'success' | 'warning' | 'info' | 'danger' | 'primary' => {
  const types = ['danger', 'success', 'warning'] as const
  return types[status] as 'success' | 'warning' | 'info' | 'danger' | 'primary'
}

// 表单
const formRef = ref<FormInstance>()
const dialogVisible = ref(false)
const dialogType = ref<'create' | 'update'>('create')
const submitLoading = ref(false)



const form = reactive({
  id: 0,
  name: '',
  location: '',
  ipAddress: '',
  rtspUrl: '',
  isSimulated: false,
  simulatedVideoPath: '',
  status: 1,
  faultType: '',
  longitude: undefined as number | undefined,
  latitude: undefined as number | undefined,
})

// 地图选择器相关
const selectedLocation = ref<MapPoint>()
const mapPopupVisible = ref(false)
const locationDisplay = computed(() => {
  if (selectedLocation.value) {
    return `${selectedLocation.value.longitude.toFixed(6)}, ${selectedLocation.value.latitude.toFixed(6)}`
  }
  return ''
})
const onMapPopupClosed = () => {
  // 弹窗关闭后无需额外处理，selectedLocation 已绑定
}

const rules: FormRules = {
  name: [{ required: true, message: '请输入设备名称', trigger: 'blur' }],
  location: [{ required: true, message: '请输入安装位置', trigger: 'blur' }],
  ipAddress: [
    { required: true, message: '请输入IP地址', trigger: 'blur' },
    { 
      validator: (rule: any, value: string, callback: any) => {
        if (!validateIP(value)) {
          callback(new Error('请输入正确的IP地址'))
        } else {
          callback()
        }
      }, 
      trigger: 'blur' 
    },
  ],
  rtspUrl: [
    { 
      validator: (_rule: any, value: string, callback: any) => {
        if (form.isSimulated) return callback()
        if (!value || !value.trim()) return callback(new Error('请输入RTSP地址'))
        if (!validateRTSP(value)) return callback(new Error('请输入正确的RTSP地址'))
        callback()
      }, 
      trigger: 'blur' 
    },
  ],
  faultType: [
    { 
      required: true, 
      message: '请选择故障类型', 
      trigger: 'change',
      validator: (rule: any, value: string, callback: any) => {
        if (form.status === 2 && !value) {
          callback(new Error('请选择故障类型'))
        } else {
          callback()
        }
      }
    }
  ],
}

// 监听状态变化，当状态不为故障时，清空故障类型
watch(() => form.status, (newStatus: number) => {
  if (newStatus !== 2) {
    form.faultType = ''
  } else if (!form.faultType) {
    // 当状态变为故障，但没有设置故障类型时，默认设置为其他故障
    form.faultType = 'other'
  }
}, { immediate: true })

// 新增
const handleCreate = () => {
  dialogType.value = 'create'
  dialogVisible.value = true
}

// 编辑
const handleUpdate = (row: Camera) => {
  dialogType.value = 'update'
  Object.assign(form, {
    ...row,
    isSimulated: !!row.isSimulated,
  })
  
  // 设置地图选择器的值
  if (row.longitude && row.latitude) {
    selectedLocation.value = {
      longitude: row.longitude,
      latitude: row.latitude
    }
  } else {
    selectedLocation.value = undefined
  }
  
  dialogVisible.value = true
}

// 删除
const handleDelete = (row: Camera) => {
  ElMessageBox.confirm('确认删除该摄像头？删除后无法恢复！', '警告', {
    type: 'warning',
  })
    .then(async () => {
      await deleteCamera(row.id)
      ElMessage.success('删除成功')
      getList()
    })
    .catch(() => {})
}

// 批量删除
const handleBatchDelete = () => {
  if (selectedRows.value.length === 0) return
  ElMessageBox.confirm(
    `确认删除选中的 ${selectedRows.value.length} 个监控设备？删除后无法恢复！`,
    '警告',
    { type: 'warning' }
  )
    .then(async () => {
      for (const row of selectedRows.value) {
        await deleteCamera(row.id)
      }
      ElMessage.success('删除成功')
      selectedRows.value = []
      getList()
    })
    .catch(() => {})
}

// 重置表单
const resetForm = () => {
  if (formRef.value) {
    formRef.value.resetFields()
  }
  Object.assign(form, {
    id: 0,
    name: '',
    location: '',
    ipAddress: '',
    rtspUrl: '',
    isSimulated: false,
    simulatedVideoPath: '',
    status: 1,
    faultType: '',
    longitude: undefined,
    latitude: undefined,
  })
  // 重置地图选择器
  selectedLocation.value = undefined
}

// 提交表单
const submitForm = async () => {
  if (!formRef.value) return
  await formRef.value.validate()
  submitLoading.value = true
  try {
    // 确保在非故障状态下清空故障类型
    if (form.status !== 2) {
      form.faultType = ''
    }
    
    // 处理经纬度数据
    if (selectedLocation.value) {
      form.longitude = selectedLocation.value.longitude
      form.latitude = selectedLocation.value.latitude
    }
    
    if (dialogType.value === 'create') {
      await createCamera(form)
      ElMessage.success('新增成功')
    } else {
      await updateCamera(form)
      ElMessage.success('更新成功')
    }
    dialogVisible.value = false
    getList()
  } catch (error) {
    console.error(error)
  } finally {
    submitLoading.value = false
  }
}

// 检查所有摄像头状态
const checkAllCamerasStatus = async () => {
  if (loading.value || checkingStatus.value) return // 如果正在加载中或检测中，直接返回
  
  // 设置检测中状态
  checkingStatus.value = true
  
  try {
    // 记录正在检测的摄像头ID
    checkingCameraIds.value.clear()
    list.value.forEach((camera: Camera) => {
      if (!camera.isSimulated) checkingCameraIds.value.add(camera.id)
    })
    
    // 发送检测请求，仅真实设备（模拟摄像头保持在线无需检测）
    list.value.forEach((camera: Camera) => {
      if (camera.isSimulated) return
      wsClient.send({
          type: 'check_camera',
          data: {
            cameraId: camera.id,
            rtspUrl: camera.rtspUrl
          }
        })
    })
    
    // 设置超时处理，如果30秒内没有收到所有响应，也结束检测中状态
    setTimeout(() => {
      if (checkingStatus.value) {
        checkingStatus.value = false
        checkingCameraIds.value.clear()
        console.log('检测状态超时结束')
      }
    }, 30000)
  } catch (error) {
    console.error('检查摄像头状态失败:', error)
    // 出错时也结束检测中状态
    checkingStatus.value = false
    checkingCameraIds.value.clear()
  }
}

// 记录最近处理的状态更新，避免重复显示消息
const lastProcessedStatus = ref<Map<number, { status: number, timestamp: number }>>(new Map())

// 防止重复处理的状态更新
const processingStatusUpdates = ref<Set<number>>(new Set())

// 处理WebSocket消息
const handleWebSocketMessage = async (message: WebSocketMessage) => {
  const { type, data } = message

  if (type === 'camera_status') {
    // 防止重复处理同一个摄像头的状态更新
    if (processingStatusUpdates.value.has(data.cameraId)) {
      return
    }
    
    // 更新摄像头状态
    const targetCamera = list.value.find((c: Camera) => c.id === data.cameraId)
    if (targetCamera) {
      const oldStatus = targetCamera.status
      const newStatus = data.status || 0
      
      // 将此摄像头从检测中状态移除
      checkingCameraIds.value.delete(data.cameraId)
      
      // 检查是否所有摄像头都已完成检测
      if (checkingCameraIds.value.size === 0) {
        checkingStatus.value = false
      }
      
      // 只在状态真正发生变化时才更新数据库和显示消息
      if (oldStatus !== newStatus) {
        const now = Date.now()
        const lastProcessed = lastProcessedStatus.value.get(data.cameraId)
        
        // 检查是否在最近5秒内已经处理过相同状态的变化
        if (!lastProcessed || 
            lastProcessed.status !== newStatus || 
            now - lastProcessed.timestamp > 5000) {
          
          // 标记正在处理
          processingStatusUpdates.value.add(data.cameraId)
          
          try {
            // 记录这次处理
            lastProcessedStatus.value.set(data.cameraId, {
              status: newStatus,
              timestamp: now
            })
            
            targetCamera.status = newStatus
            
            // 更新数据库中的状态
            await updateCameraStatus(targetCamera.id, newStatus)
            
            const statusText = newStatus === 1 ? '在线' : '离线'
            const messageType = newStatus === 1 ? 'success' : 'warning'
            
            ElMessage({
              type: messageType,
              message: '摄像头 ' + targetCamera.name + ' ' + statusText
            })
          } catch (error) {
            console.error('更新摄像头状态失败:', error)
            // 如果更新失败，回滚内存中的状态
            targetCamera.status = oldStatus
            ElMessage.error('更新摄像头状态失败')
          } finally {
            // 移除处理标记
            processingStatusUpdates.value.delete(data.cameraId)
          }
        }
      }
    }
  }
}

// 启动自动更新
const startAutoUpdate = () => {
  // 设置定时器，每60秒检查一次
  statusUpdateTimer = window.setInterval(() => {
    if (list.value.length > 0) {
      checkAllCamerasStatus()
    }
  }, 60000)
}

// 停止自动更新
const stopAutoUpdate = () => {
  if (statusUpdateTimer) {
    clearInterval(statusUpdateTimer)
    statusUpdateTimer = null
  }
}

// 搜索并定位摄像头
const searchAndLocateCamera = (cameraId: number) => {
  const camera = list.value.find(c => c.id === cameraId)
  if (camera) {
    // 在搜索框中填入摄像头名称
    queryParams.name = camera.name
    // 执行搜索
    handleQuery()
    // 显示提示信息
    ElMessage.success(`已定位到摄像头：${camera.name}`)
  } else {
    // 如果列表中还没有数据，等待数据加载完成后再搜索
    const checkAndSearch = () => {
      const camera = list.value.find(c => c.id === cameraId)
      if (camera) {
        queryParams.name = camera.name
        handleQuery()
        ElMessage.success(`已定位到摄像头：${camera.name}`)
      } else if (!loading.value) {
        // 如果数据已加载完成但没找到摄像头，显示错误信息
        ElMessage.error('未找到指定的摄像头')
      }
    }
    
    // 如果正在加载，等待加载完成
    if (loading.value) {
      const unwatch = watch(() => loading.value, (newLoading) => {
        if (!newLoading) {
          checkAndSearch()
          unwatch()
        }
      })
    } else {
      checkAndSearch()
    }
  }
}

onMounted(() => {
  getList()
  // 添加WebSocket消息处理器
  wsClient.addMessageHandler(handleWebSocketMessage)
  // 连接WebSocket
  wsClient.connect()
  // 启动自动更新
  startAutoUpdate()
  
  // 检查URL参数，如果有cameraId则搜索并定位摄像头
  const cameraId = route.query.cameraId
  if (cameraId) {
    searchAndLocateCamera(Number(cameraId))
  }
})

onBeforeUnmount(() => {
  // 停止自动更新
  stopAutoUpdate()
  // 移除WebSocket消息处理器
  wsClient.removeMessageHandler(handleWebSocketMessage)
  // 关闭WebSocket连接
  wsClient.close()
  // 清理状态更新记录
  lastProcessedStatus.value.clear()
  // 清理处理中的状态更新
  processingStatusUpdates.value.clear()
})
</script>

<style lang="scss" scoped>
.camera {
  padding: 0;
}

// 与用户管理一致的搜索区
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
  .search-select.status-select { width: 100%; }
  .search-buttons :deep(.el-form-item__content) { display: flex; gap: 8px; flex-wrap: nowrap; justify-content: flex-start; padding-left: 15px; padding-right: 15px; }
  .search-button { display: inline-flex; align-items: center; gap: 4px; }
  .search-button.el-button--primary {
    width: 75px;
    border: 1px solid var(--el-color-primary-light-3);
  }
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
  :deep(.el-form-item__label) { padding-right: 8px; font-size: 14px; color: #606266; text-align: left; }
}

// 卡片通用（与用户管理一致）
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
      &:active { transform: translateY(0); }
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
      &:hover :deep(.el-icon) { color: #00b894; }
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

// 操作列（与用户管理一致）
.action-column {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 8px;
  flex-wrap: nowrap;
  white-space: nowrap;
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
    &.el-button--primary {
      color: #409eff !important;
      &:hover { background: rgba(64, 158, 255, 0.1) !important; color: #409eff !important; border-radius: 4px !important; padding: 2px 8px !important; }
    }
    &.el-button--danger {
      color: #f56c6c !important;
      &:hover { background: rgba(245, 108, 108, 0.1) !important; color: #f56c6c !important; border-radius: 4px !important; padding: 2px 8px !important; }
    }
  }
}

.checking-status {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 5px;
  color: var(--el-color-primary);
  .el-icon { animation: rotating 2s linear infinite; }
}

@keyframes rotating {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.location-selector {
  width: 100%;
}

.location-input-trigger {
  width: 100%;
  cursor: pointer;
}
.location-input-trigger :deep(.el-input__wrapper) {
  cursor: pointer;
}

/* 地图弹窗内地图区域高度（内容在 user-modal-body.is-form 内） */
.map-popup-dialog .user-modal-body.is-form {
  padding: 16px 24px;
}
.map-popup-body {
  min-height: 350px;
}
.map-popup-body :deep(.map-selector) {
  width: 555px;
}
.map-popup-body :deep(.map-container) {
  height: 350px;
}

/* 页面内默认输入框宽度（搜索区等），弹窗内由上方 .user-form-dialog 规则覆盖 */
.el-input {
  width: 200px;
}

.path-input-full {
  width: 100%;
}

/* 新增/编辑对话框：与用户管理 user-form-dialog 同款样式（弹窗 teleport 到 body，需全局选择器） */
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
  /* 弹窗内所有输入框与 path-input-full 同宽（100%） */
  .user-modal-body.is-form .el-form .el-input {
    width: 100%;
  }
  .user-modal-body.is-form .location-input-trigger {
    width: 100%;
  }
}

/* 监控设备弹窗：表单 body 与用户管理一致（居中布局） */
.camera-device-form-dialog .user-modal-body.is-form {
  display: flex;
  justify-content: center;
  align-items: center;
}
.camera-device-form-dialog .user-modal-body.is-form .el-form {
  width: 100%;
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