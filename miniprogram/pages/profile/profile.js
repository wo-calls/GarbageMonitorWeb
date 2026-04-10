const api = require('../../utils/api')
const { formatDateTime } = require('../../utils/format')
const { IMAGE } = require('../../utils/constants')
const app = getApp()

Page({
  data: {
    userInfo: null,
    loading: true,
    refreshing: false,
    stats: {
      total: 0,
      pending: 0,
      done: 0,
    },
    avatarPath: IMAGE.iconProfileActive,
  },

  onLoad() {
    if (!app.checkLogin()) {
      wx.reLaunch({ url: '/pages/login/login' })
      return
    }
  },

  onShow() {
    this.loadProfile()
    this.loadStats()
  },

  onRefresh() {
    this.setData({ refreshing: true })
    Promise.all([this.loadProfile(), this.loadStats()])
      .finally(() => this.setData({ refreshing: false }))
  },

  async loadProfile() {
    try {
      const res = await api.get('/user/profile')
      const raw = res.data || {}
      this.setData({
        userInfo: {
          ...raw,
          displayCreateTime: formatDateTime(raw.createTime),
        },
        loading: false,
      })
    } catch (err) {
      this.setData({
        loading: false,
        userInfo: {
          username: '',
          realName: '',
          phone: '',
          email: '',
          role: 0,
          createTime: '',
          displayCreateTime: '—',
        },
      })
      wx.showToast({ title: err.message || '加载失败', icon: 'none' })
    }
  },

  async loadStats() {
    try {
      const res = await api.get('/detection/record/page', {
        current: 1,
        size: 1,
        notifiedOnly: true,
      })
      const total = res.data.total || 0

      const pendingRes = await api.get('/detection/record/page', {
        current: 1,
        size: 1,
        processed: 0,
        notifiedOnly: true,
      })
      const pending = pendingRes.data.total || 0

      this.setData({
        stats: {
          total,
          pending,
          done: total - pending,
        },
      })
    } catch (err) { /* stats are non-critical */ }
  },

  handleLogout() {
    wx.showModal({
      title: '确认退出',
      content: '确定要退出登录吗？',
      confirmColor: '#fa5151',
      success(res) {
        if (res.confirm) {
          app.logout()
        }
      },
    })
  },

  goChangePassword() {
    wx.showToast({ title: '功能开发中', icon: 'none' })
  },
})
