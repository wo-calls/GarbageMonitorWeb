<template>
  <div class="video-player" @click="handleClick">
    <div class="video-container" ref="videoContainer">
      <canvas ref="canvas" :width="width" :height="height"></canvas>
      
      <!-- 加载状态提示 -->
      <div v-if="isLoading" class="loading-overlay">
        <div class="loading-content">
          <el-icon class="loading-icon" :size="40"><Loading /></el-icon>
          <div class="loading-text">{{ loadingText }}</div>
        </div>
      </div>
      
      <!-- 错误状态提示 -->
      <div v-if="errorMessage" class="error-overlay">
        <div class="error-content">
          <el-icon class="error-icon" :size="40"><WarningFilled /></el-icon>
          <div class="error-text">{{ errorMessage }}</div>
          <el-button type="primary" size="small" @click.stop="retryStream" style="margin-top: 12px;">
            重试
          </el-button>
        </div>
      </div>
    </div>
    
    <!-- 摄像头信息 -->
    <div class="camera-info">
      <span class="name">{{ camera.name }}</span>
      <span class="status" :class="camera.status === 1 ? 'online' : 'offline'">
        {{ camera.status === 1 ? '在线' : '离线' }}
      </span>
    </div>
    
    <!-- LLM画面描述面板 -->
    <div v-if="showLLMDescription" class="llm-description-panel" @click.stop>
      <div class="panel-header">
        <span class="panel-title">
          <el-icon><InfoFilled /></el-icon>
          正常检测详情
        </span>
        <el-button 
          type="primary" 
          size="small" 
          text 
          @click.stop="toggleLLMDescriptionPanel"
          class="toggle-btn"
        >
          <el-icon><CaretBottom v-if="llmDescriptionPanelExpanded" /><CaretRight v-else /></el-icon>
        </el-button>
      </div>
      <div v-show="llmDescriptionPanelExpanded" class="panel-content">
        <div class="llm-description-content">
          <div class="description-item">
            <span class="label">检测状态：</span>
            <el-tag :type="currentDetectionResult?.has_garbage ? 'warning' : 'success'" size="small">
              {{ currentDetectionResult?.has_garbage ? '发现垃圾' : '环境清洁' }}
            </el-tag>
          </div>
          <div class="description-item" v-if="currentDetectionResult?.detections?.length">
            <span class="label">检测数量：</span>
            <span class="description-text">{{ currentDetectionResult.detections.length }} 个垃圾</span>
          </div>

        </div>
      </div>
    </div>
    

  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onBeforeUnmount, watch, computed } from 'vue'
import { useRouter } from 'vue-router'
import type { Camera } from '@/types/camera'
import wsClient from '@/utils/websocket'
import type { WebSocketMessage } from '@/utils/websocket'
import { ElMessage } from 'element-plus'
import { addDetectionRecord } from '@/api/detection'
import { fileRequest } from '@/api/file_request'
import { 
  InfoFilled, Loading, WarningFilled
} from '@element-plus/icons-vue'

const props = defineProps<{
  camera: Camera
  isActive: boolean
  serverDrawEnabled?: boolean
  width?: number
  height?: number
}>()

const emit = defineEmits<{
  (e: 'click', camera: Camera): void
  (e: 'detection-result', payload: { cameraId: number; result: { has_garbage?: boolean; detections?: any[]; timestamp?: string } }): void
  (e: 'record-saved', payload: { cameraId: number; recordId: number }): void
}>()

const router = useRouter()
const hasViolations = ref(false) // 是否检测到垃圾投放事件

// 组件状态
const canvas = ref<HTMLCanvasElement | null>(null)
const ctx = ref<CanvasRenderingContext2D | null>(null)
const videoContainer = ref<HTMLDivElement | null>(null)
const frameCount = ref(0)  // 添加帧计数器

// 加载和错误状态
const isLoading = ref(false)
const loadingText = ref('正在连接...')
const errorMessage = ref('')
const streamStartTime = ref(0)
const CONNECTION_TIMEOUT = 10000 // 10秒超时
let connectionTimeoutId: number | null = null

// 垃圾分类检测相关状态
const llmDescriptionPanelExpanded = ref(true) // LLM描述面板是否展开
const currentDrawArea = ref<{ x: number; y: number; width: number; height: number } | null>(null)
// 添加存储实际图像尺寸的变量
const actualImageWidth = ref(0)
const actualImageHeight = ref(0)
// 添加存储检测对象信息的变量，用于显示警告信息，即使serverDrawEnabled为true
const detectionInfo = ref<any[]>([])
// 存储ResizeObserver清理函数
let cleanupResizeObserver: (() => void) | undefined = undefined

  // 计算是否有违规事件（用于警告显示）
const hasViolationsAlert = computed(() => {
  return hasViolations.value && detectionInfo.value.length > 0
})

  // 计算是否显示LLM描述面板
const showLLMDescription = computed(() => {
  // 显示条件：
  // 1. 检测到了垃圾目标
  // 2. 没有违规行为
  const hasGarbage = currentDetectionResult.value?.detections?.length > 0
  const hasViolation = currentDetectionResult.value?.has_violations || hasViolations.value
  
  return hasGarbage && !hasViolation
})



// 存储是否已经保存了当前的检测记录，避免重复保存
const alreadySaved = ref(false)
// 存储当前完整的检测结果数据
const currentDetectionResult = ref<any>(null)

// 保存检测记录
const saveDetectionRecord = async () => {
  try {
          // 如果没有检测到垃圾或已经保存过，则不保存
    if (!hasViolations.value || alreadySaved.value) {
      return
    }
    
    // 将canvas转换为base64图像
    const imageBase64 = canvas.value?.toDataURL('image/jpeg').split(',')[1]
    if (!imageBase64) {
      console.error('获取图像数据失败')
      return
    }
    
    // 验证base64字符串是否有效
    if (!isValidBase64(imageBase64)) {
      console.error('生成的base64图像数据无效，无法保存检测记录')
      return
    }
    
    try {
      console.log('开始保存检测记录到后端')
      const result = currentDetectionResult.value
      const saveResult = await addDetectionRecord({
        cameraId: props.camera.id,
        imageBase64,
        detectionTime: result?.timestamp,
        detectionResult: JSON.stringify(result || {
          has_garbage: hasViolations.value,
          detections: detectionInfo.value,
          timestamp: new Date().toISOString()
        })
      })
      
      console.log('检测记录保存成功')
      alreadySaved.value = true

      const newRecordId = (saveResult as any)?.id
      if (newRecordId) {
        emit('record-saved', { cameraId: props.camera.id, recordId: newRecordId })
      }
    } catch (apiError) {
      console.error('API调用保存检测记录失败:', apiError)
    }
  } catch (error) {
    console.error('保存检测记录失败:', error)
  }
}

// 默认尺寸
const width = props.width || 640
const height = props.height || 480

// 添加一个响应式变量存储容器尺寸
const containerSize = ref({ width: 0, height: 0 })

// 使用ResizeObserver监听容器尺寸变化
const setupResizeObserver = () => {
  if (!videoContainer.value) return
  
  try {
    const resizeObserver = new ResizeObserver((entries) => {
      for (const entry of entries) {
        // 更新容器尺寸
        containerSize.value = {
          width: entry.contentRect.width,
          height: entry.contentRect.height
        }
      }
    })
    
    // 开始观察
    resizeObserver.observe(videoContainer.value)
    
    // 返回清理函数
    return () => {
      resizeObserver.disconnect()
    }
  } catch (error) {
    console.error('ResizeObserver不可用:', error)
    return () => {}
  }
}

// 清除画面和检测框
const clearDisplay = () => {
  // 清除画布
  if (ctx.value) {
    ctx.value.fillStyle = '#000'  // 设置为黑色背景
    ctx.value.fillRect(0, 0, width, height)  // 填充整个画布
  }
  // 清除检测信息
  detectionInfo.value = []
  currentDrawArea.value = null
      // 重置违规检测状态
      hasViolations.value = false
  // 重置LLM描述面板状态
  llmDescriptionPanelExpanded.value = true
  // 重置图像尺寸信息
  actualImageWidth.value = 0
  actualImageHeight.value = 0
  // 重置帧计数
  frameCount.value = 0
  // 隐藏警告
  // hasDetectionAlert.value = false // This line is removed as per the edit hint
}

// 处理点击事件
const handleClick = () => {
  emit('click', props.camera)
}

  

// 处理WebSocket消息
const handleMessage = (message: WebSocketMessage) => {
  if (message.data.cameraId !== props.camera.id) return

  // 处理通用检测结果
  if (message.type === 'detection_result') {
    // 检查是否有错误
    if (message.data.error) {
      isLoading.value = false
      errorMessage.value = message.data.error
      if (connectionTimeoutId) {
        clearTimeout(connectionTimeoutId)
        connectionTimeoutId = null
      }
      return
    }
    
    frameCount.value++
    
    // 收到第一帧，清除加载状态
    if (frameCount.value === 1) {
      isLoading.value = false
      errorMessage.value = ''
      if (connectionTimeoutId) {
        clearTimeout(connectionTimeoutId)
        connectionTimeoutId = null
      }
    }
    
    // 获取检测结果
    const receivedDetections = message.data.detections || []
    
    // 从后端数据中获取图像尺寸
    if (message.data.imageWidth && message.data.imageHeight) {
      actualImageWidth.value = message.data.imageWidth
      actualImageHeight.value = message.data.imageHeight
    } else {
      // 如果没有图像尺寸信息，清空检测信息
      detectionInfo.value = []
      return
    }
    
    // 如果有图像，更新画布
    if (message.data.frame && typeof message.data.frame === 'string') {
      const image = new Image()
      image.onload = () => {
        if (ctx.value) {
          // 先清除画布
          ctx.value.clearRect(0, 0, width, height)
          
          // 计算保持宽高比的绘制区域
          const drawArea = calculateDrawArea(actualImageWidth.value, actualImageHeight.value, width, height)
          
          // 根据计算的区域绘制图像
          ctx.value.drawImage(
            image, 
            drawArea.x, drawArea.y, 
            drawArea.width, drawArea.height
          )
          
          // 保存绘制区域信息
          currentDrawArea.value = drawArea
          
          // 保存检测信息，用于警告显示
          detectionInfo.value = receivedDetections
          
          // 更新垃圾检测信息
          if (message.data.has_garbage !== undefined) {
            hasViolations.value = message.data.has_garbage
          }
          

          
          // 保存完整的检测结果数据，用于后续保存到数据库
          currentDetectionResult.value = {
            has_garbage: message.data.has_garbage,
            detections: receivedDetections,
            imageWidth: message.data.imageWidth,
            imageHeight: message.data.imageHeight,
            serverDrawEnabled: message.data.serverDrawEnabled,
            timestamp: new Date().toISOString()
          }
          // 向监控页发送实时检测结果，用于检测信息面板
          emit('detection-result', {
            cameraId: props.camera.id,
            result: currentDetectionResult.value
          })
          
          // 如果检测到垃圾且需要保存记录，保存检测记录
          if (hasViolations.value && message.data.should_save) {
            console.log('检测到垃圾且需要保存记录，准备保存检测记录')
            // 重置保存状态
            alreadySaved.value = false
            // 保存检测记录
            saveDetectionRecord()
          }
        }
      }
      
      image.onerror = (e) => {
        console.error('图像加载失败:', e)
      }
      
      try {
        // 处理base64字符串，确保正确的格式
        let base64Data = message.data.frame
        
        // 检查base64数据是否已经包含前缀，避免重复添加
        if (base64Data.startsWith('data:image')) {
          // 已经包含前缀，直接使用
          image.src = base64Data
        } else {
          // 移除可能存在的非base64字符
          base64Data = base64Data.replace(/[^A-Za-z0-9+/=]/g, '')
          // 添加前缀
          image.src = 'data:image/jpeg;base64,' + base64Data
        }
      } catch (error) {
        console.error('设置图像源时发生错误:', error)
      }
    } else {
      console.log('收到的检测结果中没有图像数据')
      clearDisplay()
    }
    return
  }

  // 处理摄像头状态更新
  if (message.type === 'camera_status') {
    console.log('摄像头状态更新:', message.data)
    // 如果摄像头离线，清除画面
    if (message.data.status === 0) {
      clearDisplay()
    }
    return
  }

  // 处理停止流消息
  if (message.type === 'stream_stopped') {
    console.log('收到停止流消息')
    clearDisplay()
    return
  }
}





// 切换LLM描述面板展开状态
const toggleLLMDescriptionPanel = () => {
  llmDescriptionPanelExpanded.value = !llmDescriptionPanelExpanded.value
}













// 启动视频流
const startStream = () => {
  // 重置状态
  errorMessage.value = ''
  isLoading.value = true
  loadingText.value = '正在连接算法服务...'
  streamStartTime.value = Date.now()
  
  // 设置超时检测
  if (connectionTimeoutId) {
    clearTimeout(connectionTimeoutId)
  }
  connectionTimeoutId = window.setTimeout(() => {
    if (isLoading.value && frameCount.value === 0) {
      isLoading.value = false
      errorMessage.value = '连接超时，请检查算法服务是否正常运行'
    }
  }, CONNECTION_TIMEOUT)
  
  if (!wsClient.isConnected()) {
    // 如果 WebSocket 未连接，先连接 WebSocket
    wsClient.connect()
    
    // 创建一个轮询检查，确保在连接成功后发送启动流消息
    const checkConnectionAndStart = () => {
      if (wsClient.isConnected()) {
        loadingText.value = '正在启动视频流...'
        // 连接成功，发送启动流消息
        wsClient.send({
          type: 'start_stream',
          data: {
            cameraId: props.camera.id,
            rtspUrl: props.camera.rtspUrl,
            isSimulated: !!props.camera.isSimulated,
            simulatedVideoPath: props.camera.simulatedVideoPath || undefined
          }
        })
      } else {
        // 检查是否超时
        if (Date.now() - streamStartTime.value > CONNECTION_TIMEOUT) {
          isLoading.value = false
          errorMessage.value = '无法连接到算法服务，请检查服务是否启动'
          return
        }
        // 如果仍未连接，延迟再次检查
        setTimeout(checkConnectionAndStart, 200)
      }
    }
    
    // 启动第一次检查
    setTimeout(checkConnectionAndStart, 100)
  } else {
    // WebSocket 已连接，直接发送消息
    loadingText.value = '正在启动视频流...'
    wsClient.send({
      type: 'start_stream',
      data: {
        cameraId: props.camera.id,
        rtspUrl: props.camera.rtspUrl,
        isSimulated: !!props.camera.isSimulated,
        simulatedVideoPath: props.camera.simulatedVideoPath || undefined
      }
    })
  }
}

// 重试视频流
const retryStream = () => {
  startStream()
}

// 验证base64字符串是否有效
const isValidBase64 = (str: string): boolean => {
  if (!str || typeof str !== 'string') return false
  
  // 如果已经包含前缀，先移除前缀
  if (str.startsWith('data:image')) {
    const parts = str.split(',')
    if (parts.length !== 2) return false
    str = parts[1]
  }
  
  // 检查是否只包含base64合法字符
  const regex = /^[A-Za-z0-9+/=]+$/
  const isValid = regex.test(str)
  

  
  return isValid
}

// 监听激活状态
watch(() => props.isActive, (newValue) => {
  if (newValue) {
    startStream()
  } else {
    // 当摄像头不再激活时，清除画面
    clearDisplay()
  }
})

onMounted(() => {
  // 初始化Canvas
  if (canvas.value) {
    ctx.value = canvas.value.getContext('2d')
    if (!ctx.value) {
      console.error('无法获取Canvas上下文')
    }
  } else {
    console.error('Canvas元素不存在')
  }
  
  // 设置ResizeObserver监听容器尺寸变化
  cleanupResizeObserver = setupResizeObserver()
  
  // 添加消息处理器
  wsClient.addMessageHandler(handleMessage)
  
  // 如果是激活状态，启动视频流
  if (props.isActive) {
    startStream()
  }
  
  // 初始读取一次容器尺寸
  if (videoContainer.value) {
    containerSize.value = {
      width: videoContainer.value.clientWidth,
      height: videoContainer.value.clientHeight
    }
  }
})

onBeforeUnmount(() => {
  // 清除画面
  clearDisplay()
  // 移除消息处理器
  wsClient.removeMessageHandler(handleMessage)
  // 调用清理函数，断开ResizeObserver连接
  if (cleanupResizeObserver) {
    cleanupResizeObserver()
  }
})

// 计算保持宽高比的绘制区域
const calculateDrawArea = (imageWidth: number, imageHeight: number, canvasWidth: number, canvasHeight: number) => {
  // 计算图像和画布的宽高比
  const imageRatio = imageWidth / imageHeight
  const canvasRatio = canvasWidth / canvasHeight
  
  let drawWidth, drawHeight, drawX, drawY
  
  // 如果图像的宽高比大于画布的宽高比，以宽度为准，确保整个图像宽度都在画布内
  if (imageRatio > canvasRatio) {
    drawWidth = canvasWidth
    drawHeight = canvasWidth / imageRatio
    drawX = 0
    drawY = (canvasHeight - drawHeight) / 2
  } 
  // 否则以高度为准，确保整个图像高度都在画布内
  else {
    drawHeight = canvasHeight
    drawWidth = canvasHeight * imageRatio
    drawX = (canvasWidth - drawWidth) / 2
    drawY = 0
  }
  

  
  return { x: drawX, y: drawY, width: drawWidth, height: drawHeight }
}
</script>

<style lang="scss" scoped>
.video-player {
  position: relative;
  width: 100%;
  height: 100%;
  background-color: #000;
  border-radius: 8px;
  overflow: hidden;
  
  .video-container {
    position: relative;
    width: 100%;
    height: 100%;
    
    canvas {
      width: 100%;
      height: 100%;
      object-fit: contain;
    }
    
    // 加载状态覆盖层
    .loading-overlay {
      position: absolute;
      top: 0;
      left: 0;
      right: 0;
      bottom: 0;
      background: rgba(0, 0, 0, 0.8);
      display: flex;
      align-items: center;
      justify-content: center;
      z-index: 100;
      
      .loading-content {
        text-align: center;
        
        .loading-icon {
          animation: spin 1s linear infinite;
          color: #409eff;
        }
        
        .loading-text {
          color: #fff;
          margin-top: 12px;
          font-size: 14px;
        }
      }
    }
    
    // 错误状态覆盖层
    .error-overlay {
      position: absolute;
      top: 0;
      left: 0;
      right: 0;
      bottom: 0;
      background: rgba(0, 0, 0, 0.85);
      display: flex;
      align-items: center;
      justify-content: center;
      z-index: 100;
      
      .error-content {
        text-align: center;
        padding: 20px;
        
        .error-icon {
          color: #f56c6c;
        }
        
        .error-text {
          color: #fff;
          margin-top: 12px;
          font-size: 14px;
          line-height: 1.5;
        }
      }
    }
  }
  
  @keyframes spin {
    from {
      transform: rotate(0deg);
    }
    to {
      transform: rotate(360deg);
    }
  }
  
  .camera-info {
    position: absolute;
    top: 10px;
    left: 10px;
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 5px 10px;
    background-color: rgba(0, 0, 0, 0.5);
    border-radius: 4px;
    
    .name {
      color: #fff;
      font-size: 14px;
    }
    
    .status {
      padding: 2px 6px;
      border-radius: 4px;
      font-size: 12px;
      
      &.online {
        background-color: #67c23a;
        color: #fff;
      }
      
      &.offline {
        background-color: #909399;
        color: #fff;
      }
    }
  }
}

// LLM描述面板样式
.llm-description-panel {
  position: absolute;
  bottom: 10px;
  right: 10px;
  background: rgba(0, 0, 0, 0.85);
  border-radius: 8px;
  backdrop-filter: blur(8px);
  border: 1px solid rgba(255, 255, 255, 0.2);
  min-width: 300px;
  max-width: 450px;
  max-height: 60vh;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
  transition: all 0.3s ease;
  z-index: 1000;
  
  .panel-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 16px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.1);
    background: rgba(255, 255, 255, 0.05);
    
    .panel-title {
      display: flex;
      align-items: center;
      gap: 8px;
      color: #fff;
      font-size: 14px;
      font-weight: 600;
      
      .el-icon {
        color: #60a5fa;
      }
    }
    
    .toggle-btn {
      padding: 4px;
      min-height: auto;
      color: #fff;
      
      &:hover {
        background: rgba(255, 255, 255, 0.1);
      }
    }
  }
  
  .panel-content {
    padding: 16px;
    max-height: 400px;
    overflow-y: auto;
    
    &::-webkit-scrollbar {
      width: 4px;
    }
    
    &::-webkit-scrollbar-track {
      background: rgba(255, 255, 255, 0.1);
      border-radius: 2px;
    }
    
    &::-webkit-scrollbar-thumb {
      background: rgba(255, 255, 255, 0.3);
      border-radius: 2px;
      
      &:hover {
        background: rgba(255, 255, 255, 0.5);
      }
    }
  }
  
  .llm-description-content {
    display: flex;
    flex-direction: column;
    gap: 12px;
    
    .description-item {
      display: flex;
      flex-direction: column;
      gap: 6px;
      
      .label {
        color: #909399;
        font-size: 12px;
        font-weight: 500;
      }
      
      .description-text {
        color: #fff;
        font-size: 13px;
        line-height: 1.5;
        background: rgba(255, 255, 255, 0.05);
        padding: 8px 12px;
        border-radius: 4px;
        border-left: 3px solid #60a5fa;
      }
      
      .false-alarm-text {
        color: #fbbf24;
        font-size: 13px;
        line-height: 1.5;
        background: rgba(251, 191, 36, 0.1);
        padding: 8px 12px;
        border-radius: 4px;
        border-left: 3px solid #fbbf24;
      }
      
      .recommendations-text {
        color: #34d399;
        font-size: 13px;
        line-height: 1.5;
        background: rgba(52, 211, 153, 0.1);
        padding: 8px 12px;
        border-radius: 4px;
        border-left: 3px solid #34d399;
      }
    }
  }
}


</style> 