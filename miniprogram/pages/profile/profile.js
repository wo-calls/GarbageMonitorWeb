const api = require('../../utils/api')
const app = getApp()

function formatDateTime(str) {
  if (!str || str === '-') return '-'
  const s = String(str).trim()
  const d = new Date(s.includes('T') ? s : s.replace(/-/g, '/'))
  if (Number.isNaN(d.getTime())) return s
  const pad = (n) => (n < 10 ? '0' + n : '' + n)
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`
}

Page({
  data: {
    userInfo: null,
    loading: true,
    stats: {
      total: 0,
      pending: 0,
      done: 0,
    },
    avatarPath: '/images/icon-profile-active.svg',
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
    }
  },

  async loadStats() {
    try {
      const [allRes, pendingRes, doneRes] = await Promise.all([
        api.get('/detection/record/page', { current: 1, size: 1 }),
        api.get('/detection/record/page', { current: 1, size: 1, processed: 0 }),
        api.get('/detection/record/page', { current: 1, size: 1, processed: 1 }),
      ])
      this.setData({
        stats: {
          total: allRes.data.total || 0,
          pending: pendingRes.data.total || 0,
          done: doneRes.data.total || 0,
        }
      })
    } catch (err) {}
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
      }
    })
  },

  goChangePassword() {
    wx.showToast({ title: '功能开发中', icon: 'none' })
  }
})