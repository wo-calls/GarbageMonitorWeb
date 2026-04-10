const api = require('../../utils/api')
const {
  validateUsername,
  validatePassword,
  validateConfirmPassword,
  validateEmail,
  validatePhone,
  validateForm,
} = require('../../utils/validate')
const { IMAGE } = require('../../utils/constants')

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
    userIconPath: IMAGE.iconUser,
    lockIconPath: IMAGE.iconLock,
    emailIconPath: IMAGE.iconEmail,
    phoneIconPath: IMAGE.iconPhone,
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
    const error = validateForm([
      validateUsername(username),
      validatePassword(password),
      validateConfirmPassword(password, confirmPassword),
      validateEmail(email),
      validatePhone(phone),
    ])
    if (error) {
      wx.showToast({ title: error, icon: 'none' })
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
      setTimeout(() => wx.navigateBack(), 1000)
    } catch (err) {
      wx.showToast({ title: err.message || '注册失败', icon: 'none' })
    } finally {
      this.setData({ loading: false })
    }
  },

  goBack() {
    wx.navigateBack()
  },
})
