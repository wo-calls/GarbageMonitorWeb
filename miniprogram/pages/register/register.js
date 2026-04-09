const api = require('../../utils/api')

Page({
  data: {
    username: '',
    password: '',
    confirmPassword: '',
    email: '',
    phone: '',
    loading: false,
    showPassword: false,
    showConfirmPassword: false,
    userIconPath: '/images/icon-user.svg',
    lockIconPath: '/images/icon-lock.svg',
    emailIconPath: '/images/icon-email.svg',
    phoneIconPath: '/images/icon-phone.svg',
  },

  onInput(e) {
    const field = e.currentTarget.dataset.field
    this.setData({ [field]: e.detail.value })
  },

  togglePassword() {
    this.setData({ showPassword: !this.data.showPassword })
  },

  toggleConfirmPassword() {
    this.setData({ showConfirmPassword: !this.data.showConfirmPassword })
  },

  async handleRegister() {
    const { username, password, confirmPassword, email, phone } = this.data
    if (!username.trim() || username.trim().length < 2) {
      wx.showToast({ title: '用户名至少2个字符', icon: 'none' })
      return
    }
    if (!password || password.length < 6) {
      wx.showToast({ title: '密码至少6个字符', icon: 'none' })
      return
    }
    if (password !== confirmPassword) {
      wx.showToast({ title: '两次密码输入不一致', icon: 'none' })
      return
    }
    this.setData({ loading: true })
    try {
      await api.post('/user/register', {
        username: username.trim(),
        password,
        email: email.trim() || undefined,
        phone: phone.trim() || undefined,
      })
      wx.showToast({ title: '注册成功', icon: 'success' })
      setTimeout(() => {
        wx.navigateBack()
      }, 1000)
    } catch (err) {
      wx.showToast({ title: err.message || '注册失败', icon: 'none' })
    } finally {
      this.setData({ loading: false })
    }
  },

  goBack() {
    wx.navigateBack()
  }
})