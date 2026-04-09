<template>
  <div class="detection-record-container">
    <!-- 搜索区（与用户管理一致：独立卡片、右对齐标签） -->
    <div class="search-content search-content-standalone">
      <el-form :model="queryParams" label-position="right" label-width="80px" class="search-form ele-form-label-right" id="searchForm">
        <el-row :gutter="8">
          <el-col :xs="24" :sm="24" :md="12" :lg="6">
            <el-form-item label="设备名称">
              <el-select v-model="queryParams.cameraId" clearable placeholder="请选择" class="search-select">
                <el-option
                  v-for="camera in cameras"
                  :key="camera.id"
                  :label="camera.name"
                  :value="camera.id"
                />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :xs="24" :sm="24" :md="12" :lg="6">
            <el-form-item label="处理状态">
              <el-select v-model="queryParams.processed" clearable placeholder="请选择" class="search-select">
                <el-option :value="0" label="未处理">
                  <el-tag type="warning" size="small">未处理</el-tag>
                </el-option>
                <el-option :value="1" label="已处理">
                  <el-tag type="success" size="small">已处理</el-tag>
                </el-option>
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :xs="24" :sm="24" :md="18" :lg="8">
            <el-form-item label="检测时间">
              <el-date-picker
                v-model="dateRange"
                type="datetimerange"
                range-separator="至"
                start-placeholder="开始时间"
                end-placeholder="结束时间"
                format="YYYY-MM-DD HH:mm:ss"
                value-format="YYYY-MM-DD"
                class="search-daterange"
              />
            </el-form-item>
          </el-col>
          <el-col :xs="24" :sm="24" :md="6" :lg="4">
            <el-form-item class="search-buttons" label-width="0">
              <el-button type="primary" @click="searchRecords" class="search-button">
                <el-icon><Search /></el-icon>
                搜索
              </el-button>
              <el-button @click="resetSearch" class="search-button search-button-reset">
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
          <el-popconfirm
            title="确定要清空所有检测记录吗？此操作不可恢复！"
            confirm-button-text="确定"
            cancel-button-text="取消"
            @confirm="handleClearAll"
          >
            <template #reference>
              <el-button type="danger" class="toolbar-btn">
                <el-icon><Delete /></el-icon>
                清空所有记录
              </el-button>
            </template>
          </el-popconfirm>
          <el-button type="danger" @click="handleBatchDelete" :disabled="selectedRecords.length === 0" class="toolbar-btn">
            <el-icon><Delete /></el-icon>
            批量删除
          </el-button>
        </div>
        <div class="toolbar-right">
          <el-button link @click="refreshRecords" class="toolbar-refresh-btn" title="刷新数据">
            <el-icon><RefreshRight /></el-icon>
          </el-button>
        </div>
      </div>

      <div class="ele-pro-table-block">
        <div v-if="records.length === 0 && !loading" class="empty-data">
          <el-empty description="暂无检测记录" :image-size="120">
            <template #image>
              <el-icon class="empty-icon"><PictureFilled /></el-icon>
            </template>
          </el-empty>
        </div>

        <el-table
          v-else
          :data="records"
          v-loading="loading"
          style="width: 100%"
          @selection-change="handleSelectionChange"
          class="data-table ele-pro-table-view"
          :header-cell-style="{ background: '#fafafa', color: '#606266', fontWeight: '500', textAlign: 'center' }"
          row-key="id"
        >
          <el-table-column type="selection" width="48" align="center" />
          <el-table-column type="index" width="60" label="序号" align="center" />
          <el-table-column prop="cameraName" label="摄像头" min-width="120" align="center" show-overflow-tooltip>
            <template #default="{ row }">
              {{ row.cameraName }}
            </template>
          </el-table-column>
          <el-table-column label="检测时间" min-width="160" align="center" sortable>
            <template #default="{ row }">
              <span class="time-cell">{{ formatDateTime(row.detectionTime) }}</span>
            </template>
          </el-table-column>
          <el-table-column label="检测图像" min-width="180" align="center">
            <template #default="{ row }">
              <div class="image-cell">
                <el-image
                  :src="row.imageUrl"
                  :preview-src-list="[row.imageUrl]"
                  fit="cover"
                  class="table-image"
                  :initial-index="0"
                  :preview-teleported="true"
                  :z-index="9999"
                >
                  <template #error>
                    <div class="image-error">
                      <el-icon><PictureRounded /></el-icon>
                      <span>加载失败</span>
                    </div>
                  </template>
                </el-image>
              </div>
            </template>
          </el-table-column>
          <el-table-column label="检测数量" width="100" align="center">
            <template #default="{ row }">
              <span class="detection-count-cell">
                {{ getDetectionSummary(row) ? `${getDetectionSummary(row)?.garbage_count ?? 0}个垃圾` : '-' }}
              </span>
            </template>
          </el-table-column>
          <el-table-column label="状态" width="110" align="center">
            <template #default="{ row }">
              <el-tag :type="row.processed === 0 ? 'warning' : 'success'" size="small" effect="light">
                {{ row.processed === 0 ? '未处理' : '已处理' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="200" align="center">
            <template #default="{ row }">
              <div class="action-column">
                <el-button type="primary" link @click="viewDetail(row)" class="action-link">
                  <el-icon><View /></el-icon>
                  查看
                </el-button>
                <span class="action-divider">|</span>
                <el-button
                  v-if="row.processed === 0"
                  type="success"
                  link
                  @click="handleProcess(row)"
                  class="action-link"
                >
                  <el-icon><Edit /></el-icon>
                  处理
                </el-button>
                <template v-if="row.processed === 0">
                  <span class="action-divider">|</span>
                </template>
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
              v-model:current-page="queryParams.current"
              v-model:page-size="queryParams.size"
              :page-sizes="[10, 20, 50, 100]"
              layout="total, sizes, prev, pager, next, jumper"
              :total="total"
              @size-change="handleSizeChange"
              @current-change="handleCurrentChange"
              background
              class="custom-pagination"
            />
          </el-config-provider>
        </div>
      </div>
    </div>
    
    <!-- 详情对话框 -->
    <el-dialog v-model="detailDialogVisible" title="检测记录详情" width="85%" top="3vh" destroy-on-close class="detail-dialog">
      <div v-if="currentRecord" class="record-detail">
        <!-- 基本信息（顶部全宽） -->
        <div class="info-card">
          <div class="section-header">
            <el-icon><InfoFilled /></el-icon>
            <h3>基本信息</h3>
          </div>
          <div class="info-content">
            <el-descriptions :column="2" border>
              <el-descriptions-item label="摄像头" class="camera-item">
                {{ currentRecord.cameraName }}
              </el-descriptions-item>
              <el-descriptions-item label="检测时间">
                {{ formatDateTime(currentRecord.detectionTime) }}
              </el-descriptions-item>
              <el-descriptions-item label="创建时间">
                {{ formatDateTime(currentRecord.createTime) }}
              </el-descriptions-item>
              <el-descriptions-item label="状态">
                <el-tag :type="currentRecord.processed === 0 ? 'warning' : 'success'" size="small" effect="light">
                  {{ currentRecord.processed === 0 ? '未处理' : '已处理' }}
                </el-tag>
              </el-descriptions-item>
            </el-descriptions>
          </div>
        </div>

        <div class="detail-container">
          <!-- 左侧：检测图像 -->
          <div class="detail-left">
            <div class="image-section">
              <div class="section-header">
                <el-icon><Picture /></el-icon>
                <h3>检测图像</h3>
              </div>
              <div class="image-wrapper">
                <el-image
                  :src="currentRecord.imageUrl"
                  :preview-src-list="[currentRecord.imageUrl]"
                  fit="contain"
                  class="detection-image"
                  :preview-teleported="true"
                  :z-index="9999"
                />
              </div>
            </div>
          </div>
          
          <!-- 右侧：检测结果 -->
          <div class="detail-right">
            <div v-if="parsedDetectionResult" class="result-detail">
              <div class="section-header section-header-with-actions">
                <el-icon><DataAnalysis /></el-icon>
                <h3>检测结果</h3>
                <template v-if="parsedDetectionResult.detections?.length">
                  <div class="section-header-actions">
                    <el-tag type="info" effect="light" size="small">
                      共 {{ parsedDetectionResult.detections.length }} 条记录
                    </el-tag>
                  </div>
                </template>
              </div>
              
              <!-- 垃圾分类检测对象详情 -->
              <div v-if="parsedDetectionResult.detections?.length" class="electric-bicycle-detections">
                <el-table :data="parsedDetectionResult.detections" border stripe class="detection-table">

                  <el-table-column prop="class" label="检测类型" min-width="140" align="center">
                    <template #default="{ row }">
                      <el-tag :type="getCategoryTagType(getDisplayCategory(row))" effect="light" size="small">
                        {{ row.class_zh || row.class || '未知类型' }}
                      </el-tag>
                    </template>
                  </el-table-column>
                  <el-table-column prop="confidence" label="检测置信度" min-width="120" align="center">
                    <template #default="{ row }">
                      <span :class="['confidence-text', 'confidence-text--' + getClassificationTagType(row)]">{{ (row.confidence * 100).toFixed(1) }}%</span>
                    </template>
                  </el-table-column>
                  <el-table-column prop="classification" label="分类结果" min-width="200" align="center">
                    <template #default="{ row }">
                      <div v-if="row.classification" class="classification-result">
                        <el-tag :type="getCategoryTagType(row.classification.category || getCategoryByClassName(row.classification.class_name) || getDisplayCategory(row))" effect="light" size="small">
                          {{ row.classification.class_name || '未分类' }}
                        </el-tag>
                        <div class="classification-category">
                          垃圾大类: {{ row.classification.category || getCategoryByClassName(row.classification.class_name) || getDisplayCategory(row) }}
                        </div>
                        <div class="classification-confidence">
                          置信度: {{ (row.classification.confidence * 100).toFixed(1) }}%
                        </div>
                      </div>
                      <template v-else>
                        <el-tag :type="getCategoryTagType(getDisplayCategory(row))" effect="light" size="small">
                          {{ getDisplayCategory(row) || '未分类' }}
                        </el-tag>
                      </template>
                    </template>
                  </el-table-column>

                </el-table>
              </div>

            </div>
          </div>
        </div>
        
        <!-- 处理信息（参考 info-card：合并标题与描述表为一张卡片，并与处理照片左右布局） -->
        <div v-if="currentRecord.processed === 1" class="process-detail">
          <div class="process-detail-container">
            <!-- 左侧：处理信息卡片（与基本信息卡片同结构同样式） -->
            <div class="process-info-card">
              <div class="section-header">
                <el-icon><Operation /></el-icon>
                <h3>处理信息</h3>
              </div>
              <div class="process-info">
                <el-descriptions :column="1" border>
                  <el-descriptions-item label="处理时间">
                    {{ formatDateTime(currentRecord.processTime || '') }}
                  </el-descriptions-item>
                  <el-descriptions-item label="处理内容" class="description-content">
                    <div class="process-message">
                      {{ currentRecord.processContent || '无' }}
                    </div>
                  </el-descriptions-item>
                </el-descriptions>
              </div>
            </div>
            
            <!-- 右侧：处理照片（无照片时同样显示卡片，内部为空状态） -->
            <div class="process-content">
              <div class="section-header">
                <el-icon><PictureFilled /></el-icon>
                <h3>处理照片</h3>
              </div>
              <div class="image-wrapper">
                <el-image
                  v-if="currentRecord.processImageUrl"
                  ref="processImageRef"
                  :src="currentRecord.processImageUrl"
                  :preview-src-list="[currentRecord.processImageUrl]"
                  :preview-teleported="true"
                  :initial-index="0"
                  :z-index="9999"
                  fit="contain"
                  class="record-process-image"
                />
                <div v-else class="process-photo-empty">
                  <el-icon class="empty-icon"><PictureFilled /></el-icon>
                  <span>暂无处理照片</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="detailDialogVisible = false">关闭</el-button>
          <el-button 
            v-if="currentRecord && currentRecord.processed === 0" 
            type="success" 
            @click="handleProcess(currentRecord)"
          >
            <el-icon class="mr-5"><Edit /></el-icon>
            处理此记录
          </el-button>
        </span>
      </template>
    </el-dialog>
    
    <!-- 处理记录对话框 -->
    <el-dialog v-model="processDialogVisible" title="处理检测记录" width="600px" class="process-dialog" destroy-on-close>
      <el-form 
        v-if="processForm"
        :model="processForm" 
        ref="processFormRef" 
        label-width="90px"
        label-position="right"
        :rules="processRules"
        class="process-form"
      >
        <el-form-item label="处理内容" prop="processContent">
          <el-input 
            v-model="processForm.processContent" 
            type="textarea" 
            :rows="4" 
            placeholder="请输入处理内容..."
            class="process-input"
          />
        </el-form-item>
        
        <el-form-item label="处理照片" prop="processImageFile">
          <el-upload
            class="process-image-uploader"
            :auto-upload="false"
            :show-file-list="true"
            :limit="1"
            accept="image/jpeg,image/png,image/jpg"
            :on-change="handleProcessImageChange"
            :on-exceed="handleExceed"
            :on-remove="handleRemove"
          >
            <el-button type="primary" plain>
              <el-icon><Upload /></el-icon>
              选择图片
            </el-button>
          </el-upload>
          
          <div v-if="processImageUrl" class="process-image-preview">
            <el-image
              :src="processImageUrl"
              fit="contain"
              style="max-width: 100%; height: 300px; object-fit: contain;"
              :preview-teleported="true"
              :preview-src-list="[processImageUrl]"
              :z-index="9999"
            />
          </div>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <div class="process-dialog-footer">
          <el-button @click="processDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="submitProcess" :loading="processLoading">确认处理</el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import zhCn from 'element-plus/es/locale/lang/zh-cn'
import type { FormInstance, UploadFile } from 'element-plus'
import { 
  Refresh, Delete, VideoCamera, Timer, Picture, Calendar, Warning,
  DataAnalysis, Edit, Operation, PictureFilled, Search,
  RefreshRight, SuccessFilled, WarningFilled, View, PictureRounded, InfoFilled,
  Upload, Check, Close, ZoomIn
} from '@element-plus/icons-vue'
import { 
  pageDetectionRecords, 
  getDetectionRecordById, 
  deleteDetectionRecord,
  batchDeleteDetectionRecords,
  clearAllDetectionRecords,
  processDetectionRecord,
  type DetectionRecord,
  type DetectionRecordQueryParams,
  type DetectionRecordProcessParams
} from '@/api/detection'
import type { Camera } from '@/types/camera'
import { getCameraList } from '@/api/camera'
import { fileRequest } from '@/api/file_request'
import { getDisplayCategory, getCategoryByClassName, getCategoryTagType } from '@/utils/garbageCategory'

// 路由
const route = useRoute()

// 查询参数
const queryParams = reactive<DetectionRecordQueryParams>({
  current: 1,
  size: 10
})

// 日期范围
const dateRange = ref<string[]>([])

// 状态
const loading = ref(false)
const records = ref<DetectionRecord[]>([])
const total = ref(0)
const cameras = ref<Camera[]>([])
const detailDialogVisible = ref(false)
const currentRecord = ref<DetectionRecord | null>(null)
// 多选记录
const selectedRecords = ref<DetectionRecord[]>([])

// 处理相关
const processDialogVisible = ref(false)
const processLoading = ref(false)
const processForm = ref<{
  id: number
  processContent: string
  processImageFile?: File
}>()
const processFormRef = ref<FormInstance>()
const processImageUrl = ref('')

// 处理表单验证规则
const processRules = {
  processContent: [
    { required: true, message: '请输入处理内容', trigger: 'blur' },
    { min: 2, max: 500, message: '长度在2到500个字符', trigger: 'blur' }
  ]
}

// 获取检测结果摘要
const getDetectionSummary = (record: DetectionRecord) => {
  if (!record?.detectionResult) return null
  try {
    const result = JSON.parse(record.detectionResult)
    
    // 统一的数据格式
    const garbageCount = result.detections?.length || 0
    return {
      has_garbage: result.has_garbage || false,
      analysis: garbageCount > 0 ? `发现${garbageCount}个垃圾` : '',
      garbage_count: garbageCount,
      total_detections: result.detections?.length || 0
    }
  } catch (e) {
    console.error('解析检测结果失败:', e)
    return null
  }
}

// 检测结果解析
const parsedDetectionResult = computed(() => {
  if (!currentRecord.value?.detectionResult) return null
  try {
    const result = JSON.parse(currentRecord.value.detectionResult)
    
    // 统一的数据格式
    return {
      has_garbage: result.has_garbage || false,
      detections: result.detections || [],
      imageWidth: result.imageWidth || 0,
      imageHeight: result.imageHeight || 0,
      timestamp: result.timestamp || ''
    }
  } catch (e) {
    console.error('解析检测结果失败:', e)
    return null
  }
})

/** 获取当前行「分类结果」列使用的 tag 类型，用于置信度文字颜色一致 */
function getClassificationTagType(row: { classification?: { category?: string; class_name?: string }; [key: string]: unknown }) {
  if (row?.classification) {
    return getCategoryTagType(
      row.classification.category ||
      getCategoryByClassName(row.classification.class_name) ||
      getDisplayCategory(row as Parameters<typeof getDisplayCategory>[0])
    )
  }
  return getCategoryTagType(getDisplayCategory(row as Parameters<typeof getDisplayCategory>[0]))
}

// 图片引用
const processImageRef = ref();

// 初始化
onMounted(async () => {
  await Promise.all([
    loadCameras(),
    fetchRecords()
  ])
  
  // 检查URL参数，如果有cameraId则自动筛选
  const cameraId = route.query.cameraId
  if (cameraId) {
    queryParams.cameraId = Number(cameraId)
    // 更新摄像头选择器的显示
    await loadCameras()
    // 重新获取记录
    fetchRecords()
  }
})

// 加载摄像头列表
const loadCameras = async () => {
  try {
    const result = await getCameraList({ current: 1, size: 1000 }, { silent: true })
    cameras.value = result?.records ?? []
  } catch (_) {
    cameras.value = []
  }
}

// 查询记录
const fetchRecords = async () => {
  loading.value = true
  try {
    const result = await pageDetectionRecords(queryParams, { silent: true })
    records.value = result?.records ?? []
    total.value = result?.total ?? 0
  } catch (_) {
    records.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

// 搜索记录
const searchRecords = () => {
  queryParams.current = 1
  
  // 设置日期范围参数 - 移除此处的手动拼接，直接使用后端处理
  if (dateRange.value && dateRange.value.length === 2) {
    queryParams.startTime = dateRange.value[0]
    queryParams.endTime = dateRange.value[1]
  } else {
    queryParams.startTime = undefined
    queryParams.endTime = undefined
  }
  
  fetchRecords()
}

// 重置搜索
const resetSearch = () => {
  queryParams.current = 1
  queryParams.cameraId = undefined
  queryParams.processed = undefined
  dateRange.value = []
  delete queryParams.startTime
  delete queryParams.endTime
  fetchRecords()
}

// 刷新
const refreshRecords = () => {
  fetchRecords()
}

// 分页大小变化
const handleSizeChange = (size: number) => {
  queryParams.size = size
  fetchRecords()
}

// 页码变化
const handleCurrentChange = (current: number) => {
  queryParams.current = current
  fetchRecords()
}

// 查看详情
const viewDetail = (row: DetectionRecord) => {
  currentRecord.value = row
  detailDialogVisible.value = true
}

// 处理记录
const handleProcess = (row: DetectionRecord) => {
  processForm.value = {
    id: row.id,
    processContent: ''
  }
  processImageUrl.value = ''
  processDialogVisible.value = true
}

// 处理照片变更
const handleProcessImageChange = (file: UploadFile) => {
  // 限制图片大小
  const isLt2M = file.size ? file.size / 1024 / 1024 < 2 : true
  if (!isLt2M) {
    ElMessage.error('图片大小不能超过2MB!')
    return
  }
  
  if (file.raw) {
    processForm.value!.processImageFile = file.raw
    processImageUrl.value = URL.createObjectURL(file.raw)
  }
}

// 超出文件限制
const handleExceed = () => {
  ElMessage.warning('只能上传一张图片')
}

// 移除文件
const handleRemove = () => {
  processForm.value!.processImageFile = undefined
  processImageUrl.value = ''
}

// 提交处理
const submitProcess = async () => {
  if (!processFormRef.value) return
  
  await processFormRef.value.validate(async (valid) => {
    if (!valid) return
    
    try {
      processLoading.value = true
      
      // 构建处理参数
      const processParams: DetectionRecordProcessParams = {
        id: Number(processForm.value!.id),
        processed: 1,
        processContent: processForm.value!.processContent
      }
      
      // 如果有处理照片，转换为base64
      if (processForm.value!.processImageFile) {
        processParams.processImageBase64 = await fileToBase64(processForm.value!.processImageFile)
      }
      
      // 调用API处理记录
      await processDetectionRecord(processParams)
      
      ElMessage.success('记录处理成功')
      processDialogVisible.value = false
      
      // 刷新记录列表
      await fetchRecords()
      
      // 如果是从详情页处理的，更新当前记录并刷新详情
      if (currentRecord.value && currentRecord.value.id === processForm.value!.id) {
        const updated = await getDetectionRecordById(processForm.value!.id)
        currentRecord.value = updated
      }
    } catch (error) {
      console.error('处理记录失败:', error)
      ElMessage.error('处理记录失败')
    } finally {
      processLoading.value = false
    }
  })
}

// 文件转base64
const fileToBase64 = (file: File): Promise<string> => {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.readAsDataURL(file)
    reader.onload = () => {
      if (typeof reader.result === 'string') {
        // 移除前缀 (例如: "data:image/jpeg;base64,")
        const base64Str = reader.result
        const base64Data = base64Str.split(',')[1]
        resolve(base64Data)
      } else {
        reject(new Error('无法读取文件内容'))
      }
    }
    reader.onerror = reject
  })
}


// 删除记录
const handleDelete = (row: DetectionRecord) => {
  ElMessageBox.confirm('确定要删除这条检测记录吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await deleteDetectionRecord(row.id)
      ElMessage.success('删除成功')
      fetchRecords()
      
      // 如果删除的是当前查看的记录，关闭详情对话框
      if (currentRecord.value && currentRecord.value.id === row.id) {
        detailDialogVisible.value = false
      }
    } catch (error) {
      console.error('删除失败:', error)
      ElMessage.error('删除失败')
    }
  }).catch(() => {
    // 取消删除
  })
}

// 表格选择变化
const handleSelectionChange = (selection: DetectionRecord[]) => {
  selectedRecords.value = selection
}

// 批量删除
const handleBatchDelete = () => {
  if (selectedRecords.value.length === 0) {
    ElMessage.warning('请至少选择一条记录')
    return
  }
  
  ElMessageBox.confirm(`确定要删除选中的 ${selectedRecords.value.length} 条检测记录吗？`, '批量删除', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      const ids = selectedRecords.value.map(record => record.id)
      await batchDeleteDetectionRecords(ids)
      ElMessage.success('批量删除成功')
      fetchRecords()
      
      // 如果当前查看的记录被删除，关闭详情对话框
      if (currentRecord.value && ids.includes(currentRecord.value.id)) {
        detailDialogVisible.value = false
      }
    } catch (error) {
      console.error('批量删除失败:', error)
      ElMessage.error('批量删除失败')
    }
  }).catch(() => {
    // 取消删除
  })
}

const formatDateTime = (dateStr: string) => {
  if (!dateStr) return ''
  let str = String(dateStr).trim()
  const date = new Date(str)
  if (Number.isNaN(date.getTime())) return dateStr
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    hour12: false
  })
}






// 清空所有检测记录
const handleClearAll = async () => {
  try {
    loading.value = true
    await clearAllDetectionRecords()
    ElMessage.success('已成功清空所有检测记录')
    await fetchRecords()
  } catch (error) {
    console.error('清空检测记录出错:', error)
    ElMessage.error((error as Error)?.message || '清空检测记录失败')
  } finally {
    loading.value = false
  }
}

</script>

<style lang="scss" scoped>
.detection-record-container {
  padding: 0;
  
  /* 自定义徽章：替代 el-tag，从根源避免换行（单行 inline-flex + nowrap） */
  .badge {
    display: inline-flex;
    align-items: center;
    white-space: nowrap;
    gap: 4px;
    padding: 0 8px;
    height: 24px;
    line-height: 22px;
    font-size: 12px;
    border-radius: 4px;
    border: 1px solid transparent;
    box-sizing: border-box;
    flex-shrink: 0;
    .badge-text { white-space: nowrap; }
    .el-icon, .badge-icon .el-icon { font-size: 14px; flex-shrink: 0; }
  }
  .badge-warning {
    color: #e6a23c;
    background-color: #fdf6ec;
    border-color: #f5dab1;
  }
  .badge-success {
    color: #67c23a;
    background-color: #f0f9eb;
    border-color: #c2e7b0;
  }
  .badge-info {
    color: #909399;
    background-color: #f4f4f5;
    border-color: #e9e9eb;
  }
  .badge-light.badge-warning {
    color: #e6a23c;
    background-color: #fdf6ec;
    border-color: #f5dab1;
  }
  .badge-light.badge-success {
    color: #67c23a;
    background-color: #f0f9eb;
    border-color: #c2e7b0;
  }
  .badge-primary {
    color: #409eff;
    background-color: #ecf5ff;
    border-color: #b3d8ff;
  }
  .badge-md { height: 28px; line-height: 26px; padding: 0 10px; font-size: 13px; .el-icon, .badge-icon .el-icon { font-size: 14px; } }
  .badge-lg { height: 32px; line-height: 30px; padding: 0 12px; font-size: 14px; .el-icon, .badge-icon .el-icon { font-size: 16px; } }
  
  // 卡片通用（与用户管理一致）
  .card-common {
    border-radius: 8px;
    box-shadow: 0 1px 4px rgba(0, 0, 0, 0.05);
    background-color: #fff;
    margin-bottom: 16px;
    overflow: hidden;
    transition: all 0.3s;
    border: 1px solid #e4e7ed;

    &:hover {
      box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
    }
  }

  // 搜索区（与用户管理一致）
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
    .search-select { width: 100%; }
    .search-buttons :deep(.el-form-item__content) { display: flex; gap: 8px; flex-wrap: nowrap; justify-content: flex-start; padding-left: 15px; padding-right: 15px; }
    .search-button { display: inline-flex; align-items: center; gap: 4px; }
    .search-button-reset {
      width: 75px;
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

  // 数据卡片（与用户管理一致：工具栏 + 表格 + 分页）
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

    .empty-data {
      padding: 40px 0;
      .empty-icon {
        font-size: 48px;
        color: #c0c4cc;
      }
    }
    
    /* 表格内徽章统一字体大小（与表格 14px 一致） */
    .badge,
    .badge .badge-text {
      font-size: 14px !important;
    }
    .data-table .badge {
      height: 26px;
      line-height: 24px;
      padding: 0 10px;
    }
    .data-table .badge .el-icon {
      font-size: 14px !important;
    }
    
    .data-table {
      :deep(.el-table__header) {
        thead tr th {
          background-color: #fafafa;
          color: #606266;
          font-weight: 500;
          padding: 8px 0;
        }
      }
      
      :deep(.el-table__row) {
        transition: all 0.2s;
        
        &:hover {
          background-color: #f5f7fa !important;
        }
      }
      
      .time-cell {
        white-space: nowrap;
      }
      
      .image-cell {
        padding: 4px 0;
        
        .table-image {
          width: 100px;
          height: 60px;
          border-radius: 2px;
          transition: all 0.2s;
          box-shadow: 0 1px 2px rgba(0, 0, 0, 0.1);
          
          &:hover {
            transform: scale(1.02);
            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.15);
          }
        }
      }
      
      .detection-count-cell {
        white-space: nowrap;
      }
      
      .action-column {
        display: flex;
        justify-content: center;
        align-items: center;
        gap: 4px;
        
        .action-divider {
          color: var(--el-border-color);
          font-size: 12px;
          user-select: none;
          padding: 0 2px;
        }
        
        .action-link {
          padding: 2px 0;
          background: transparent !important;
          border: none !important;
          box-shadow: none !important;
          color: var(--el-color-primary) !important;
          transition: all 0.2s ease !important;
          
          &:hover {
            background: rgba(0, 212, 170, 0.1) !important;
            color: #00b894 !important;
            transform: none !important;
            box-shadow: none !important;
            border-radius: 4px !important;
            padding: 2px 8px !important;
          }
          
          &:active {
            background: rgba(0, 212, 170, 0.2) !important;
            color: #00a085 !important;
            transform: none !important;
          }
          
          &.el-button--primary {
            color: var(--el-color-primary) !important;
            
            &:hover {
              color: #00b894 !important;
            }
          }
          
          &.el-button--success {
            color: var(--el-color-success) !important;
            
            &:hover {
              color: #67c23a !important;
              background: rgba(103, 194, 58, 0.1) !important;
            }
          }
          
          &.el-button--danger {
            color: var(--el-color-danger) !important;
            
            &:hover {
              color: #f56c6c !important;
              background: rgba(245, 108, 108, 0.1) !important;
            }
          }
          
          .el-icon {
            margin-right: 2px;
            font-size: 14px !important;
          }
        }
      }
    }
  }
  
  // 详情对话框样式
  .detail-dialog {
    :deep(.el-dialog__header) {
      border-bottom: 1px solid #e4e7ed;
      padding: 20px 24px;
      margin: 0;
      background: #ffffff;
    }
    
    :deep(.el-dialog__body) {
      padding: 24px;
    }
    
    :deep(.el-dialog__footer) {
      border-top: 1px solid #e4e7ed;
      padding: 16px 24px;
      background: #ffffff;
    }
    
      .record-detail {
        /* 基本信息、处理信息 el-descriptions 与 detection-table 统一 */
        .info-card .info-content :deep(.el-descriptions),
        .process-detail .process-info :deep(.el-descriptions) {
          border-radius: 6px;
          overflow: hidden;
          box-shadow: none;
        }
        .info-card .info-content :deep(.el-descriptions__table),
        .process-detail .process-info :deep(.el-descriptions__table) {
          border: 1px solid #ebeef5;
          border-collapse: collapse;
          table-layout: auto;
          border-radius: 6px;
          overflow: hidden;
        }
        .info-card .info-content :deep(.el-descriptions__cell),
        .process-detail .process-info :deep(.el-descriptions__cell) {
          border: 1px solid #ebeef5;
          padding: 10px 12px;
          font-size: 13px;
        }
        .info-card .info-content :deep(.el-descriptions__label),
        .process-detail .process-info :deep(.el-descriptions__label) {
          background: #fafbfc;
          color: #00b894;
          font-weight: 600;
        }
        .info-card .info-content :deep(.el-descriptions__content),
        .process-detail .process-info :deep(.el-descriptions__content) {
          color: var(--text-primary);
          font-weight: 500;
        }
        .info-card .info-content :deep(.camera-item .el-descriptions__content),
        .info-card .info-content :deep(.el-descriptions__table tbody tr:first-child td.el-descriptions__cell:nth-child(2)) {
          white-space: nowrap !important;
        }
      
      .detail-container {
        display: grid;
        grid-template-columns: 1fr 1.2fr;
        gap: 24px;
        margin-bottom: 24px;
      }
      
      .section-header {
        display: flex;
        align-items: center;
        gap: 10px;
        margin-bottom: 16px;
        padding: 12px 16px;
        background: #ffffff;
        border-radius: 8px;
        border-left: 4px solid #00d4aa;
        border-bottom: 1px solid #e4e7ed;
        
        .el-icon {
          color: #00d4aa;
          font-size: 18px;
        }
        
        h3, h4 {
          margin: 0;
          font-size: 16px;
          font-weight: 600;
          color: #00b894;
        }
        
        &.section-header-with-actions .section-header-actions {
          margin-left: auto;
          display: flex;
          align-items: center;
          gap: 8px;
        }
      }
      
      .image-section, .result-detail, .info-card,
      .process-detail .process-info-card,
      .process-detail .process-content {
        border: 1px solid #e4e7ed;
        border-radius: 12px;
        padding: 16px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
        overflow: hidden;
      }
      
      .info-card {
        margin-bottom: 24px;
      }
      
      .process-detail-container {
        display: grid;
        grid-template-columns: 1fr 1.2fr;
        gap: 24px;
        align-items: start;
      }
      .process-detail-container .process-info-card:only-child {
        grid-column: 1 / -1;
      }
      
      /* 与 detection-table 统一：内容区边框与阴影 */
      .info-card .info-content,
      .image-section .image-wrapper,
      .process-detail .process-info {
        border: 1px solid #ebeef5;
        border-radius: 6px;
        overflow: hidden;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
      }
      .info-card .info-content,
      .process-detail .process-info {
        padding: 0;
      }
      .image-section .image-wrapper,
      .process-detail .process-content .image-wrapper {
        padding: 16px;
        background: #fafbfc;
        text-align: center;
        border: 1px solid #ebeef5;
        border-radius: 6px;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
      }
      .process-detail .process-content .image-wrapper .process-photo-empty {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        gap: 12px;
        min-height: 200px;
        color: var(--el-text-color-placeholder);
        font-size: 14px;
        .empty-icon {
          font-size: 48px;
          opacity: 0.5;
        }
      }
      .image-section .image-wrapper .detection-image,
      .process-detail .process-content .image-wrapper .record-process-image {
        max-width: 100%;
        max-height: 400px;
        border-radius: 6px;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
        transition: transform 0.25s ease, box-shadow 0.25s ease;
        
        &:hover {
          transform: scale(1.02);
          box-shadow: 0 6px 20px rgba(0, 212, 170, 0.15);
        }
      }
      
      .group-images {
        .group-images-grid {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
          gap: 16px;
          margin-top: 12px;
        }
        
        .group-image-card {
          border: 1px solid #e4e7ed;
          border-radius: 8px;
          overflow: hidden;
          transition: all 0.3s;
          
          &:hover {
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
            transform: translateY(-2px);
          }
          
          .group-image-header {
            padding: 12px;
            background-color: #f0fdf9;
            border-bottom: 1px solid #e4e7ed;
            display: flex;
            justify-content: space-between;
            align-items: center;
            
            .group-title {
              font-weight: 500;
              color: #303133;
            }
          }
          
          .group-description {
            padding: 12px;
            background-color: #ecfdf5;
            color: #00d4aa;
            font-size: 13px;
            line-height: 1.5;
          }
          
          .group-safety-recommendation {
            padding: 12px;
            background-color: #fef3c7;
            color: #d97706;
            font-size: 13px;
            line-height: 1.5;
            display: flex;
            align-items: flex-start;
            gap: 8px;
            
            .safety-icon {
              margin-top: 2px;
              font-size: 14px;
            }
          }
          
          .group-image-content {
            padding: 16px;
            background: #f8fafc;
            min-height: 200px;
            display: flex;
            justify-content: center;
            align-items: center;
            
            .group-image {
              max-width: 100%;
              max-height: 300px;
              object-fit: contain;
            }
            
            .image-loading,
            .image-error {
              display: flex;
              flex-direction: column;
              align-items: center;
              gap: 8px;
              color: #909399;
              
              .el-icon {
                font-size: 24px;
              }
            }
          }
        }
      }
      
      .process-detail {
        margin-top: 24px;
        background: transparent;
        border: none;
        border-radius: 0;
        padding: 0;
        box-shadow: none;
        
        .section-header {
          display: flex;
          align-items: center;
          gap: 8px;
          margin-bottom: 16px;
          padding-bottom: 12px;
          border-bottom: 1px solid #e4e7ed;
          
          .el-icon {
            color: #00d4aa;
            font-size: 18px;
          }
          
          h3 {
            margin: 0;
            font-size: 16px;
            font-weight: 600;
            color: #00b894;
          }
        }
        
        .process-info .process-message {
          padding: 12px 16px;
          background-color: #f0fdf9;
          border-radius: 6px;
          color: var(--text-primary);
          font-weight: 500;
          line-height: 1.6;
        }
      }
    }
  }
  
  // 违规事件信息样式
.violation-info {
    margin-bottom: 20px;
    
    .analysis-text {
      background-color: #f0fdf9;
      padding: 12px;
      border-radius: 4px;
      border-left: 4px solid #00d4aa;
      line-height: 1.6;
      color: #606266;
      white-space: pre-wrap;
      word-break: break-word;
    }
  }
  
  // 检测对象样式
  .detected-objects {
    margin-bottom: 20px;
    
    .bbox-text {
      font-family: 'Courier New', monospace;
      font-size: 12px;
      color: #909399;
      background-color: #f0fdf9;
      padding: 2px 6px;
      border-radius: 3px;
    }
  }
  
  // 缩略图样式
  .thumbnail-container {
    position: relative;
    display: inline-block;
    border-radius: 4px;
    overflow: hidden;
    transition: all 0.3s ease;
    
    &:hover {
      transform: scale(1.03);
      box-shadow: 0 3px 10px rgba(0, 0, 0, 0.12);
      
      .thumbnail-overlay {
        opacity: 1;
      }
    }
    
    .detection-thumbnail {
      width: 70px;
      height: 50px;
      border-radius: 4px;
      border: 1px solid #e4e7ed;
      transition: all 0.3s ease;
      cursor: pointer;
      
      &:hover {
        border-color: #00d4aa;
      }
    }
    
    .thumbnail-overlay {
      position: absolute;
      top: 0;
      left: 0;
      right: 0;
      bottom: 0;
      background: rgba(0, 212, 170, 0.8);
      display: flex;
      align-items: center;
      justify-content: center;
      opacity: 0;
      transition: opacity 0.3s ease;
      pointer-events: none; /* 不阻止点击事件 */
      
      .el-icon {
        color: white;
        font-size: 20px;
      }
    }
    
    .image-error {
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      height: 100%;
      color: #c0c4cc;
      font-size: 12px;
      
      .el-icon {
        font-size: 16px;
        margin-bottom: 2px;
      }
    }
  }
  
  .no-image {
    color: #c0c4cc;
    font-size: 12px;
  }
  
  // 投放情况样式
  .passenger-info {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 4px;
    
    .passenger-count-line {
      display: flex;
      align-items: baseline;
      gap: 2px;
      
      .passenger-count {
        font-size: 18px;
        font-weight: bold;
        color: #00d4aa;
      }
      
      .passenger-unit {
        font-size: 12px;
      color: #909399;
      }
    }
    
    .illegal-passenger-tag {
      margin-top: 2px;
    }
  }
  

  
  // 图片预览对话框样式
  :deep(.image-preview-dialog) {
    .el-message-box__content {
      padding: 20px;
    }
    
    .el-message-box__message {
      margin: 0;
    }
  }
  
  // 检测结果概览样式
  .result-overview {
    margin-bottom: 16px;
    
    .overview-card {
      background: #ffffff;
      border: 1px solid #e4e7ed;
      border-radius: 8px;
      padding: 16px;
      color: #303133;
      box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
      
      .overview-header {
        display: flex;
        align-items: center;
        margin-bottom: 12px;
        font-size: 14px;
        font-weight: 600;
        color: #303133;
        
        .el-icon {
          margin-right: 8px;
          font-size: 16px;
          color: #00d4aa;
        }
      }
      
      .overview-content {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
        gap: 16px;
        
        .overview-item {
          text-align: center;
          padding: 10px;
          background: #f8fafc;
          border-radius: 6px;
          border: 1px solid #e4e7ed;
          white-space: nowrap;
          
          .overview-label {
            font-size: 12px;
            color: #606266;
            margin-bottom: 6px;
          }
          
          .overview-value {
            white-space: nowrap;
            .count-number {
              font-size: 20px;
              font-weight: bold;
              margin-right: 4px;
              color: #00d4aa;
              
              &.violation-count {
                color: #ff6b6b;
                font-size: 14px;
              }
            }
            
            .count-unit {
              font-size: 12px;
              color: #909399;
            }
          }
        }
      }
    }
  }
  
  // 检测详情表格样式
  .electric-bicycle-detections {
    margin-top: 16px;
    
    .detection-section-header {
      display: flex;
      align-items: center;
      margin-bottom: 12px;
      padding: 10px 14px;
      background: #ffffff;
      border-radius: 6px;
      border-left: 4px solid #00d4aa;
      border-bottom: 1px solid #e4e7ed;
      
      .el-icon {
        color: #00d4aa;
        margin-right: 8px;
        font-size: 16px;
      }
      
      h4 {
        margin: 0;
        font-size: 14px;
        font-weight: 600;
        color: #303133;
        flex: 1;
      }
      
      .el-tag {
        margin-left: auto;
        margin-right: 8px;
      }
      
      .classify-button {
        display: flex;
        align-items: center;
        gap: 4px;
        font-weight: 500;
        box-shadow: 0 2px 6px rgba(67, 196, 146, 0.3);
        transition: all 0.3s ease;
        
        &:hover {
          transform: translateY(-1px);
          box-shadow: 0 4px 12px rgba(67, 196, 146, 0.4);
        }
        
        &:active {
          transform: translateY(0);
        }
        
        .el-icon {
          font-size: 14px;
        }
      }
    }
    
    .detection-table {
      border-radius: 6px;
      overflow: hidden;
      box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
      
      :deep(.el-table__header) {
        background: #fafbfc;
        
        th {
          background: transparent;
          color: #00b894;
          font-weight: 600;
          font-size: 13px;
          padding: 10px 8px;
        }
        th .cell {
          color: #00b894;
        }
      }
      
      :deep(.el-table__row) {
        transition: all 0.2s;
        
        td {
          padding: 8px;
        }
        
        &:hover {
          background-color: #f8fafc !important;
        }
      }
      
      :deep(.confidence-text) {
        font-weight: 1000;
        font-variant-numeric: tabular-nums;
        font-size: 13px;
        letter-spacing: 0.02em;
      }
      :deep(.confidence-text.confidence-text--primary) { color: var(--el-color-primary) !important; }
      :deep(.confidence-text.confidence-text--success) { color: var(--el-color-success) !important; }
      :deep(.confidence-text.confidence-text--warning) { color: var(--el-color-warning) !important; }
      :deep(.confidence-text.confidence-text--danger) { color: var(--el-color-danger) !important; }
      :deep(.confidence-text.confidence-text--info) { color: #3b82f6 !important; }
      
      // 响应式表格
      @media (max-width: 1200px) {
        :deep(.el-table__body) {
          td {
            padding: 8px 4px;
          }
        }
        

      }
      
      @media (max-width: 768px) {
        :deep(.el-table__body) {
          td {
            padding: 6px 2px;
          }
        }
        
        .passenger-info {
          .passenger-count-line {
            .passenger-count {
              font-size: 16px;
            }
            
            .passenger-unit {
              font-size: 10px;
            }
          }
        }
        

      }
    }
  }
  


  // 处理对话框样式
  .process-dialog {
    :deep(.el-dialog__header) {
      padding: 14px 20px;
      margin: 0;
      border-bottom: none !important;
    }
    :deep(.el-dialog__body) {
      padding: 16px 20px 20px;
      max-height: 60vh;
      overflow-y: auto;
      border-top: none !important;
      border-bottom: none !important;
    }
    :deep(.el-dialog__footer) {
      padding: 12px 20px 16px;
      border-top: none !important;
    }

    .process-form {
      :deep(.el-form-item) {
        margin-bottom: 18px;
      }
      :deep(.el-form-item__label) {
        color: #606266;
        font-weight: 500;
      }
    }

    .process-image-preview {
      margin-top: 10px;
      padding: 10px;
      border: 1px dashed #e4e7ed;
      border-radius: 8px;
      background-color: #fafafa;
    }

    .process-dialog-footer {
      display: flex;
      justify-content: flex-end;
      gap: 12px;
    }
  }
}

// 旋转动画
@keyframes rotating {
  0% {
    transform: rotate(0deg);
  }
  100% {
    transform: rotate(360deg);
  }
}

// 响应式布局
@media (max-width: 1200px) {
  .detection-record-container {
    .search-content.search-content-standalone {
      .search-form {
        :deep(.search-daterange) {
          width: 100%;
        }
      }
    }
    
    .record-detail {
      .detail-container {
        grid-template-columns: 1fr;
      }
      
      .group-images {
        .group-images-grid {
          grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
        }
      }
    }
  }
  
  // 分类结果样式
  .classification-result {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 3px;
    
    .classification-confidence {
      font-size: 11px;
      color: #909399;
    }
  }
}

@media (max-width: 768px) {
  .detection-record-container {
    .search-content.search-content-standalone {
      .search-form {
        :deep(.el-form-item) {
          width: 100%;
        }
        :deep(.search-select),
        :deep(.search-daterange) {
          width: 100%;
        }
        .search-buttons :deep(.el-form-item__content) {
          width: 100%;
          justify-content: space-between;
        }
      }
    }
    
    .record-detail {
      .group-images {
        .group-images-grid {
          grid-template-columns: 1fr;
        }
        
        .group-image-card {
          .group-image-content {
            min-height: 180px;
          }
        }
      }
    }
  }
}

/* 弹窗内检测表格置信度颜色（弹窗 teleport 到 body，需用 .record-detail 单独命中） */
.record-detail .electric-bicycle-detections .detection-table {
  :deep(.confidence-text) {
    font-weight: 1000;
    font-variant-numeric: tabular-nums;
    font-size: 13px;
    letter-spacing: 0.02em;
  }
  :deep(.confidence-text.confidence-text--primary) { color: #00d4aa !important; }
  :deep(.confidence-text.confidence-text--success) { color: #00d4aa !important; }
  :deep(.confidence-text.confidence-text--warning) { color: #e6a23c !important; }
  :deep(.confidence-text.confidence-text--danger) { color: #f56c6c !important; }
  :deep(.confidence-text.confidence-text--info) { color: #3b82f6 !important; }
}

</style> 