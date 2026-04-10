const api = require('../../utils/api')
const { validateUsername, validatePassword, validateForm } = require('../../utils/validate')
const { IMAGE } = require('../../utils/constants')
const app = getApp()

Page({
  data: {
    username: '',
    password: '',
    loading: false,
    showPassword: false,
    logoPath: IMAGE.logo,
    userIconPath: IMAGE.iconUser,
    lockIconPath: IMAGE.iconLock,
  },

  onLoad() {
    if (app.checkLogin()) {
      wx.reLaunch({ url: '/pages/index/index' })
    }
  },

  onInputUsername(e) {
    this.setData({ username: e.detail.value })
  },

  onInputPassword(e) {
    this.setData({ password: e.detail.value })
  },

  togglePassword() {
    this.setData({ showPassword: !this.data.showPassword })
  },

  async handleLogin() {
    const { username, password } = this.data
    const error = validateForm([
      validateUsername(username),
      validatePassword(password),
    ])
    if (error) {
      wx.showToast({ title: error, icon: 'none' })
      return
    }

    this.setData({ loading: true })
    try {
      const res = await api.post('/user/login', {
        username: username.trim(),
        password,
      })
      app.setLoginInfo(res.data.token, res.data.userInfo)
      wx.showToast({ title: '登录成功', icon: 'success' })
      setTimeout(() => {
        wx.reLaunch({ url: '/pages/index/index' })
      }, 800)
    } catch (err) {
      wx.showToast({ title: err.message || '登录失败', icon: 'none' })
    } finally {
      this.setData({ loading: false })
    }
  },

  goRegister() {
    wx.navigateTo({ url: '/pages/register/register' })
  },
})
