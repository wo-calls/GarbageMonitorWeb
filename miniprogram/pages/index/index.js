const api = require('../../utils/api')
const config = require('../../utils/config')
const { parseDetectionResult } = require('../../utils/detection-format')
const app = getApp()

Page({
  data: {
    cameraGroups: [],
    loading: false,
    refreshing: false,
    activeTab: 'all',
    currentPage: 1,
    pageSize: 50,
    total: 0,
    hasMore: true,
    loadingMore: false,
    pendingCount: 0,
    emptyIconPath: '/images/icon-empty.svg',
  },

  _timer: null,
  _lastPendingCount: 0,

  onLoad() {
    if (!app.checkLogin()) {
      wx.reLaunch({ url: '/pages/login/login' })
      return
    }
    this.loadTasks()
  },

  onShow() {
    this.loadTasks()
    this.startPolling()
  },

  onHide() {
    this.stopPolling()
  },

  onUnload() {
    this.stopPolling()
  },

  startPolling() {
    this.stopPolling()
    this._timer = setInterval(() => {
      this.checkNewTasks()
    }, config.refreshInterval)
  },

  stopPolling() {
    if (this._timer) {
      clearInterval(this._timer)
      this._timer = null
    }
  },

  async checkNewTasks() {
    try {
      const res = await api.get('/detection/record/page', {
        current: 1,
        size: 1,
        processed: 0,
        notifiedOnly: true,
      })
      const newPending = res.data.total || 0
      if (this._lastPendingCount > 0 && newPending > this._lastPendingCount) {
        const diff = newPending - this._lastPendingCount
        wx.showToast({ title: `收到${diff}条新任务`, icon: 'none' })
        this.loadTasks()
      }
      this._lastPendingCount = newPending
    } catch (e) { /* ignore */ }
  },

  switchTab(e) {
    const tab = e.currentTarget.dataset.tab
    if (tab === this.data.activeTab) return
    this.setData({
      activeTab: tab,
      cameraGroups: [],
      currentPage: 1,
      hasMore: true,
    })
    this.loadTasks()
  },

  async loadTasks() {
    if (this.data.loading) return
    this.setData({ loading: true, currentPage: 1, hasMore: true })
    try {
      const params = { current: 1, size: this.data.pageSize, notifiedOnly: true }
      if (this.data.activeTab === 'pending') {
        params.processed = 0
      }
      const res = await api.get('/detection/record/page', params)
      const tasks = (res.data.records || []).map(r => this.formatTask(r))
      
      let cameraGroups
      if (this.data.activeTab === 'done') {
        const allRes = await api.get('/detection/record/page', {
          current: 1,
          size: 100,
          cameraId: this.data.cameraId || '',
          notifiedOnly: true,
        })
        const allTasks = (allRes.data.records || []).map(r => this.formatTask(r))
        const grouped = this.groupByCamera(allTasks)
        cameraGroups = grouped.filter(g => g.pendingCount === 0)
      } else {
        cameraGroups = this.groupByCamera(tasks)
      }
      
      const pendingCount = this.flattenGroups().filter(t => t.processed === 0).length
      
      this._lastPendingCount = pendingCount
      this.setData({
        cameraGroups,
        total: res.data.total || 0,
        hasMore: tasks.length < (res.data.total || 0),
        pendingCount,
      })
    } catch (err) {
      wx.showToast({ title: err.message || '加载失败', icon: 'none' })
    } finally {
      this.setData({ loading: false, refreshing: false })
    }
  },

  async loadMore() {
    if (this.data.loadingMore || !this.data.hasMore) return
    this.setData({ loadingMore: true })
    const nextPage = this.data.currentPage + 1
    try {
      const params = { current: nextPage, size: this.data.pageSize, notifiedOnly: true }
      if (this.data.activeTab === 'pending') params.processed = 0
      if (this.data.activeTab === 'done') params.processed = 1
      const res = await api.get('/detection/record/page', params)
      const newTasks = (res.data.records || []).map(r => this.formatTask(r))
      const allTasks = this.flattenGroups().concat(newTasks)
      const cameraGroups = this.groupByCamera(allTasks)
      
      this.setData({
        cameraGroups,
        currentPage: nextPage,
        hasMore: allTasks.length < (res.data.total || 0),
      })
    } catch (err) {
      wx.showToast({ title: err.message || '加载失败', icon: 'none' })
    } finally {
      this.setData({ loadingMore: false })
    }
  },

  flattenGroups() {
    const tasks = []
    this.data.cameraGroups.forEach(g => {
      tasks.push(...g.tasks)
    })
    return tasks
  },

  groupByCamera(tasks) {
    const groupMap = new Map()
    
    tasks.forEach(task => {
      const cameraId = task.cameraId || 0
      const cameraName = task.cameraName || '未知设备'
      const key = `${cameraId}_${cameraName}`
      
      if (!groupMap.has(key)) {
        groupMap.set(key, {
          cameraId,
          cameraName,
          location: task.cameraLocation || '',
          tasks: [],
          pendingCount: 0,
          latestTime: task.detectionTime,
          latestTask: task,
          firstPendingId: null,
        })
      }
      
      const group = groupMap.get(key)
      group.tasks.push(task)
      
      if (task.processed === 0) {
        group.pendingCount++
        if (!group.firstPendingId) {
          group.firstPendingId = task.id
        }
      }
      
      if (new Date(task.detectionTime) > new Date(group.latestTime)) {
        group.latestTime = task.detectionTime
        group.latestTask = task
      }
    })
    
    const groups = Array.from(groupMap.values())
    groups.sort((a, b) => {
      if (a.pendingCount !== b.pendingCount) {
        return b.pendingCount - a.pendingCount
      }
      return new Date(b.latestTime) - new Date(a.latestTime)
    })
    
    return groups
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
    }
  },

  formatTime(isoStr) {
    if (!isoStr) return ''
    const d = new Date(isoStr)
    const pad = n => (n < 10 ? '0' + n : '' + n)
    return `${d.getFullYear()}-${pad(d.getMonth()+1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`
  },

  onRefresh() {
    this.setData({ refreshing: true })
    this.loadTasks()
  },

  goTaskDetail(e) {
    const group = e.currentTarget.dataset.group
    wx.navigateTo({ url: `/pages/task-detail/task-detail?cameraId=${group.cameraId}&cameraName=${encodeURIComponent(group.cameraName)}&location=${encodeURIComponent(group.location)}` })
  },

  onScrollToLower() {
    this.loadMore()
  },
})