const api = require('../../utils/api')
const { parseDetectionResult } = require('../../utils/detection-format')

Page({
  data: {
    cameraId: null,
    cameraName: '',
    location: '',
    tasks: [],
    displayTasks: [],
    showAllTasks: false,
    loading: true,
    processContent: '',
    processImage: '',
    processImageBase64: '',
    submitting: false,
    selectedTaskId: null,
    pendingCount: 0,
  },

  onLoad(options) {
    const cameraId = options.cameraId
    if (!cameraId) {
      wx.showToast({ title: '参数错误', icon: 'none' })
      setTimeout(() => wx.navigateBack(), 1000)
      return
    }
    this.setData({
      cameraId: parseInt(cameraId),
      cameraName: decodeURIComponent(options.cameraName || ''),
      location: decodeURIComponent(options.location || ''),
    })
    this.loadTasks()
  },

  async loadTasks() {
    this.setData({ loading: true })
    try {
      const res = await api.get('/detection/record/page', {
        current: 1,
        size: 100,
        cameraId: this.data.cameraId,
        notifiedOnly: true,
      })
      const tasks = (res.data.records || []).map(r => this.formatTask(r))
      const pendingCount = tasks.filter(t => t.processed === 0).length
      
      let displayTasks
      if (pendingCount > 0) {
        displayTasks = tasks.filter(t => t.processed === 0).slice(0, 3)
      } else {
        displayTasks = tasks.slice(0, 3)
      }
      
      this.setData({
        tasks,
        displayTasks,
        pendingCount,
        loading: false,
        showAllTasks: false,
      })
    } catch (err) {
      wx.showToast({ title: err.message || '加载失败', icon: 'none' })
      this.setData({ loading: false })
    }
  },

  toggleShowAll() {
    const { showAllTasks, tasks, pendingCount } = this.data
    if (showAllTasks) {
      if (pendingCount > 0) {
        this.setData({
          showAllTasks: false,
          displayTasks: tasks.filter(t => t.processed === 0).slice(0, 3),
        })
      } else {
        this.setData({
          showAllTasks: false,
          displayTasks: tasks.slice(0, 3),
        })
      }
    } else {
      if (pendingCount > 0) {
        this.setData({
          showAllTasks: true,
          displayTasks: tasks.filter(t => t.processed === 0),
        })
      } else {
        this.setData({
          showAllTasks: true,
          displayTasks: tasks,
        })
      }
    }
  },

  formatTask(record) {
    const parsed = parseDetectionResult(record.detectionResult)
    const resultText = parsed.summaryText
    const imageUrl = api.getImageUrl(record.imageUrl)
    return {
      ...record,
      imageUrl,
      resultText,
      timeText: this.formatTime(record.detectionTime),
      statusText: record.processed === 1 ? '已处理' : '待处理',
      categoryStats: parsed.categoryStats,
      detectionItems: parsed.detectionItems,
      garbageTypeTags: parsed.garbageTypeTags,
    }
  },

  formatTime(isoStr) {
    if (!isoStr) return ''
    const d = new Date(isoStr)
    const pad = n => (n < 10 ? '0' + n : '' + n)
    return `${d.getFullYear()}-${pad(d.getMonth()+1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`
  },

  previewImage(e) {
    const url = e.currentTarget.dataset.url
    if (url) {
      wx.previewImage({
        current: url,
        urls: [url],
      })
    }
  },

  chooseImage() {
    wx.chooseMedia({
      count: 1,
      mediaType: ['image'],
      sourceType: ['camera', 'album'],
      sizeType: ['compressed'],
      success: (res) => {
        const tempFile = res.tempFiles[0]
        this.setData({ processImage: tempFile.tempFilePath })
        const fs = wx.getFileSystemManager()
        fs.readFile({
          filePath: tempFile.tempFilePath,
          encoding: 'base64',
          success: (fileRes) => {
            this.setData({ processImageBase64: 'data:image/jpeg;base64,' + fileRes.data })
          },
          fail: () => {
            wx.showToast({ title: '读取图片失败', icon: 'none' })
          }
        })
      }
    })
  },

  removeImage() {
    this.setData({ processImage: '', processImageBase64: '' })
  },

  onInputContent(e) {
    this.setData({ processContent: e.detail.value })
  },

  selectTask(e) {
    const taskId = e.currentTarget.dataset.id
    const task = this.data.tasks.find(t => t.id === taskId)
    if (task && task.processed === 0) {
      this.setData({ selectedTaskId: taskId })
      wx.showToast({ title: '已选择该任务', icon: 'none' })
    }
  },

  async submitProcess() {
    const { selectedTaskId, processImage, processContent, tasks } = this.data
    
    if (!selectedTaskId) {
      const firstPending = tasks.find(t => t.processed === 0)
      if (firstPending) {
        this.setData({ selectedTaskId: firstPending.id })
      } else {
        wx.showToast({ title: '没有待处理的任务', icon: 'none' })
        return
      }
    }
    
    if (!processImage && !processContent.trim()) {
      wx.showToast({ title: '请拍照或填写清扫说明', icon: 'none' })
      return
    }
    
    this.setData({ submitting: true })
    try {
      const payload = {
        id: this.data.selectedTaskId,
        processed: 1,
        processContent: processContent.trim() || '清扫完成',
      }
      if (this.data.processImageBase64) {
        payload.processImageBase64 = this.data.processImageBase64
      }
      await api.put('/detection/record/process', payload)
      wx.showToast({ title: '提交成功', icon: 'success' })
      
      this.setData({
        processContent: '',
        processImage: '',
        processImageBase64: '',
        selectedTaskId: null,
      })
      
      setTimeout(() => {
        this.loadTasks()
      }, 800)
    } catch (err) {
      wx.showToast({ title: err.message || '提交失败', icon: 'none' })
    } finally {
      this.setData({ submitting: false })
    }
  },

  async processAll() {
    const { tasks, processImage, processContent } = this.data
    const pendingTasks = tasks.filter(t => t.processed === 0)
    
    if (pendingTasks.length === 0) {
      wx.showToast({ title: '没有待处理的任务', icon: 'none' })
      return
    }
    
    if (!processImage && !processContent.trim()) {
      wx.showToast({ title: '请拍照或填写清扫说明', icon: 'none' })
      return
    }
    
    wx.showModal({
      title: '批量处理',
      content: `确定将 ${pendingTasks.length} 条待处理任务标记为已完成？`,
      success: async (res) => {
        if (res.confirm) {
          this.setData({ submitting: true })
          try {
            const promises = pendingTasks.map(task => {
              const payload = {
                id: task.id,
                processed: 1,
                processContent: processContent.trim() || '清扫完成',
              }
              if (this.data.processImageBase64) {
                payload.processImageBase64 = this.data.processImageBase64
              }
              return api.put('/detection/record/process', payload)
            })
            
            await Promise.all(promises)
            wx.showToast({ title: '批量处理成功', icon: 'success' })
            
            this.setData({
              processContent: '',
              processImage: '',
              processImageBase64: '',
              selectedTaskId: null,
            })
            
            setTimeout(() => {
              this.loadTasks()
            }, 800)
          } catch (err) {
            wx.showToast({ title: err.message || '处理失败', icon: 'none' })
          } finally {
            this.setData({ submitting: false })
          }
        }
      }
    })
  },

  onRefresh() {
    this.loadTasks()
  },
})
